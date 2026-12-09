# مفتاح المراجع الآلي (AI_REVIEW) — تعليمات للـpusher

## القاعدة

- المفتاح محفوظ في الخزنة باسم **`GEMINI_API_KEY (مراجع AI)`**، الحقل الوحيد `password`.
- ممنوع يتكتب في أي ملف في الريبو، وممنوع في `.env` متعقّب بـgit، وممنوع في اللوج أو في رسالة.
- `tools/ai_review.py` بيقرأ `GEMINI_API_KEY` من البيئة بس. لو مش موجود، `tools/contract_gate.py` بيتخطى خطوة المراجع ويقول كده، وباقي البوابة بتشتغل عادي.
- كل خرج وكل رسالة خطأ بتمر على `_scrub`، فالمفتاح مايتطبعش حتى لو المزوّد رجّعه في نص الخطأ.

## الطريقة أ (المستحسن): GitHub Actions secret

1. Repo → Settings → Secrets and variables → Actions → **New repository secret** → الاسم `GEMINI_API_KEY`.
2. في الـworkflow اللي بيشغّل البوابة:

```yaml
- name: بوابة العقود + المراجع الآلي
  env:
    GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
    AI_REVIEW_PROVIDER: gemini
  run: python3 tools/contract_gate.py --all
```

3. لو الـsecret مش مضاف، الخطوة بتتخطى والـworkflow بيكمل. عايز تمنع النشر من غير مفتاح؟ شيل التخطي: `python3 tools/ai_review.py --check-keys` واقرأ الناتج في خطوة قبلها.

## الطريقة ب: بوكس/سيرفر بيشغّل البوابة يدوي

- المفتاح في ملف محمي بره الريبو:

```bash
sudo install -m 600 /dev/null /etc/arabiccontracts/gemini.key
# الصق المفتاح جوّه الملف بمحرر، مش على سطر الأوامر
```

- سطر التشغيل (المفتاح مايتطبعش، ومايدخلش `.bash_history` لأنه جوه استبدال):

```bash
GEMINI_API_KEY="$(cat /etc/arabiccontracts/gemini.key)" python3 tools/contract_gate.py --all
```

- أو من الخزنة مباشرة لو البوكس عليه أدوات الوكيل:

```bash
tools vault write-file --name "GEMINI_API_KEY (مراجع AI)" --field password   # بيرجّع مسار ملف 0600
GEMINI_API_KEY="$(cat <المسار>)" python3 tools/contract_gate.py --all
```

وامسح الملف بعد التشغيل.

## قبل ما تشغّل على الكل

```bash
python3 tools/ai_review.py --check-keys                                  # المفتاح موجود ولا لأ، من غير طباعته
python3 tools/ai_review.py --page fixed-term-employment.html --dry-run   # اختبار التوصيل برد ثابت
python3 tools/ai_review.py --page fixed-term-employment.html             # مراجعة حقيقية لصفحة واحدة
```

لو صفحة واحدة طلعت PASS، شغّل البوابة على الكل.

## سطور التشغيل

| الغرض | السطر |
|---|---|
| كل الصفحات + مراجع آلي | `python3 tools/contract_gate.py --all` |
| بدون مراجع آلي | `python3 tools/contract_gate.py --all --no-ai` |
| اختبار الدمج من غير مفتاح | `python3 tools/contract_gate.py --pages <slug> --ai-dry-run` |
| مزوّد تاني | `AI_REVIEW_PROVIDER=openai` + `OPENAI_API_KEY`، أو `anthropic` + `ANTHROPIC_API_KEY` |

أي FAIL من المراجع = الصفحة FAIL والبوابة `exit 1`، فالنشر يتوقف.

## التكلفة

- صفحة واحدة على `gemini-2.5-flash-lite`: حوالي **0.0007 دولار** (0.68 دولار لكل ١٠٠٠ صفحة).
- الجدول الكامل لكل مزوّد: `python3 tools/ai_review.py --cost-table`.

## لو المفتاح اتكشف

- امسحه من Google AI Studio واعمل واحد جديد، وحدّث الـsecret أو الملف. مفيش حاجة في الريبو تتغير.

## ملاحظة على الموديل

- `gemini-2.5-flash` متوقف من عند Google والطلبات بتتحول لـ`gemini-3.5-flash-lite`. السكربت بيستخدم `gemini-2.5-flash-lite`، ولو المفتاح مايقبلوش (الوصول محدود لمين استخدم موديلات 2.5 قبل كده) بيجرّب `gemini-3.5-flash-lite` تلقائيًا وبيطبع تحذير.
