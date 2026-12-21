# محتاج خطوة المالك

بنود مش قابلة للتنفيذ من الريبو، ومحتاجة خطوة من المالك (أو حد عنده صلاحية اللوحة).

| # | البند | اللي محتاج يتعمل بالظبط | الحالة | تاريخ |
|---|---|---|---|---|
| ١ | `/civil-code-131-1948/article-148.html` بيعمل 301 على `chapter-01.html` | الصفحة موجودة في الريبو وسليمة، ومفيش قاعدة ليها في `redirects.json` ولا `_redirects` (٩ قواعد بس). الـ301 جاي من **قاعدة على مستوى Cloudflare (edge)** — الطلب بـcache-bust بيرجع 301 برضه. المطلوب: **Cloudflare Dashboard → Rules (Redirect Rules / Bulk Redirects) → شيل القاعدة اللى بتحوّل `/civil-code-131-1948/article-148.html` لـ`/civil-code-131-1948/chapter-01.html`**. بعد شيلها الصفحة هتخدم 200 على طول، ومحتاجة ترجع للـsitemap في نفس الدفعة. | مفتوح | ٢١ ديسمبر ٢٠٢٦ |

| ٢ | الخمس صفحات الجديدة (`hr-employee-data-request` · `hr-employee-general-record` · `hr-handbook-distribution-and-amendment-log` · `hr-secondment-assignment` · `hr-secondment-completion-report`) كلها بتعمل **301** على صفحات المجموعات | الصفحة الأولى **اتعملت واتنشرت** (كوميت `9e07daf9`) وفي الريبو والـsitemap، بس **قاعدة على مستوى Cloudflare (edge) بتحوّل كل slug منهم لصفحة `collections/…`** — مش في `redirects.json` ولا `_redirects`. المطلوب: **Cloudflare Dashboard → Rules (Redirect Rules / Bulk Redirects) → شيل الخمس قواعد** اللى بتحوّل `/<slug>.html` لـ`/collections/…`. بعد شيلها الصفحات هتخدم 200 على طول، والباقي (٤ صفحات) هتتعمل وتنشر عادي. | مفتوح | ٢١ ديسمبر ٢٠٢٦ |
