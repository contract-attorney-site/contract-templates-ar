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
