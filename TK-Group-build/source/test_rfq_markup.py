"""Static contract for seven localized buyer/supplier progressive forms."""
from html.parser import HTMLParser
from pathlib import Path
import json

class FormParser(HTMLParser):
    def __init__(self):
        super().__init__();self.body={};self.forms=[];self.form=None;self.in_details=0;self.details=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='body':self.body=a
        if tag=='form' and 'data-rfq' in a:self.form={'attrs':a,'inputs':[],'labels':[],'details':[]};self.forms.append(self.form)
        if self.form is None:return
        if tag=='details' and 'data-rfq-details' in a:self.in_details+=1;self.form['details'].append(a)
        if tag in ['input','select','textarea'] and 'name' in a:self.form['inputs'].append((a,self.in_details>0))
        if tag=='label' and 'for' in a:self.form['labels'].append(a['for'])
    def handle_endtag(self,tag):
        if self.form is None:return
        if tag=='details' and self.in_details:self.in_details-=1
        if tag=='form':self.form=None

BASE=Path(__file__).resolve().parent.parent/'TK-Group'
catalog=json.loads((BASE/'assets/catalog.json').read_text())
count=0
for lang in catalog['languages']:
    for kind,path in [('buyer','rfq'),('buyer','buyers'),('supplier','suppliers')]:
        parser=FormParser();parser.feed((BASE/lang/path/'index.html').read_text())
        assert len(parser.forms)==1,(lang,path,'form count')
        form=parser.forms[0];assert form['attrs'].get('data-pending') and form['attrs'].get('data-unconfirmed') and form['attrs']['data-pending']!=form['attrs']['data-unconfirmed'],(lang,path,'RFQ status localization');inputs=dict((a['name'],(a,details)) for a,details in form['inputs'])
        assert len(inputs)==len(form['inputs']),(lang,path,'duplicate inputs')
        assert len(form['details'])==1 and 'open' not in form['details'][0],(lang,path,'optional details initially closed')
        required=[a['name'] for a,details in form['inputs'] if 'required' in a]
        place='destination' if kind=='buyer' else 'location'
        assert required==['product','volume',place,'company','name','country','email','consent'],(lang,path,required)
        for name in required:assert not inputs[name][1],(lang,path,'hidden required input',name)
        for name in ['requirements','message','attachment']+(['packaging','transport','incoterms','delivery_date'] if kind=='buyer' else ['crop','price','vat','cleaning','rail']):
            assert inputs[name][1] and 'required' not in inputs[name][0],(lang,path,'optional not inside details',name)
        for name,token in [('company','organization'),('name','name'),('country','country-name'),('email','email'),('phone','tel')]:
            assert inputs[name][0]['autocomplete']==token,(lang,path,name)
        assert inputs['volume'][0]['inputmode']=='decimal'
        assert 'value' not in inputs['country'][0] and 'value' not in inputs[place][0]
        assert kind==inputs['kind'][0]['value'] and inputs['language'][0]['value']==lang
        if kind=='buyer':
            assert inputs['market_context'][0]['value']=='' and not inputs['market_context'][1]
            assert 'market_context' in json.loads(form['attrs']['data-errors'])
        else:assert 'market_context' not in inputs
        visible=[a['id'] for a,_ in form['inputs'] if 'id' in a]
        assert all(id in form['labels'] for id in visible),(lang,path,'orphan field label')
        markets=json.loads(parser.body['data-rfq-markets'])
        aliases=json.loads(parser.body['data-rfq-market-aliases'])
        assert len(markets)==12 and aliases['индия']=='india' and aliases['india']=='india',(lang,path,'market map')
        count+=1
print(f'Progressive RFQ HTML contract PASS {count} forms (7 languages × RFQ/buyers/suppliers)')
