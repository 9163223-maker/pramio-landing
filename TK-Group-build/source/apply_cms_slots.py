"""Install explicit CMS owners in generated page templates, without DOM reserialization.

Run once after the R007 design/RFQ integrations. Repeatable and fails on
unexpected template shape; never replaces an entire generator.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent
p=root/'source/build.py';s=p.read_text()
def once(old,new,marker=None):
    global s
    if marker and marker in s:return
    if s.count(old)!=1:raise SystemExit('Unexpected CMS owner template: '+old[:90])
    s=s.replace(old,new,1)
once('<h1>{h(title)}</h1><p>{h(desc or t["note"])}</p>',
     '<h1 data-cms-field="title">{h(title)}</h1><p data-cms-field="description">{h(desc or t["note"])}</p>',
     '<h1 data-cms-field="title">{h(title)}')
once('<h1>{h(c["hero_title"])}</h1><p>{h(c["hero_lead"])}</p>',
     '<h1 data-cms-field="title">{h(c["hero_title"])}</h1><p data-cms-field="description">{h(c["hero_lead"])}</p>',
     '<h1 data-cms-field="title">{h(c["hero_title"])}')
once(' for item in rows:\n  unit=', ' for index,item in enumerate(rows):\n  unit=', ' for index,item in enumerate(rows):')
once('<span>{h(target)}</span></div>', '<span data-cms-field="spec_{index}">{h(target)}</span></div>', 'data-cms-field="spec_{index}"')
# Only the canonical detail image has productimage class.
once(' return f\'<img src="{BASE}assets/img/{key}.webp"', ' cms=\' data-cms-field="photo"\' if cls==\'productimage\' else \'\'\n return f\'<img src="{BASE}assets/img/{key}.webp"', "cms=' data-cms-field=\"photo\"'")
once(' class="{cls}" {"loading=lazy"', ' class="{cls}"{cms} {"loading=lazy"', 'class="{cls}"{cms}')
once('<p data-cms-route-note hidden></p>', '<p data-cms-route-note data-cms-field="route_note" hidden></p>', 'data-cms-field="route_note"')
once('<p data-cms-document hidden>', '<p data-cms-document data-cms-field="document" hidden>', 'data-cms-field="document"')
# Admin always supported document upload on all existing pages; give each page
# exactly one generated slot, with no vertical gap when no document is published.
once(' t=locale(l);title,body=page(l,t,path);canonical=ORIGIN+link(l,path); desc=seo_desc(l,t,path,title)',
     ' t=locale(l);title,body=page(l,t,path);canonical=ORIGIN+link(l,path); desc=seo_desc(l,t,path,title)\n if \'data-cms-document\' not in body:body+=\'<div class="wrap cms-doc-slot">\'+cms_slots(t)+\'</div>\'',
     "if 'data-cms-document' not in body:")
p.write_text(s)
print('CMS explicit title/lead/spec/photo/route/document slots integrated')
