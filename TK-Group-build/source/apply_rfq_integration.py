"""Integrate only the RFQ generator contract and its isolated CSS after design.

Usage: python3 source/apply_rfq_integration.py [path-to-TK-Group-build]
Repeatable; refuses unknown generator shape instead of silently changing layout.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent
build=root/'source/build.py'
s=build.read_text()
if 'from rfq import fields,market_aliases' not in s:
    if 'from rfq import fields\n' in s:s=s.replace('from rfq import fields\n','from rfq import fields,market_aliases\n',1)
    else:
        anchor='from content import *\n'
        if s.count(anchor)!=1: raise SystemExit('Unexpected build.py import')
        s=s.replace(anchor,anchor+'from rfq import fields,market_aliases\n',1)
if 'def fields(l,t,supplier=False):' in s:
    a=s.index('def fields(l,t,supplier=False):')
    b=s.index('def product_methods(',a)
    s=s[:a]+'''def formsec(l,t,supplier=False,standalone=False,market=''):
 return sec(t,'<div class="box formbox">'+fields(l,t,supplier,market)+'</div>',title=None if standalone else t['suppliers'] if supplier else t['request'],lead=None if standalone else t['supplier_intro'] if supplier else t['buyer_intro'])
'''+s[b:]
elif "def formsec(l,t,supplier=False,standalone=False,market=''):" not in s:
    raise SystemExit('Unexpected RFQ generator shape')
legacy="'market':t['markets_list'][path.split('/')[1]]"
canonical="'market':path.split('/')[1]"
if legacy in s:s=s.replace(legacy,canonical)
elif canonical not in s:raise SystemExit('Unexpected market RFQ link')
if 'data-rfq-markets=' not in s:
    needle='<body><a class="skip"'
    if s.count(needle)!=1:raise SystemExit('Unexpected body marker')
    s=s.replace(needle,'<body data-rfq-markets="{h(json.dumps(t["markets_list"],ensure_ascii=False))}"><a class="skip"',1)
if 'data-rfq-market-aliases=' not in s:
    if s.count('<body ')!=1:raise SystemExit('Unexpected generated body')
    s=s.replace('<body ','<body data-rfq-market-aliases="{h(json.dumps(market_aliases(),ensure_ascii=False))}" ',1)
build.write_text(s)
css=root/'overlay/assets/style.css'
new=(root/'source/rfq-style.css').read_text().strip()
old=css.read_text()
if '/* R007 RFQ:' not in old:css.write_text(old.rstrip()+'\n\n'+new+'\n')
print('R007 progressive RFQ integrated without replacing other generator/CSS blocks')
