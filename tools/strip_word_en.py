#!/usr/bin/env python3
import glob,re
R=[
 (r'"encodingFormat": "application/vnd\.openxmlformats-officedocument\.wordprocessingml\.document", ', ''),
 (r'Free Word Contract Templates','Free Contract Templates'),
 (r'Free Word Template','Free Contract Template'),
 (r'[Ff]ree Word template','free contract template'),
 (r'free Word files','free contract templates'),
 (r'Free Word template','Free contract template'),
 (r'freeWordtemplate','freecontracttemplate'),
 (r'The Word file is delivered from (?:this|the contract) page','The full text is on the contract page'),
 (r'and the Word file is ready to edit','and it is ready to edit with your own details'),
 (r', each with the full text on its page and a free Word file to download\.',', each with the full text on its page, ready to edit with your own details.'),
 (r', each with its full text on the page and a free Word file\.',', each with its full text on the page, ready to edit with your own details.'),
 (r'Download each one as a Word file, fill in your own details and use it\.','Read each one in full, fill in your own details and use it.'),
 (r'comes as an editable Word file\. There is no email','has its full text on the page, ready to edit. There is no email'),
 (r'One editable Word file, downloaded straight from the contract page\. The full text is on the page too, so what you read is what you edit\.','The full text of the contract, on its page, ready to copy and edit with your own details.'),
 (r'Every template comes as one editable Word file\.','Every template has its full text on the page.'),
 (r'<b>Word</b> <span>for every template</span>','<b>Full text</b> <span>for every template</span>'),
 (r'Word files, no email needed\.','Full text on the page, no email needed.'),
 (r'Preview before download','Full text on the page'),
 (r'<span>Word files</span>','<span>Free</span>'),
 (r'Downloads are temporarily unavailable','Read the full text on the page'),
 (r'make it available for others to download','make it available to others'),
 (r'The file will not open, or it is not what the page describes\. What now\?','The page does not look right. What now?'),
 (r'we will send you a working copy','we will check the page'),
 (r'(?<![A-Za-z])Word (?:file|template)s?\b',''),
]
n=0
for f in glob.glob('en/*.html'):
    s=open(f,encoding='utf-8').read()
    parts=re.split(r'(?s)(<style.*?</style>)',s); o=[]
    for p in parts:
        if not p.startswith('<style'):
            for a,b in R: p=re.sub(a,b,p)
        o.append(p)
    t=''.join(o)
    if t!=s: open(f,'w',encoding='utf-8').write(t); n+=1
print('en changed',n)
