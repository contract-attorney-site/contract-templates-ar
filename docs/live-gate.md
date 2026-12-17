# بوابة الفحص اللايف على كل المواقع — `tools/live-gate.mjs`

`tools/publish-check.mjs` بيفحص صفحات المتجر العربي بس (الرئيسية + العقود الثمانية)، وبيقرا الصفحات من الدومين. `tools/live-gate.mjs` بياخد **نفس الفحوص العشرة** ويطبّقها على أي دومين، بمتغير واحد: `--site`. مفيش ملفات ولا كتالوج ولا إعداد لكل موقع.

## التشغيل

    # المتجر العربي: نفس التسعة اللي بيفحصها publish-check
    node tools/live-gate.mjs --site https://arabiccontracts.com --pages tools/gate-pages-store.txt --schema org

    # المتجر الإنجليزي (أول ٦٠ صفحة من السايت ماب)
    node tools/live-gate.mjs --site https://arabiccontracts.com/en --sitemap --limit 60 --schema org

    # مدونة المقالات — ٢١٣ صفحة
    node tools/live-gate.mjs --site https://articles.arabiccontracts.com --sitemap --links 2 --concurrency 4

    # موقع Pageshelf المجاني — ١٣٤ صفحة
    node tools/live-gate.mjs --site https://pageshelf-1jd.pages.dev --sitemap --links 3

    # مدونة المتجر — ٣١ صفحة (Payhip مسموح هنا)
    node tools/live-gate.mjs --site https://pageshelfprintables.blogspot.com --sitemap --links 3 --concurrency 4 --allow-payhip

    # الأربعة مرة واحدة
    sh tools/run-all.sh            # أو: sh tools/run-all.sh --json

الخروج بـ ٠ لو كل الصفحات ١٠/١٠، وبـ ١ لو فيه أي فشل — نفس عقد `publish-check.mjs`، فممكن يتحط في هوك أو في CI من غير تعديل.

## الفحوص العشرة

| # | الفحص | بيفشل لما |
| --- | --- | --- |
| ١ | العنوان والوصف | العنوان بره ١٥–٦٥ حرف، أو الوصف بره ٦٠–١٧٠، أو واحد منهم مش موجود |
| ٢ | قابلة للفهرسة | `noindex` في robots، أو الـcanonical مش على نفس الصفحة |
| ٣ | عنوان H1 | مش واحد بالظبط |
| ٤ | السكيما | مفيش JSON-LD، أو بلوك مش JSON صالح، أو مفيش نوع معروف (`--schema org` بيطلب Organization) |
| ٥ | viewport للموبايل | مفيش أو مش `width=device-width` |
| ٦ | مفيش بيع/سعر | Payhip، دولار، `$` + رقم، «اشترِ عبر»، Buy now، اسم المالك |
| ٧ | الربط الداخلي | أقل من ١٠ لينكات داخلية، أو مفيش ولا صفحة داخلية غير نفسها |
| ٨ | وسيلة تواصل | مفيش فورم ولا mailto/wa.me/whatsapp/اتصل بنا/contact |
| ٩ | الأسئلة ظاهرة | فيه سكيما FAQPage وأسئلتها مش ظاهرة للزائر |
| ١٠ | لينكات الصفحة | لينك تحميل أو صفحة داخلية بيرجع مش ٢٠٠ |

## الفرق عن `publish-check.mjs` (باقي الفحوص زي ما هي)

- **السكيما:** المتجر بيتشغّل بـ`--schema org` (Organization زي الأصل). المدونات بتقبل أي نوع معروف افتراضيًا، لأن صفحة مقال مش صفحة مؤسسة.
- **الفحص العاشر:** الأصل بيفحص `/files/` والكتالوج. هنا بيفحص لحد ٦ لينكات تحميل أو صفحات داخلية (`--links N`)، وبيتخطى `/feeds/` و`?m=1` و`favicon` والصور والـCSS.
- **إعادة المحاولة:** 429/5xx أو انقطاع بيتكرر ٣ مرات قبل ما يتحسب فشل — Blogger بيرجّع 503 تحت الضغط، والفحص من غير إعادة محاولة كان بيطلع ١٥ فشل وهمي في مدونة المقالات.
- **204 مقبول** في فحص اللينكات (favicon وغيره).
- **`--allow-payhip`:** يستثني لينك Payhip من فحص «مفيش بيع». مقصود لمدونة المتجر `pageshelfprintables.blogspot.com` بس: المدونة بتاعة متجر Pageshelf ولينك المنتج المدفوع فيها صح ومطلوب (قرار ١٧ ديسمبر ٢٠٢٦). أي موقع تاني بيتفحص بالوضع الافتراضي.

## نتيجة ١٧ ديسمبر ٢٠٢٦ (قياس لايف، بعد الإصلاحات)

| الموقع | عدّت | اتفحص | الفاضل |
| --- | --- | --- | --- |
| arabiccontracts.com (عربي) | **٩/٩** صفحات البوابة · **٣٩/٣٩** عينة المتجر · **٤١/٤١** عينة المواد القانونية | ٩ + ٣٩ + ٤١ | مفيش |
| arabiccontracts.com/en | **١٥/١٥** | ١٥ | مفيش |
| articles.arabiccontracts.com | **٠/٢١٣** | ٢١٣ | اسم المؤلف ٢١٣ · وصف ١٧٧ · H1 في الرئيسية |
| pageshelf-1jd.pages.dev | **٨٨/١٣٤** | ١٣٤ | العنوان أطول من ٦٥ في ٤٦ |
| pageshelfprintables.blogspot.com | **٠/٣١** | ٣١ | اسم المؤلف ٣١ · عنوان/وصف ١٣ |

إصلاحات ١٧ ديسمبر: ٨٧٠ عنوان طويل اتقصّر (`fix-long-titles.py`)، ٣٨٤ وصف أطول من ١٧٠ اتقصّر (`fix-long-descriptions.py`)، لينك تواصل في فوتر مدونة المتجر، واستثناء Payhip على مدونة المتجر.

## حدود بلوجر (متحلّش من الثيم) — اتأكد بالدليل ١٧ ديسمبر

1. **اسم المؤلف.** بلوجر بيعمل `BlogPosting` JSON-LD لكل مقال، وبياخد الاسم من «الاسم المعروض» في بروفايل Blogger. البروفايل ده قيمته حاليًا `http://abdelaziz55555.blogspot.com/` — حقل للقراءة بس في `draft.blogger.com/profile/edit`، مفيش تعديل. ملف الثيم فيه **صفر** JSON-LD، فأي تعديل فيه مش بيشيل الاسم. الحل الجذري: نقل المدونة لاستضافة عندنا.
2. **وصف الميتا.** الثيم مفيهوش `<meta name="description">`، وبلوجر مابيطبعش وصف غير لما المقال له Search Description. `data:posts` مش متاح جوه `<head>` (جربنا بلوك بـ`data:post.snippets.short` وطلع صفر تاج لايف، ورجّعنا الثيم). الحل: Search Description لكل مقال أو Blogger API.

الثيم الأصلي محفوظ في `/downloads/theme-backup-printables-2026-12-17.xml` (sha256 89cf5dc8…).
