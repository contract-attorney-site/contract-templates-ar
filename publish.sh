#!/usr/bin/env bash
# نشر المتجر: دفع الفرع الحالي إلى main ثم التحقق من الموقع الحي بنفسه.
# الاستخدام:  ./publish.sh            (دفع عادي)
#             FORCE=1 ./publish.sh    (force-with-lease لو الدفع اترفض)
#             SKIP_VERIFY=1 ./publish.sh  (دفع بلا تحقق — مش منصوح)
set -uo pipefail
cd "$(dirname "$0")"

REMOTE="${REMOTE:-origin}"
TARGET="${TARGET:-main}"
WAIT="${WAIT:-75}"
BASE="https://arabiccontracts.com"
STAMP="$(date +%s)"

say() { printf '%s\n' "$*"; }
fail() { say "FAIL: $*"; FAILED=1; }
FAILED=0

VERIFY_ONLY=0
[ "${1:-}" = "--verify-only" ] && VERIFY_ONLY=1

if [ "$VERIFY_ONLY" = "0" ]; then
say "== 1) فحص ما قبل الدفع"
if [ -n "$(git status --porcelain)" ]; then
  say "شجرة العمل مش نظيفة — اعمل كوميت أو رجّع التعديلات الأول."
  git status --short | head -20
  exit 1
fi
say "الفرع: $(git rev-parse --abbrev-ref HEAD) | الريبو: $(git remote get-url "$REMOTE" 2>/dev/null || echo 'مفيش remote')"

if ! git fetch "$REMOTE" "$TARGET" 2>/dev/null; then
  say "مش قادر أعمل fetch من $REMOTE — الصلاحية ناقصة (توكن أو ربط حساب)."
  exit 1
fi
AHEAD="$(git rev-list --count "$REMOTE/$TARGET..HEAD" 2>/dev/null || echo '?')"
say "كوميتات مستنية النشر: $AHEAD"
if [ "$AHEAD" = "0" ]; then say "مفيش حاجة جديدة — الموقع بالفعل على آخر كوميت."; fi

say "== 2) الدفع إلى $TARGET"
if ! git push "$REMOTE" "HEAD:$TARGET"; then
  if [ "${FORCE:-0}" = "1" ]; then
    say "دفع عادي اترفض — بحاول force-with-lease"
    git push --force-with-lease "$REMOTE" "HEAD:$TARGET" || { say "الدفع فشل حتى مع force."; exit 1; }
  else
    say "الدفع اترفض. لو لازم تكتب فوق التاريخ: FORCE=1 ./publish.sh"
    exit 1
  fi
fi
say "اتدفع. بستنى ${WAIT} ثانية لانتشار GitHub Pages…"
sleep "$WAIT"
fi

if [ "${SKIP_VERIFY:-0}" = "1" ]; then say "تخطّي التحقق بطلب صريح."; exit 0; fi

say "== 3) التحقق من الموقع الحي (بالكاش-باستر، مش من الكاش)"
get() { curl -s --max-time 25 "$1?_cb=$STAMP"; }
code() { curl -s -o /dev/null -w '%{http_code}' --max-time 25 "$1?_cb=$STAMP"; }

HOME_HTML="$(get "$BASE/")"
CAT_HTML="$(get "$BASE/catalog.html")"
CON_HTML="$(get "$BASE/partnership-contract.html")"
TERMS_HTML="$(get "$BASE/terms/")"
BM_HTML="$(get "$BASE/building-materials-supply-contract.html")"

case "$HOME_HTML" in *"(187)"*) say "OK  الرئيسية: العدد (187) ظاهر";; *) fail "الرئيسية: العدد (187) مش ظاهر";; esac
case "$HOME_HTML" in *"<b>()</b>"*) fail "الرئيسية: القوسين الفاضيين لسه موجودين";; *) say "OK  الرئيسية: مفيش قوسين فاضيين";; esac
case "$CAT_HTML" in *"<b>()</b>"*) fail "الكتالوج: القوسين الفاضيين لسه موجودين";; *) say "OK  الكتالوج: مفيش قوسين فاضيين";; esac
case "$CON_HTML" in *"البند ١١-٣"*) say "OK  عقد الشراكة: الإحالة بالأرقام الهندية ظاهرة";; *) fail "عقد الشراكة: الإحالة الهندية مش ظاهرة";; esac
case "$TERMS_HTML" in *"هذا نموذج عام وليس استشارة قانونية"*) say "OK  صفحة الشروط: التنويه موجود";; *) fail "صفحة الشروط: التنويه مش موجود";; esac

# زر التحميل قبل قائمة البنود
pos_dl=$(printf '%s' "$BM_HTML" | grep -bo 'class="dlwrap"' | head -1 | cut -d: -f1)
pos_toc=$(printf '%s' "$BM_HTML" | grep -bo 'بنود العقد' | head -1 | cut -d: -f1)
if [ -n "$pos_dl" ] && [ -n "$pos_toc" ] && [ "$pos_dl" -lt "$pos_toc" ]; then
  say "OK  مواد البناء: زر التحميل قبل قائمة البنود"
else
  fail "مواد البناء: الزر لسه بعد القائمة (dl=$pos_dl toc=$pos_toc)"
fi

OG_CODE="$(code "$BASE/og/legal-fees-contract.jpg")"
[ "$OG_CODE" = "200" ] && say "OK  صورة og الجديدة: 200" || fail "صورة og: كود $OG_CODE"

DOCX_CODE="$(code "$BASE/files/partnership-contract.docx")"
[ "$DOCX_CODE" = "200" ] && say "OK  ملف Word: 200" || fail "ملف Word: كود $DOCX_CODE"

say "== 4) تغطية og:image لكل صفحة في الـsitemap (كل صورة: 200 + نوعها صورة + مش مشتركة)"
if bash "$(dirname "$0")/check_og.sh" "$STAMP"; then
  say "OK  og: كل صفحة ليها صورتها"
else
  fail "og: فيه صفحات ناقصة أو صور مش موجودة (التفاصيل فوق)"
fi

say ""
if [ "$FAILED" = "0" ]; then
  say "النتيجة: كل الفحوصات عدّت — التغييرات وصلت الموقع الحي."
  exit 0
else
  say "النتيجة: فيه فحوصات فشلت — التغييرات ماوصلتش (أو الكاش لسه). استنى دقيقة وأعد: bash verify_live.sh"
  exit 2
fi
