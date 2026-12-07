#!/usr/bin/env python3
"""مقارنة برمجية: نص الصفحة = نص ملف Word، سطر بسطر، والجداول مشمولة."""
import re, sys, json, html as H, difflib
from html.parser import HTMLParser
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

BLOCK_TAGS = {'p', 'h1', 'h2', 'h3', 'h4', 'li', 'div', 'tr', 'td', 'th'}

class PageText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines = []; self.buf = []; self.skip = 0
        self.in_table = 0; self.row = None; self.cell = None
    def handle_starttag(self, tag, attrs):
        if tag in ('style', 'script'):
            self.skip += 1
        elif tag == 'table':
            self.in_table += 1
        elif tag == 'tr':
            self.row = []
        elif tag in ('td', 'th'):
            self.cell = []
    def handle_endtag(self, tag):
        if tag in ('style', 'script'):
            self.skip = max(0, self.skip - 1)
        elif tag in ('td', 'th'):
            if self.row is not None and self.cell is not None:
                _c = ' '.join(''.join(self.cell).split())
                if _c and (not self.row or self.row[-1] != _c):
                    self.row.append(_c)
            self.cell = None
        elif tag == 'tr':
            if self.row:
                self.lines.append(' | '.join(self.row))
            self.row = None
        elif tag == 'table':
            self.in_table = max(0, self.in_table - 1)
        elif tag in BLOCK_TAGS and not self.in_table:
            self.flush()
    def handle_data(self, data):
        if self.skip:
            return
        if self.cell is not None:
            self.cell.append(data)
        elif not self.in_table:
            self.buf.append(data)
    def flush(self):
        t = ' '.join(''.join(self.buf).split())
        if t:
            self.lines.append(t)
        self.buf = []

NOTE = 'This is an English translation of the Arabic original. If there is any discrepancy, the Arabic text prevails.'

def _block(s):
    """the exact slice of <div id="contract-fulltext"> ... matching </div>"""
    i = s.find('<div id="contract-fulltext"')
    if i < 0:
        raise SystemExit('page block not found')
    depth = 0; k = i
    while True:
        nxt_open = s.find('<div', k + 1)
        nxt_close = s.find('</div>', k + 1)
        if nxt_close < 0:
            return s[i:]
        if 0 <= nxt_open < nxt_close:
            depth += 1; k = nxt_open
        elif depth == 0:
            return s[i:nxt_close + 6]
        else:
            depth -= 1; k = nxt_close

def page_lines(path):
    import re as _re
    s = open(path, encoding='utf-8').read()
    s = _re.sub(r'<p class="file-hash">.*?</p>', '', s, flags=_re.S)
    s = _block(s)
    p = PageText(); p.feed(s); p.flush()
    return [x for x in p.lines if x.strip() != 'نص العقد الكامل']

def docx_lines(path):
    doc = Document(path)
    out = []
    for child in doc.element.body.iterchildren():
        if child.tag.endswith('}p'):
            t = ' '.join(Paragraph(child, doc).text.split())
            if t and t != NOTE:
                out.append(t)
        elif child.tag.endswith('}tbl'):
            tb = Table(child, doc)
            for row in tb.rows:
                cells = [' '.join(c.text.split()) for c in row.cells]
                ded = []
                for c in cells:
                    if c and (not ded or ded[-1] != c):
                        ded.append(c)
                out.append(' | '.join(ded))
    return out

def main():
    page_path, docx_path = sys.argv[1], sys.argv[2]
    a = docx_lines(docx_path)
    b = page_lines(page_path)
    d = list(difflib.unified_diff(a, b, 'docx', 'page', lineterm=''))
    wa = sum(len(x.split()) for x in a)
    wb = sum(len(x.split()) for x in b)
    print('docx lines %d  page lines %d  diff lines %d' % (len(a), len(b), len(d)))
    print('docx words %d  page words %d' % (wa, wb))
    if d:
        print('\n'.join(d[:60]))
    print('IDENTICAL' if not d else 'MISMATCH')
    return 0 if not d else 1

if __name__ == '__main__':
    sys.exit(main())
