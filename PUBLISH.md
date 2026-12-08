# النشر في ٥ سطور

1. `python3 tools/publish_bundle.py main` — لازم يقول **جاهزة للدفع بأمر واحد** (بيعدد الملفات والحجم ويأكد إن كل صور og موجودة ومفيش لينك داخلي مكسور).
2. `./publish.sh` — بيعمل fetch، يدفع `HEAD` على `main`، يستنى ٧٥ ثانية انتشار GitHub Pages.
3. نفس السكربت بيكمل لوحده بالتحقق الحي: العدد (187)، القوسين الفاضيين، الإحالة بالأرقام الهندية، تنويه الشروط، زر التحميل قبل البنود، ملف Word، وتغطية og لكل صفحة في الـsitemap (`check_og.sh`).
4. لو أي فحص فشل: استنى دقيقة وشغّل `bash verify_live.sh` تاني (السبب غالبًا كاش). لو فضل فاشل، الموقع مش منشور صح — متقولش «اتنشر».
5. مفيش خطوة يدوية بعد الدفع: كل الملفات (صور og، sitemap، ملفات Word) متولدة ومتكومتة قبل الدفع.

# النشر

الموقع: `arabiccontracts.com` — GitHub Pages من ريبو `contract-attorney-site/contract-templates-ar`، الفرع المنشور `main`.
كل الشغل الحالي على الفرع المحلي `batch-1-cleanup`، ١٧ كوميت، مش مرفوع.

## اللي محتاجينه (حاجة واحدة بس)

صلاحية كتابة على الريبو، بواحدة من طريقتين:

1. **ربط حساب GitHub** من رابط الربط اللي بيولّده الوكيل (خطوة واحدة من صاحب الحساب، ثواني).
2. **توكن fine-grained** على الريبو ده بس، بصلاحية `Contents: Read and write`. مفيش صلاحيات تانية مطلوبة.

الصلاحية دي بتغطي: الدفع، والملفات، والصور. Pages نفسها مش محتاجة أي إعداد — بتتحدّث لوحدها لما `main` يتغيّر.

## الخطوات بالترتيب

1. الصلاحية تتوفر.
2. `git fetch origin` يتأكد إن `main` الحالي هو `0afc487` (آخر كوميت منشور). لو حد دفع حاجة تانية، لازم دمج قبل الدفع.
3. `./publish.sh` — بيدفع `HEAD` إلى `main`، بيستنى ٧٥ ثانية، وبعدها بيقيس الموقع الحي بنفسه.
4. لو الدفع اترفض لاختلاف تاريخ: `FORCE=1 ./publish.sh` (بيستخدم `--force-with-lease`، مش force أعمى).
5. لو الفحوصات فشلت بعد الدفع، مش معناها إن الدفع فشل — معناه إن Pages لسه بينتشر أو الكاش لسه. استنى دقيقة و`./verify_live.sh`.

## اللي بيتأكد منه بعد الدفع (الاسكربت بيعمله لوحده)

| الصفحة | الشرط |
|---|---|
| `/` | العدد `(187)` ظاهر، ومفيش `<b>()</b>` |
| `/catalog.html` | مفيش `<b>()</b>` |
| `/partnership-contract.html` | الإحالة «البند ١١-٣» بالأرقام الهندية |
| `/terms/` | تنويه «هذا نموذج عام وليس استشارة قانونية» |
| `/building-materials-supply-contract.html` | زر التحميل قبل «بنود العقد» |
| `/og/legal-fees-contract.jpg` | كود ٢٠٠ (صورة og الجديدة) |
| `/files/partnership-contract.docx` | كود ٢٠٠ |

كل الطلبات بكاش-باستر `?_cb=<timestamp>` عشان ما تتقريش من كاش Cloudflare.

## اللي مستني النشر — بالاسم

| # | الحاجة | الحجم |
|---|---|---|
| ٢ | معاينات الكروت من أول صفحة نص (بدل الأغلفة الكحلي) | ٣٢٧ ملف صورة |
| ٣ | صور og الجديدة بالورقة جوّه الإطار + هوامش ٦٠px | ٢٠١ صورة |
| ٤ | ملفات Word العشرة بعد توحيد الأرقام الهندية وإزالة حروف التحكم | ١٠ ملفات |
| ٥ | زر التحميل فوق قائمة البنود | ٤٠ صفحة |
| ٦ | الأرقام الهندية في نص العقد + إزالة ٦٧٤ حرف تحكم | ١٠ صفحات |
| ٧ | `scope` على رؤوس الجداول (وصولية) | ٢٥٠٦ خلية في ١٨٧ صفحة |
| ٨ | العدد `(187)` بدل القوسين الفاضيين | index + catalog |
| ٩ | تنويه صفحة الشروط | `terms/index.html` |
| ١٠ | ميتا `og:image` للنسخة الإنجليزية | ٤ صفحات + ٥ صور |
| ١١ | إصلاحات القالب: فوتر بلا قص، شارة بلا أوفر فلو، روابط واتساب `%s`، شعار بلا قص | كل الصفحات |

الإجمالي: **١٧ كوميت، ١١٠٢ ملف** (٣٢٧ أصل معاينة + ٢٠١ og + ١٠ docx + ٥ ملفات en + أدوات + صفحات).

## الـ٣٣٩ صفحة تحويل — قرار: تفضل مكانها

كان في كوميت `99714a30d` حذف لـ٣٣٩ صفحة، واتقرر **إلغاء الحذف** ورجّعهم كلهم.

السبب: هم مش صفحات محتوى، هم تحويلات قديمة (١٠٦٣ بايت للواحد، `noindex`، meta refresh إلى `/catalog.html`، وإجمالي ٣٥٢ كيلوبايت). شغلهم إن أي لينك قديم يودّي الكتالوج بدل ما يقع على ٤٠٤ — وتكلفتهم صفر. حذفهم بيخسّر الفايدة دي مقابل مفيش.

لو حبينا ننضّف بعدين: البديل **301 على كلاودفلير (Bulk Redirects)** يحوّل الـ٣٣٩ مسار للكتالوج، وبعدها الحذف يبقى آمن. مش حذف مباشر.

## ملاحظات

- `_redirects` مش بيشتغل على GitHub Pages. التحويلات الحقيقية محتاجة Cloudflare Bulk Redirects أو صفحات HTML مولّدة — لسه ماتعملتش.
- أي صورة معاينة أو og جديدة بتتقري من الكاش، فالمتصفح ممكن يوري القديم لحد ما `?v=` يتغير (الاسكربتات بتعمله تلقائي).

## Cloudflare email obfuscation — any address typed in HTML is rewritten

Measured on the live site 2026-12-09: an address written literally in a page comes back from the CDN as
`href="/cdn-cgi/l/email-protection#..."` with the visible text replaced by `[email protected]`.
Entity-encoding the address (`&#99;...`) does **not** survive either.

Working pattern: keep no literal address in the HTML. Emit an element and build the address at runtime:

```html
<a id="support-mail" href="#"><span id="support-mail-text"></span></a>
<script>(function(){var a=document.getElementById("support-mail"),t=document.getElementById("support-mail-text");
if(!a||!t)return;var e=String.fromCharCode(99,111,110,116,114,97,99,116,115,116,111,114,101,50,48,50,55,64,111,117,116,108,111,111,107,46,99,111,109);
t.textContent=e;a.setAttribute("href","mailto:"+e);})();</script>
```

Verified live: text and `mailto:` both correct, zero `/cdn-cgi/l/email-protection` references on the page.
The alternative is turning Email Address Obfuscation off in the Cloudflare dashboard, which is the domain owner's setting, not the repo's.

## ناڤ الموبايل: مسارَان شغّالان — لا تُوحَّدهما

- `/sponsors/` بيفتح بمفتاحه القديم (`.open` على عنصر الناڤ) + معالجه القديم داخل الصفحة.
- بقية الموقع بيفتح بـ`data-open` عن طريق `/assets/mobile-menu.js`.
- الصفحة بتحمّل السكريبت الموحّد كمان (بياخد نسخة من الناڤ)، فالمسارَان شغّالان معًا. **قياس حقيقي عند ٣٩٠ بكسل: مقفول 0 → مفتوح 384.6 بكسل → مقفول 0.**
- **قاعدة:** أي تنضيف جاي **مايشيلش** `.open` من CSS ولا من جافاسكريبت صفحة الرعاية، ومايشيلش معالجها الداخلي. توحيد الصفحة على `data-open` لوحده بيقتل ناڤها في صمت.
