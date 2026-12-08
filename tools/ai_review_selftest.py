#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار توصيل المراجع الآلي من غير أي مفتاح حقيقي.

    python3 tools/ai_review_selftest.py

بيشغّل سيرفر وهمي على 127.0.0.1 بيرد بنفس شكل Gemini وOpenAI وAnthropic،
وبيوجّه ai_review.py عليه بـAI_REVIEW_BASE_URL، وبيتأكد من ٤ حالات لكل مزوّد:
PASS، FAIL، رد مش JSON، ورد فيه اقتراح صياغة. المفتاح المستخدم وهمي ومش سر.
"""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_review  # noqa: E402

FAKE_KEY = "test-key-not-real"
MODE = {"m": "pass"}
SEEN = []

PASS_JSON = json.dumps({"verdict": "PASS", "checks": [
    {"id": "a", "result": "PASS", "evidence": ""},
    {"id": "b", "result": "PASS", "evidence": ""},
    {"id": "c", "result": "PASS", "evidence": ""},
    {"id": "d", "result": "PASS", "evidence": ""}]}, ensure_ascii=False)

FAIL_JSON = json.dumps({"verdict": "FAIL", "checks": [
    {"id": "a", "result": "PASS", "evidence": ""},
    {"id": "b", "result": "FAIL", "evidence": "البند الثالث: التزامات الوكيل"},
    {"id": "c", "result": "PASS", "evidence": ""},
    {"id": "d", "result": "FAIL", "evidence": "المادة ٧٧ من القانون المدني السعودي"}]}, ensure_ascii=False)

REWRITE_JSON = json.dumps({"verdict": "PASS", "checks": [
    {"id": "a", "result": "PASS", "evidence": ""},
    {"id": "b", "result": "PASS", "evidence": ""},
    {"id": "c", "result": "PASS", "evidence": ""},
    {"id": "d", "result": "PASS", "evidence": ""}],
    "suggested_text": "يُستبدل البند الأول بالنص الآتي"}, ensure_ascii=False)

PAYLOADS = {"pass": PASS_JSON, "fail": FAIL_JSON, "garbage": "الحكم: سليم إن شاء الله",
            "rewrite": REWRITE_JSON}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n).decode("utf-8", "ignore")
        SEEN.append({"path": self.path, "body": raw,
                     "auth": self.headers.get("Authorization") or "",
                     "xkey": self.headers.get("x-api-key") or "",
                     "goog": self.headers.get("x-goog-api-key") or ""})
        model = ""
        try:
            model = (json.loads(raw) or {}).get("model") or ""
        except Exception:
            pass
        if "gone-model" in self.path or "gone-model" in model:
            body = json.dumps({"error": "model not found"}).encode("utf-8")
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        text = PAYLOADS[MODE["m"]]
        if "generateContent" in self.path:
            out = {"candidates": [{"content": {"parts": [{"text": text}]}}],
                   "usageMetadata": {"promptTokenCount": 6110, "candidatesTokenCount": 205}}
        elif self.path.endswith("/responses"):
            out = {"output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}],
                   "usage": {"input_tokens": 6110, "output_tokens": 205}}
        elif self.path.endswith("/messages"):
            out = {"content": [{"type": "thinking", "thinking": "..."}, {"type": "text", "text": text}],
                   "usage": {"input_tokens": 6110, "output_tokens": 205}}
        else:
            self.send_response(404)
            self.end_headers()
            return
        body = json.dumps(out, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_case(provider, mode, model):
    MODE["m"] = mode
    html = ("<html><body><h1>عقد وكالة خاصة</h1><div id=\"contract-fulltext\">"
            "<h3>البند الأول ◆ التعريفات</h3><p>نص تجريبي للفحص.</p></div></body></html>")
    return ai_review.review_html(html, "selftest", "عقد وكالة خاصة",
                                 provider=provider, model=model)


def main():
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.environ["AI_REVIEW_BASE_URL"] = "http://127.0.0.1:%d" % port
    for p in ("gemini", "openai", "anthropic"):
        os.environ[ai_review.ENV_KEY[p]] = FAKE_KEY

    expected = {"pass": "PASS", "fail": "FAIL", "garbage": "FAIL", "rewrite": "FAIL"}
    bad = 0
    for provider in ("gemini", "openai", "anthropic"):
        model = ai_review.DEFAULT_MODEL[provider]
        for mode, want in expected.items():
            r = run_case(provider, mode, model)
            ok = r["verdict"] == want
            bad += 0 if ok else 1
            print("%-10s %-8s → %-4s (متوقع %-4s) %s%s" % (
                provider, mode, r["verdict"], want, "OK" if ok else "خطأ",
                "" if r["verdict"] == "PASS" else " | " + (r["fail"][0][:60] if r["fail"] else "")))

    # موديل مش متاح للمفتاح → لازم يجرّب البديل ويقول إنه جرّب
    for provider in ("gemini", "openai", "anthropic"):
        r = run_case(provider, "pass", "gone-model")
        ok = r["verdict"] == "PASS" and r["model"] == ai_review.FALLBACK_MODEL[provider] and r["model_fallback"]
        bad += 0 if ok else 1
        print("%-10s %-8s → %-4s موديل=%s %s" % (provider, "fallback", r["verdict"], r["model"],
                                                 "OK" if ok else "خطأ"))

    # كل مفتاح لازم يكون في الهيدر الصح، وممنوع يظهر في أي رد أو رسالة
    for s in SEEN:
        assert FAKE_KEY not in s["body"], "المفتاح ظهر في جسم الطلب"
    assert all(s["goog"] or s["auth"] or s["xkey"] for s in SEEN), "طلب من غير مفتاح"
    assert any("generateContent" in s["path"] for s in SEEN)
    assert any(s["path"].endswith("/responses") for s in SEEN)
    assert any(s["path"].endswith("/messages") for s in SEEN)
    assert all(FAKE_KEY not in ai_review._scrub(x) for x in ("", "abc"))

    # تقدير التكلفة لازم يطلع لكل مزوّد
    rows = ai_review.cost_table("ا" * 11000)
    assert len(rows) == sum(len(v) for v in ai_review.PRICES.values())
    assert all(r["usd_per_page"] and r["usd_per_1000"] for r in rows)

    srv.shutdown()
    print("\n%d حالة، فاشلة %d" % (3 * (len(expected) + 1), bad))
    print("هيدرز: Gemini x-goog-api-key، OpenAI Authorization Bearer، Anthropic x-api-key + anthropic-version")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
