# Gates

Every gate below runs in `.githooks/pre-push` (install once per clone with
`git config core.hooksPath .githooks`) and in `tools/push.sh`, which runs the
same hook before pushing. A gate that exits non-zero stops the push.

| Gate | Checks | Fails when |
| --- | --- | --- |
| `tools/check-links.py` | every contract-name link | a link whose text is a catalog contract name points at a list page (`/catalog.html`, `/all-templates.html`, `/which-contract.html`, `/all-pages.html`, `/namadhij/…`) although that contract has its own page |
| `tools/check-counts.py` | the numbers shown on the home page and the catalog | chips ≠ nav ≠ cards ≠ `catalog-index.json` rows, or the category total is not 1223 / 15 |
| `tools/check-glued.py` | hidden separators between words | an inline `font-size:0` sits on text, a CSS rule zeroes a separator element (sep/dot/middot/bull/divider/dash/slash), or a stylesheet zeroes a link wrapper without ever giving links real spacing (`margin-inline` / `margin` / `gap` / `word-spacing`) |

`check-glued.py` exists because hiding the separator between two words welds
them together: "قانونية" + "مصرية" renders as "قانونيةمصرية". It happened twice
in the footer, so the fix (real spacing, never `font-size:0` on a separator) is
now enforced instead of remembered.

Run any gate on its own from the repo root:

    python3 tools/check-links.py
    python3 tools/check-counts.py
    python3 tools/check-glued.py

`check-glued.py` takes an optional directory argument, which is how it is
tested against a fixture that must fail.

## Sitemap gate: run it in the right order

`tools/sitemap.py --check` compares the `<loc>` set of the committed
`sitemap.xml` with the pages in the repo. `<lastmod>` is derived from `git log`,
which makes the order of the two commits matter:

    # 1. commit the page changes first
    git commit -am "content: ..."
    # 2. then regenerate the sitemap so lastmod picks up the new commit date
    python3 tools/sitemap.py
    # 3. commit the sitemap
    git commit -am "sitemap: ..."

Generating the sitemap *before* committing the pages leaves every changed page a
day stale in `<lastmod>`; the gate still passes (it compares links), but the
dates are wrong until the next regeneration.

### Two ways a clean clone used to fail this gate

1. **The generator was not in the repo.** `tools/sitemap.py` existed on disk but
   `.git/info/exclude` ignores `tools/`, so it was never committed and
   `sh .githooks/pre-push` died with `can't open file 'tools/sitemap.py'` on any
   fresh clone. New files under `tools/` need `git add -f`. Check with
   `git ls-tree -r --name-only HEAD -- tools/`.
2. **`--check` compared the whole file.** A byte comparison made a clean clone
   fail whenever `<lastmod>` differed, which is always in a `--depth 1` clone
   (no history) and common when the sitemap was generated before the page
   commit. The check now compares `<loc>` only and prints the missing/extra
   URLs, so a shallow clone passes too.

Verify both with a throwaway clone, not in your working copy:

    git clone --depth 1 <repo> /tmp/cc && cd /tmp/cc && sh .githooks/pre-push

## حكم التباين: من البكسل مش من الـCSS (١٣ ديسمبر ٢٠٢٦)

أى حكم على تباين نص لازم ييجى من `getImageData` على بكسل حقيقى: لقطة للعنصر →
قصّ حوالين النص → لون الخلفية ولون النص من الصورة نفسها → نسبة WCAG.

`getComputedStyle` **ممنوع** كأساس للحكم: بيكذب مع التدرّجات (`background-image`),
والعناصر المخفية، ونسخ الطباعة، والخلفيات الشفافة على أب ملون. أى رقم تباين من
غير ذكر الطريقة (بكسل ولا CSS) مرفوض.

مثال حقيقى: `seasonal-employment` — الـCSS قال ٨٫٨٦:١ للسطر الدعائى، والبكسل قال
١٫٢٨:١ (نص `#4a4a4a` على كحلى `(23,59,106)`).

## مفيش عنصر نصى برّه كارت العقد

كل عنصر نصى (`h1`–`h4` · `p` · `li` · `td` · `span`) لازم يكون جوه
`#contract-fulltext` (الكارت الأبيض). عنصر برّه الكارت بيقع على خلفية الهيرو
الكحلى وبيبقى غير مقروء. البوابة تفشل لو حصل.

مثال حقيقى: `seasonal-employment` — كتلة `<div id="ft-sec-sig">` وجدول التوقيعات
كانوا بعد `#related-contracts`، فالنص الأبيض وقع على خلفية بيضاء (١:١). اتنقلوا
جوه الكارت، والقياس من البكسل بقى ١٥٫٤:١ (٣٩٠) و١٤٫٢٣:١ (١٢٨٠).
