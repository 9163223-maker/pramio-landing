"""Build a non-binding EN/RU company profile using approved public identity.
Run with Python/reportlab, Inkscape installed. Fonts are local DejaVu Sans.
The canonical commercial data module and historical logo are inputs; no external fetch.
"""
import argparse,sys,subprocess,tempfile
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
p=argparse.ArgumentParser()
p.add_argument('--source-dir',type=Path,required=True)
p.add_argument('--logo',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
sys.path.insert(0,str(a.source_dir.resolve()))
from commercial import commercial
a.out.mkdir(parents=True,exist_ok=True)
for name,file in [('DV','DejaVuSans.ttf'),('DV-Bold','DejaVuSans-Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
W,H=A4
DEEP=HexColor('#15362d'); FOREST=HexColor('#24543f'); GOLD=HexColor('#c3a166')
INK=HexColor('#20342e'); MUTED=HexColor('#596d62'); LINE=HexColor('#d8dfd8'); PAPER=HexColor('#f4f5f1')
def txt(c,x,y,s,size=9,weight=False,color=INK):
 c.setFillColor(color);c.setFont('DV-Bold' if weight else 'DV',size);c.drawString(x,y,s)
def paragraph(c,x,top,w,text,size=10,leading=15,color=INK,bold=False):
 style=ParagraphStyle('p',fontName='DV-Bold' if bold else 'DV',fontSize=size,leading=leading,textColor=color,alignment=TA_LEFT,spaceAfter=0)
 q=Paragraph(escape(text),style);aw,ah=q.wrap(w,700);q.drawOn(c,x,top-ah);return top-ah
def line(c,x1,y,x2):
 c.setStrokeColor(LINE);c.setLineWidth(.7);c.line(x1,y,x2,y)
TEXT={
'en':{
'profile':'COMPANY PROFILE','title':'Agricultural commodities\nfor international buyers',
'lead':'TK GROUP EXPORT is the export direction of TK GRUPP LLC (ООО «ТК ГРУПП»). We discuss sourcing, product preparation and agreed delivery arrangements for professional buyers.',
'offer':'Portfolio for commercial enquiries','rows':[
('Grains','Wheat grade 3 / 4, feed wheat, barley, maize'),
('Pulses','Chickpeas, peas, red and green lentils'),
('Spices & oilseeds','Whole / split coriander, flaxseed, mustard and other oilseeds on request'),
('Vegetable oils','Refined / unrefined sunflower oil; 5 L packaging enquiries')],
'process':'From enquiry to agreed shipment','steps':[('01','Specify','Commodity, target quality, lot size and destination.'),('02','Confirm','Lot availability, packing, documents and independent testing as required.'),('03','Agree','Feasible road, rail or sea arrangements and named delivery terms.')],
'company':'TK GRUPP LLC (ООО «ТК ГРУПП»)','contact':'Export enquiries',
'notice':'Company overview only; not a commercial offer or evidence of inventory, assets or completed shipments. Quality, availability, origin, documents and delivery terms are confirmed per order.'},
'ru':{
'profile':'КАРТОЧКА КОМПАНИИ','title':'Сельхозпродукция\nдля международных закупщиков',
'lead':'TK GROUP EXPORT — экспортное направление ООО «ТК ГРУПП». Рассматриваем запросы профессиональных закупщиков на подбор продукции, подготовку партии и согласование поставки.',
'offer':'Ассортимент для коммерческих запросов','rows':[
('Зерновые','Пшеница 3 и 4 класса, фуражная пшеница, ячмень, кукуруза'),
('Бобовые','Нут, горох, красная и зелёная чечевица'),
('Специи и масличные','Кориандр цельный и колотый, лён, горчица и другие масличные по запросу'),
('Масла','Подсолнечное рафинированное/нерафинированное, фасовка 5 л по запросу')],
'process':'От запроса до согласованной поставки','steps':[('01','Спецификация','Наименование, требования к качеству, объём и назначение.'),('02','Подтверждение','Наличие партии, фасовка, документы и анализы по требованиям.'),('03','Согласование','Допустимый автомобильный, ж/д или морской маршрут, условия поставки.')],
'company':'ООО «ТК ГРУПП»','contact':'Экспортные запросы',
'notice':'Информация о компании, не коммерческое предложение и не подтверждение наличия товара, собственности или выполненных поставок. Качество, наличие, происхождение, документация и условия доставки согласуются по заказу.'}}
with tempfile.TemporaryDirectory() as td:
 png=Path(td)/'logo.png'
 subprocess.run(['inkscape',str(a.logo.resolve()),'--export-width=604',f'--export-filename={png}'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 for lang in ('en','ru'):
  t=TEXT[lang];d=commercial(lang);out=a.out/f'company-profile-{lang}.pdf'
  c=canvas.Canvas(str(out),pagesize=A4,invariant=1,pageCompression=1)
  c.setTitle('TK GROUP EXPORT — '+t['profile']);c.setAuthor('TK GROUP EXPORT');c.setSubject('Non-binding company overview')
  c.setFillColor(HexColor('#ffffff'));c.rect(0,0,W,H,fill=1,stroke=0)
  c.drawImage(ImageReader(str(png)),38,H-83,width=111,height=57,mask='auto')
  c.setFillColor(GOLD);c.rect(38,H-91,W-76,2,fill=1,stroke=0)
  txt(c,380,H-51,t['profile'],9,True,MUTED)
  c.setFont('DV',9);c.setFillColor(FOREST);c.drawRightString(W-38,H-66,d['company_website_display'])
  c.linkURL(d['company_website_url'],(W-170,H-70,W-38,H-52),relative=0,thickness=0)
  # Main value proposition / distinct introduction.
  c.setFillColor(DEEP);c.roundRect(38,H-251,W-76,151,11,fill=1,stroke=0)
  for i,row in enumerate(t['title'].splitlines()):txt(c,56,H-128-i*27,row,19 if lang=='ru' else 21,True,HexColor('#ffffff'))
  bottom=paragraph(c,56,H-179,W-112,t['lead'],9.4,14,HexColor('#eaf0ea'))
  assert bottom>H-242,(lang,bottom)
  top=H-273;txt(c,38,top,t['offer'],12,True,DEEP);top-=12
  for label,detail in t['rows']:
   txt(c,38,top-13,label,9.2,True)
   btm=paragraph(c,190,top-3,W-228,detail,9,13)
   bottom=min(top-18,btm-6);line(c,38,bottom,W-38);top=bottom-3
  top-=19;txt(c,38,top,t['process'],12,True,DEEP);top-=12
  cardw=(W-76-16)/3
  for i,(num,title,desc) in enumerate(t['steps']):
   x=38+i*(cardw+8)
   c.setFillColor(PAPER);c.roundRect(x,top-66,cardw,66,7,fill=1,stroke=0)
   txt(c,x+9,top-15,num,9,True,FOREST);txt(c,x+27,top-15,title,9.0,True)
   btm=paragraph(c,x+9,top-22,cardw-18,desc,8.2,11)
   assert btm>top-64,(lang,desc,btm,top)
  top-=91
  c.setFillColor(DEEP);c.roundRect(38,top-97,W-76,97,8,fill=1,stroke=0)
  txt(c,51,top-16,t['company'],10,True,HexColor('#ffffff'))
  txt(c,51,top-31,('INN 2352056312   ·   OGRN 1202300008900' if lang=='en' else 'ИНН 2352056312   ·   ОГРН 1202300008900'),9,False,HexColor('#f0e2c5'))
  btm=paragraph(c,51,top-36,W-102,d['company_registered_address_label']+': '+d['company_registered_address'],8,11,HexColor('#eaf0ea'))
  assert btm>top-68
  txt(c,51,top-76,t['contact']+'  ·  +7 921 916 32 23  ·  WhatsApp',9,True,HexColor('#ffffff'))
  txt(c,51,top-89,d['company_website_display']+'   •   '+('Register: egrul.nalog.ru' if lang=='en' else 'ЕГРЮЛ: egrul.nalog.ru'),8,False,HexColor('#eaf0ea'))
  c.linkURL('https://wa.me/79219163223',(51,top-79,W-51,top-63),relative=0,thickness=0)
  c.linkURL(d['company_website_url'],(51,top-92,165,top-80),relative=0,thickness=0)
  c.linkURL(d['company_registry_url'],(168,top-92,W-51,top-80),relative=0,thickness=0)
  top-=113
  title='Explore the catalogue and request a quote' if lang=='en' else 'Каталог продукции и запрос предложения'
  sub='Open the site to share your product, quantity and destination.' if lang=='en' else 'Откройте сайт, чтобы указать товар, объём и пункт назначения.'
  txt(c,38,top-10,title,10.5,True,DEEP)
  paragraph(c,38,top-19,W-162,sub,8.8,13,MUTED)
  txt(c,38,top-48,d['company_website_display'],9.5,True,FOREST)
  c.linkURL(d['company_website_url'],(38,top-52,220,top-39),relative=0,thickness=0)
  widget=QrCodeWidget(d['company_website_url']);x0,y0,x1,y1=widget.getBounds();sz=65
  dr=Drawing(sz,sz,transform=[sz/(x1-x0),0,0,sz/(y1-y0),0,0]);dr.add(widget);renderPDF.draw(dr,c,W-38-sz,top-60)
  top-=72
  btm=paragraph(c,38,top,W-76,t['notice'],7.3,10,MUTED)
  assert btm>25,(lang,btm)
  c.showPage();c.save()
  print(out)
