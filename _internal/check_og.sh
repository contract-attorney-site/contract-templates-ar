#!/usr/bin/env bash
# فحص تغطية og:image: كل صفحة في الـsitemap لازم يكون ليها og:image
# (١) موجود في الصفحة، (٢) بيرجّع 200، (٣) content-type بيبدأ بـ image، (٤) مش مشترك مع صفحة تانية.
# الاستخدام:  bash check_og.sh            (على الموقع الحي)
#             BASE=http://127.0.0.1:8099 bash check_og.sh   (على نسخة محلية)
#             LIMIT=20 bash check_og.sh  (أول ٢٠ صفحة بس، للتجربة)
set -uo pipefail
BASE="${BASE:-https://arabiccontracts.com}"
STAMP="${1:-$(date +%s)}"
PAR="${PAR:-10}"
LIMIT="${LIMIT:-0}"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

MAN="$(dirname "$0")/tools/og_manifest.json"
if [ -f "$MAN" ]; then
  python3 -c 'import json,sys; m=json.load(open(sys.argv[1])); [print(k+"\t"+v["file"]+"\t"+v["kind"]) for k,v in m.items()]' "$MAN" > "$TMP/man.tsv" 2>/dev/null || : > "$TMP/man.tsv"
else
  : > "$TMP/man.tsv"
fi
MANSZ="$(wc -l < "$TMP/man.tsv" | tr -d ' ')"

curl -s --max-time 30 "$BASE/sitemap.xml?_cb=$STAMP" \
  | grep -o '<loc>[^<]*</loc>' | sed 's#</\?loc>##g' > "$TMP/urls"
TOTAL="$(wc -l < "$TMP/urls" | tr -d ' ')"
if [ "$TOTAL" -lt 100 ]; then
  printf 'FAIL: الـsitemap رجّع %s رابط بس — مش معقول، الفحص واقف.\n' "$TOTAL"
  exit 2
fi
if [ "$LIMIT" != "0" ]; then head -n "$LIMIT" "$TMP/urls" > "$TMP/urls2"; mv "$TMP/urls2" "$TMP/urls"; fi
printf 'صفحات في الـsitemap: %s (بفحص %s) | مانيفست: %s\n' "$TOTAL" "$(wc -l < "$TMP/urls" | tr -d ' ')" "$MANSZ"

check_one() {
  u="${1/#https:\/\/arabiccontracts.com/$BASE}"; cb="$2"
  page="$(curl -s --max-time 25 "$u?_cb=$cb")"
  if [ -z "$page" ]; then printf 'BAD\t%s\tالصفحة فاضية أو مش راجعة\n' "$u"; return; fi
  img="$(printf '%s' "$page" | grep -oE '<meta[^>]*og:image[^>]*>' | head -1 \
        | grep -oE 'content="[^"]*"' | head -1 | sed 's/^content="//;s/"$//')"
  img="${img/#https:\/\/arabiccontracts.com/$BASE}"
  if [ -z "$img" ]; then printf 'BAD\t%s\tمفيش og:image\n' "$u"; return; fi
  hdr="$(curl -sI --max-time 25 "$img" | tr -d '\r')"
  code="$(printf '%s' "$hdr" | grep -iE '^HTTP/' | tail -1 | awk '{print $2}')"
  ctype="$(printf '%s' "$hdr" | grep -iE '^content-type:' | tail -1 | sed 's/^[Cc]ontent-[Tt]ype: *//')"
  if [ -n "$MANSZ" ] && [ "$MANSZ" != "0" ]; then
    exp="$(awk -F'\t' -v k="$1" '$1==k{print $2}' "$TMP/man.tsv")"
    kind="$(awk -F'\t' -v k="$1" '$1==k{print $3}' "$TMP/man.tsv")"
    if [ -z "$exp" ]; then printf 'BAD\t%s\tالصفحة مش في المانيفست (صورتها مش متولدة بالقاعدة)\n' "$u"; return; fi
    gotrel="${img/#$BASE\//}"
    if [ "$gotrel" != "$exp" ]; then printf 'BAD\t%s\tالصورة مش بتاعة الصفحة: متوقع %s\n' "$u" "$exp"; return; fi
  fi
  if [ "$code" != "200" ]; then printf 'BAD\t%s\t%s كود %s\n' "$u" "$img" "$code"; return; fi
  case "$ctype" in
    image/*) printf 'OK\t%s\t%s\n' "$u" "$img" ;;
    *)       printf 'BAD\t%s\t%s نوع المحتوى %s (مش صورة)\n' "$u" "$img" "${ctype:-مفيش}" ;;
  esac
}
export TMP MANSZ
export -f check_one

xargs -a "$TMP/urls" -d '\n' -P "$PAR" -I{} bash -c 'check_one "$@"' _ {} "$STAMP" > "$TMP/out"

OKN="$(grep -c '^OK' "$TMP/out")"
BADN="$(grep -c '^BAD' "$TMP/out")"
DUPN="$(grep '^OK' "$TMP/out" | cut -f3 | sort | uniq -d | wc -l | tr -d ' ')"

printf 'og موجود وصورة: %s | مشاكل: %s | صور مشتركة بين أكتر من صفحة: %s\n' "$OKN" "$BADN" "$DUPN"
if [ "$BADN" != "0" ]; then
  printf 'أول المشاكل:\n'
  grep '^BAD' "$TMP/out" | head -12 | awk -F'\t' '{printf "  - %s :: %s\n", $2, $3}'
fi
if [ "$DUPN" != "0" ]; then
  printf 'صور مشتركة:\n'
  grep '^OK' "$TMP/out" | cut -f3 | sort | uniq -d | head -8 | while read -r d; do
    printf '  - %s ← %s صفحة\n' "$d" "$(grep -c "	$d\$" "$TMP/out")"
  done
fi

if [ "$BADN" = "0" ] && [ "$DUPN" = "0" ]; then exit 0; fi
exit 1
