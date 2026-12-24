from content import *
from rfq import fields,market_aliases
from quality import *
from commercial import commercial
from release import RELEASE
from land import LAND_PATH
from pathlib import Path
from html import escape as E
import json,datetime,urllib.parse as U
ROOT=Path(__file__).resolve().parent.parent/'TK-Group'
BASE='/TK-Group/'
ORIGIN='https://pramio.ru'
PHONE='+7 921 916 32 23';TEL='tel:+79219163223';WA='https://wa.me/79219163223'
SKIP={'en':'Skip to content','ru':'Перейти к содержанию','fa':'رفتن به محتوا','hi':'मुख्य सामग्री पर जाएँ','id':'Lewati ke konten','vi':'Chuyển đến nội dung','ar':'انتقل إلى المحتوى'}
IMAGE_DIMENSIONS=json.loads((ROOT/'assets/img/image-dimensions.json').read_text()) if (ROOT/'assets/img/image-dimensions.json').exists() else {}
CREDITS=json.loads((ROOT/'assets/img/credits.json').read_text())
ALL=['']+[p for p in PAGES if p!='home']+[f'products/{p}' for p in PRODS]+[f'logistics/{m}' for m in METHODS]+[f'markets/{m}' for m in MARKETS]+[f'presence/{m}' for m in REGIONS]
ROUTES=[('mundra', 'sea', [(30.3, 59.9), (69.72, 22.84)]), ('jebel-ali', 'sea', [(37.77, 44.72), (55.06, 25.01)]), ('jakarta', 'sea', [(30.3, 59.9), (106.88, -6.1)]), ('colombo', 'sea', [(37.77, 44.72), (79.85, 6.95)]), ('chattogram', 'sea', [(37.77, 44.72), (91.81, 22.32)]), ('vietnam', 'sea', [(30.3, 59.9), (107.02, 10.52)]), ('astara', 'rail', [(39.7, 47.2), (48.87, 38.44)]), ('saryagash', 'rail', [(39.7, 47.2), (69.16, 41.46)]), ('galaba', 'multi', [(39.7, 47.2), (67.27, 37.25)]), ('samur', 'road', [(39.7, 47.2), (48.48, 41.82)])]
DESTS={
'en':'Mundra|Jebel Ali|Jakarta|Colombo|Chattogram|Vietnamese ports|Astara|Saryagash|Galaba|Samur|Novorossiysk|Azov',
'ru':'Мундра|Джебель-Али|Джакарта|Коломбо|Чаттограм|Порты Вьетнама|Астара|Сарыагаш|Галаба|Самур|Новороссийск|Азов',
'fa':'موندرا|جبل علی|جاکارتا|کلمبو|چاتوگرام|بنادر ویتنام|آستارا|ساری‌آغاش|گالابا|سامور|نووروسیسک|آزوف',
'hi':'मुंद्रा|जेबेल अली|जकार्ता|कोलंबो|चट्टोग्राम|वियतनामी बंदरगाह|अस्तारा|सरियागाश|गालाबा|समूर|नोवोरोस्सिय्स्क|आज़ोव',
'id':'Mundra|Jebel Ali|Jakarta|Kolombo|Chattogram|Pelabuhan Vietnam|Astara|Saryagash|Galaba|Samur|Novorossiysk|Azov',
'vi':'Mundra|Jebel Ali|Jakarta|Colombo|Chattogram|Cảng Việt Nam|Astara|Saryagash|Galaba|Samur|Novorossiysk|Azov',
'ar':'موندرا|جبل علي|جاكرتا|كولومبو|شاتوغرام|موانئ فيتنام|أستارا|سارياغاش|غالابا|سامور|نوفوروسيسك|آزوف'}
DESC={
'en':['Procurement from agricultural producers, lot selection, preparation and packing according to contract.','20DC / 40HC · bagged, FIBC or palletized consignments · transloading, container stuffing, sealing and sea dispatch as agreed.','Bulk grain loading through roof hatches at suitable elevators; wagon groups and cross-border railway transport.','FIBC bags with lifting loops; capacity, liners, palletization and transport method agreed for each consignment.','Woven polypropylene 25 kg and 50 kg bags, labels and pallets to buyer requirements.','Bulk agricultural cargo from elevators by grain truck or rail hopper; sea bulk subject to feasible arrangements.','Bagged products, FIBC, pallets and bottled sunflower oil in suitable covered railway wagons.','Road transport from producers to elevators, warehouses, railway loading points and ports.','Container shipping, ports and multimodal freight, subject to booking and route feasibility.','The required document package depends on the commodity, destination and contract.','Actual lot origin is verified before agreement. Availability from each region is assessed individually.','Cleaning, sorting, handling and packing options are agreed to the buyer’s specification.','Potential target market. Delivery and eligibility depend on the commodity, origin, route and applicable import requirements.','For food or processing use, contract specifications and lab results govern acceptance.'],
'ru':['Закупка у сельхозпроизводителей, подбор партии, подготовка и упаковка согласно договору.','20DC / 40HC · мешки, биг-бэги, палеты · перетарка, загрузка, пломбирование и морская отправка по согласованию.','Навальная погрузка через верхние люки на подходящих элеваторах; группы вагонов и международные железнодорожные перевозки.','МКР с грузовыми петлями: вместимость, вкладыши, палетизация и способ перевозки согласуются для партии.','Полипропиленовые мешки 25 и 50 кг, маркировка и палетизация по требованиям покупателя.','Навальные грузы с элеваторов автомобильными и железнодорожными зерновозами; морская перевозка при подтверждении возможности.','Мешки, МКР, палеты и фасованное масло в подходящих крытых вагонах.','Автомобильная доставка от производителей к элеваторам, складам, ж/д погрузке и портам.','Контейнерные линии, порты и мультимодальные перевозки при подтверждении доступности маршрута.','Комплект документов зависит от товара, страны назначения и договора.','Фактическое происхождение партии проверяется до согласования. Доступность по регионам оценивается индивидуально.','Очистка, сортировка, обработка и фасовка согласуются по спецификации покупателя.','Целевой рынок. Условия поставки и возможность ввоза зависят от товара, происхождения, маршрута и применимых требований.','Для пищевого или перерабатывающего применения — по согласованной спецификации и лабораторным результатам.'],
'fa':['خرید از تولیدکنندگان، انتخاب محموله، آماده‌سازی و بسته‌بندی طبق قرارداد.','کانتینر ۲۰ و ۴۰ فوت، کیسه یا جامبو، بارگیری، پلمب و حمل دریایی طبق توافق.','بارگیری فله در واگن غله‌بر از سیلو و حمل بین‌المللی ریلی.','کیسه‌های جامبو با ظرفیت و شیوه حمل مورد توافق.','کیسه پلی‌پروپیلن ۲۵ و ۵۰ کیلوگرم و پالت طبق نیاز خریدار.','حمل فله جاده‌ای، ریلی و در صورت امکان دریایی.','کیسه، جامبو، پالت و روغن بسته‌بندی در واگن مسقف مناسب.','حمل جاده‌ای از تولیدکننده به سیلو، انبار یا بندر.','خطوط کانتینری، بندر و حمل چندوجهی طبق امکان.','مجموعه اسناد به محصول، مقصد و قرارداد بستگی دارد.','منشأ واقعی هر محموله پیش از قرارداد تأیید می‌شود.','پاک‌سازی، درجه‌بندی و بسته‌بندی طبق مشخصات خریدار.','بازار هدف؛ امکان ورود به مقررات، منشأ و مسیر بستگی دارد.','مشخصات قراردادی و نتیجه آزمایش ملاک پذیرش است.'],
'hi':['कृषि उत्पादकों से खरीद, खेप का चयन, तैयारी और अनुबंध के अनुसार पैकिंग।','20DC / 40HC कंटेनर, बोरे, FIBC या पैलेट, लोडिंग और सीलिंग सहमति के अनुसार।','उपयुक्त एलिवेटर से हॉपर वैगन में थोक लोडिंग व अंतरराष्ट्रीय रेल परिवहन।','बिग बैग की क्षमता और परिवहन प्रत्येक खेप के लिए तय।','25 और 50 किलो पॉलीप्रोपाइलीन बोरे, लेबल और पैलेट।','ट्रक या हॉपर द्वारा थोक अनाज, संभव होने पर समुद्री थोक।','कवर्ड रेल वैगन में बोरे, FIBC, पैलेट और बोतलबंद तेल।','उत्पादक से एलिवेटर, गोदाम, रेल और पोर्ट तक सड़क परिवहन।','कंटेनर जहाज, बंदरगाह तथा मल्टीमॉडल परिवहन उपलब्धता के अनुसार।','दस्तावेज़ उत्पाद, गंतव्य और अनुबंध पर निर्भर।','खेप की वास्तविक उत्पत्ति अनुबंध से पहले जाँची जाती है।','सफाई, छंटाई और पैकिंग खरीदार के विनिर्देश पर।','लक्षित बाजार; आयात की पात्रता वस्तु, उत्पत्ति और नियमों पर निर्भर।','खाद्य या प्रसंस्करण उपयोग के लिए अनुबंध और लैब परिणाम निर्णायक हैं।'],
'id':['Pengadaan dari produsen, pemilihan lot, penyiapan dan kemasan sesuai kontrak.','Kontainer 20DC / 40HC, karung, FIBC atau palet, pengisian dan penyegelan sesuai kesepakatan.','Pemuatan curah melalui palka atas gerbong hopper dan pengiriman kereta lintas batas.','Big bag FIBC; kapasitas, liner dan cara angkut disepakati.','Karung polipropilena 25 kg dan 50 kg, label dan palet sesuai permintaan.','Angkutan curah via truk atau hopper; laut jika memungkinkan.','Karung, FIBC, palet dan minyak kemasan dalam gerbong tertutup.','Angkutan jalan dari produsen ke silo, gudang, kereta dan terminal.','Pelayaran kontainer, pelabuhan dan multimoda sesuai ketersediaan.','Dokumen bergantung pada komoditas, tujuan dan kontrak.','Asal lot aktual diverifikasi sebelum kesepakatan.','Pembersihan, penyortiran, penanganan dan kemasan sesuai spesifikasi.','Pasar target. Kelayakan impor bergantung pada produk, asal, rute dan peraturan.','Spesifikasi kontrak dan analisis laboratorium menjadi dasar penerimaan.'],
'vi':['Thu mua từ nhà sản xuất, lựa chọn lô, chuẩn bị và đóng gói theo hợp đồng.','Container 20DC / 40HC, bao, FIBC hoặc pallet; xếp hàng và niêm phong theo thỏa thuận.','Xếp ngũ cốc rời qua cửa nóc toa phễu tại silo và vận tải đường sắt quốc tế.','Bao jumbo FIBC, dung tích và phương thức vận chuyển được thỏa thuận.','Bao polypropylene 25 kg và 50 kg, nhãn và pallet theo yêu cầu.','Hàng rời bằng xe tải, toa phễu và đường biển nếu khả thi.','Bao, FIBC, pallet và dầu đóng chai trong toa xe có mái phù hợp.','Vận tải đường bộ đến silo, kho, điểm xếp đường sắt và cảng.','Tuyến container, cảng, vận tải đa phương thức theo khả năng.','Bộ chứng từ tùy hàng hóa, điểm đến và hợp đồng.','Xuất xứ thực tế của lô được xác minh trước khi thỏa thuận.','Làm sạch, phân loại và đóng gói theo thông số khách hàng.','Thị trường mục tiêu; khả năng nhập khẩu tùy hàng, xuất xứ và quy định.','Mục đích thực phẩm hoặc chế biến theo thông số hợp đồng và kết quả xét nghiệm.'],
'ar':['الشراء من المنتجين واختيار الدفعة وتجهيزها وتعبئتها حسب العقد.','حاويات 20DC / 40HC وأكياس أو FIBC أو منصات، تحميل وختم وشحن حسب الاتفاق.','تحميل الحبوب السائبة عبر الفتحات العلوية لعربات القادوس ونقلها دولياً بالسكك.','أكياس FIBC؛ السعة والبطانة وطريقة النقل حسب الاتفاق.','أكياس بولي بروبيلين ٢٥ و٥٠ كغ وعلامات ومنصات حسب الطلب.','شحن سائب بالشاحنات أو عربات القادوس وبحراً عند الإمكان.','أكياس وFIBC ومنصات وزيت معبأ في عربات مغطاة مناسبة.','نقل بري من المنتج إلى الصوامع والمخازن ومحطات التحميل والموانئ.','خطوط الحاويات والموانئ والنقل متعدد الوسائط حسب التوافر.','تعتمد الوثائق المطلوبة على السلعة والوجهة والعقد.','يتم التحقق من المنشأ الفعلي لكل دفعة قبل الاتفاق.','التنظيف والفرز والتعبئة وفق مواصفات المشتري.','سوق مستهدف؛ إمكانية الاستيراد حسب السلعة والمنشأ والمسار واللوائح.','قبول الأغذية أو التصنيع وفق مواصفات العقد ونتائج المختبر.']}
def h(x):return E(str(x),quote=True)
def link(l,path=''):return BASE+l+'/'+(path.strip('/')+'/' if path else '')
def img(key,alt,cls='',lazy=True):
 path=ROOT/'assets/img'/f'{key}.webp'
 if not key or not path.exists():return ''
 dimensions=IMAGE_DIMENSIONS.get(key,{})
 variants=dimensions.get('variants',{})
 intrinsic=f' width="{dimensions["width"]}" height="{dimensions["height"]}"' if dimensions else ''
 items=[f'{BASE}assets/img/{filename} {width}w' for width,filename in variants.items()]
 if items:items.append(f'{BASE}assets/img/{key}.webp {dimensions["width"]}w')
 sizes='(max-width: 575px) 100vw, (max-width: 1060px) 55vw, 45vw'
 if cls=='productimage':sizes='(max-width: 760px) 100vw, 50vw'
 srcset=' srcset="'+', '.join(items)+'" sizes="'+sizes+'"' if items else ''
 cms=' data-cms-field="photo"' if cls=='productimage' else ''
 return f'<img src="{BASE}assets/img/{key}.webp"{intrinsic}{srcset} alt="{h(alt)}" class="{cls}"{cms} {"loading=lazy" if lazy else "fetchpriority=high"} decoding="async">'

def button(l,path,txt,extra='',kind=''):
 return f'<a class="button {kind}" href="{h(link(l,path)+extra)}">{h(txt)}</a>'
def wa(t,cls='button wa'):return f'<a class="{cls}" href="{WA}" target="_blank" rel="noopener noreferrer">{h(t["whatsapp"])}</a>'
def brand(l,dark=False):
 variant='dark' if dark else 'light'
 return f'<a class="brand" href="{link(l)}"><img src="{BASE}assets/brand-{variant}.svg" width="151" height="78" alt="TK GROUP EXPORT"></a>'
def sec(t,inner,cls='',title=None,lead=None):return f'<section class="section {cls}"><div class="wrap">'+(f'<div class="section-head"><div><h2>{h(title)}</h2></div>'+(f'<p class="muted">{h(lead)}</p>' if lead else '')+'</div>' if title else '')+inner+'</div></section>'
def card(l,title,path,photo='',description='',tag='',product=False,extra=''):
 media=img(photo,title+' — '+description if product and description else title)
 return f'<a class="card" href="{h(link(l,path)+extra)}"'+(' data-product-card' if product else '')+'>'+(f'<div class="media">{media}</div>' if media else '')+f'<div class="body">{f"<span class=card-index>{h(tag)}</span>" if tag else ""}<h3>{h(title)}</h3>{f"<p>{h(description)}</p>" if description else ""}<span class="cardlink">{h(locale(l)["learn"])}</span></div></a>'
def cards(c,cls=''):return '<div class="grid '+cls+'">'+''.join(c)+'</div>'
def pills(x):return '<div class="pills">'+''.join(f'<span class="pill">{h(i)}</span>' for i in x)+'</div>'
def listitems(x):return '<ul class="plainlist">'+''.join(f'<li>{h(i)}</li>' for i in x)+'</ul>'
def quote_context(l,t,path=''):
 if path.startswith('products/') and path.split('/')[1] in PRODS:
  return '?'+U.urlencode({'product':path.split('/')[1],'source':path})
 if path.startswith('markets/') and path.split('/')[1] in MARKETS:
  return '?'+U.urlencode({'market':path.split('/')[1],'source':path})
 return ''
def cta(l,t,path=''):return '<div class="cta"><div><h2>'+h(t['quote'])+'</h2><p>'+h(t['buyer_intro'])+'</p></div><div class="hero-btns">'+button(l,'rfq',t['quote'],quote_context(l,t,path),kind='gold')+wa(t)+'</div></div>'
def head(l,t,title,desc='',parent='',variant='compact',action=''):
 crumbs=f'<a href="{link(l)}">{h(t["pages"]["home"])}</a><span aria-hidden="true" class="crumb-separator">/</span>'
 if parent:crumbs+=f'<a href="{link(l,parent)}">{h(t["pages"][parent])}</a><span aria-hidden="true" class="crumb-separator">/</span>'
 return f'<section class="pagehead {variant}"><div class="wrap"><div class="breadcrumbs">{crumbs}<span>{h(title)}</span></div><h1 data-cms-field="title">{h(title)}</h1><p data-cms-field="description">{h(desc or t["note"])}</p>{action}</div></section>'
def language_switcher(l,t,path):
 label=t['language']
 name=LANGS[l]
 # The narrow variant keeps the native name legible without stealing the logo/menu area.
 short={'id':'Indonesia'}.get(l,name)
 globe='<svg class="language-globe" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg>'
 links=''.join(f'<a href="{link(a,path)}" data-lang="{a}" lang="{a}" dir="auto"'+(' aria-current="page"' if a==l else '')+f'><bdi>{h(n)}</bdi></a>' for a,n in LANGS.items())
 return f'<details class="lang"><summary>{globe}<span class="language-copy"><span class="language-label">{h(label)}</span><bdi class="language-name" lang="{l}">{h(name)}</bdi><bdi class="language-short" lang="{l}">{h(short)}</bdi></span><span aria-hidden="true" class="chevron"></span></summary><div class="lang-list"><div class="language-list-heading"><span>{h(label)}</span><span class="language-count">{len(LANGS)}</span></div>{links}</div></details>'
def nav(l,t,path):
 p=t['pages'];navkeys=['products','logistics','markets','quality','suppliers','contacts']
 return f'<div class="topbar"><div class="wrap"><span class="tag">{h(t["tagline"])}</span><div class="contactline"><a dir="ltr" href="{TEL}">{PHONE}</a><a href="{WA}" target="_blank" rel="noopener noreferrer">{h(t["whatsapp"])}</a></div></div></div><header class="header"><div class="wrap">{brand(l)}<nav class="nav" id="main-nav" aria-label="{h(t["menu"])}">'+''.join(f'<a href="{link(l,k)}"'+(' aria-current="page"' if path==k else '')+f'>{h(p[k])}</a>' for k in navkeys)+f'<a class="nav-quote" href="{h(link(l,"rfq")+quote_context(l,t,path))}">{h(t["quote"])}</a></nav><div class="actions">{language_switcher(l,t,path)}{button(l,"rfq",t["quote"],quote_context(l,t,path))}<button class="mobile-toggle" type="button" aria-expanded="false" aria-controls="main-nav" aria-label="{h(t["menu"])}"><svg class="menu-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button></div></div></header>'
def footer(l,t,path=""):
 p=t['pages']; groups=[['about','presence','markets','quality'],list(CATS),['logistics','packaging','buyers','suppliers','rfq','contacts']]
 x=f'<footer class="footer"><div class="wrap"><div class="footgrid"><div>{brand(l,True)}<p class="muted">{h(t["tagline"])}</p><div class="footcontact"><a href="{TEL}" dir="ltr">{PHONE}</a><a href="{WA}" target="_blank" rel="noopener noreferrer">{h(t["whatsapp"])}</a></div></div>'
 for title,g in zip([p['about'],p['products'],p['logistics']],groups):x+=f'<div><h2 class="footer-heading">{h(title)}</h2><ul>'+''.join(f'<li><a href="{h(link(l,k)+(quote_context(l,t,path) if k=="rfq" else ""))}">{h(p[k])}</a></li>' for k in g)+'</ul></div>'
 return x+f'</div><div class="footbottom"><span>© 2026 {h(t.get("commercial_brand","TK GROUP"))}</span><a href="{link(l,"privacy")}">{h(p["privacy"])}</a><a href="{link(l,"credits")}">{h(p["credits"])}</a><a lang="en" dir="ltr" href="https://db-ip.com/">IP Geolocation by DB-IP.com</a></div></div></footer><a class="floatwa" href="{WA}" target="_blank" rel="noopener noreferrer" aria-label="{h(t["whatsapp"])}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20 11.5a8 8 0 0 1-12 7l-5 1 1.5-5a8 8 0 1 1 15.5-3z"/><path d="M8 8c-1 3 3 7 6 7l2-1"/></svg><span>{h(t["whatsapp"])}</span></a>'
def gridcat(l,t):return cards([card(l,t['pages'][k],k,['wheat-kernel','chickpeas','coriander','flax','sunflower-oil-type'][i]) for i,k in enumerate(CATS)],'five')
def gridprod(l,t,prods,cls='',extra=''):return cards([card(l,t['products'][k],'products/'+k,PRODUCT_PHOTOS.get(k,''),description=product_photo_note(l,k) if k in GENERIC_PHOTOS else '',tag=t['pages'][next(c for c,ks in CATS.items() if k in ks)],product=True,extra=extra) for k in prods],cls)
def gridmethods(l,t):return cards([card(l,t['methods'][k],'logistics/'+k,M_PHOTOS[i] if k!='ship' else 'ship',DESC[l][i+1]) for i,k in enumerate(METHODS)],'methods four')
def marketcards(l,t):return cards([card(l,t['markets_list'][m],'markets/'+m,description=MARKET_CHECKS[l][MARKETS.index(m)]) for m in MARKETS],'four')
def regioncards(l,t):return cards([card(l,t['regions'][r],'presence/'+r, '',t['potential']) for i,r in enumerate(REGIONS)],'four')
def mapview(l,t):
 labels=DESTS[l].split('|'); color={'sea':'#73b7d8','rail':'#d9ac69','road':'#b1dbab','multi':'#eee4cd'}
 def xy(lon,lat):return ((lon-15)*6.0+15,(64-lat)*4.2+15)
 # Natural Earth public-domain land geometry, with longitude/latitude grid. No political boundaries or itinerary claims.
 svg='<svg viewBox="0 0 650 340" role="group" aria-label="'+h(t['potential'])+'"><rect width="650" height="340" rx="10" fill="#10352b"/><path class="land" fill="#35624d" fill-rule="evenodd" d="'+LAND_PATH+'"/>'
 for lon in range(20,121,20):
  x,_=xy(lon,0);svg+=f'<line x1="{x}" x2="{x}" y1="10" y2="330" stroke="#527467" stroke-dasharray="2 6"/><text x="{x}" y="14" fill="#c4d3ca" font-size="10" text-anchor="{"end" if lon==120 else "start"}">{lon}°E</text>'
 for lat in range(0,61,20):
  _,y=xy(20,lat);svg+=f'<line x1="10" x2="640" y1="{y}" y2="{y}" stroke="#527467" stroke-dasharray="2 6"/><text x="12" y="{y-3}" fill="#c4d3ca" font-size="10">{lat}°N</text>'
 for i,(rid,mode,coords) in enumerate(ROUTES):
  x,y=xy(*coords[-1]);svg+=f'<circle class="mapdot route {mode}" tabindex="0" role="button" aria-pressed="false" aria-label="{h(labels[i])}" data-target="{rid}" data-map-route="{rid}" cx="{x:.1f}" cy="{y:.1f}" r="6"/>'
 for lon,lat,key in [(34.1,44.95,'simferopol'),(39,45,'krasnodar'),(39.7,47.2,'rostov'),(30.3,59.9,'saint-petersburg')]:
  x,y=xy(lon,lat);svg+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#fff" stroke="#173e32" stroke-width="2"><title>{h(t['regions'][key])}</title></circle>'
 svg+='</svg>'
 legend='<div class="maplegend">'+''.join(f'<span class="legend"><i class="line" style="--c:{color[m]}"></i>{h(t["methods"][{"sea":"ship","rail":"hopper","road":"truck","multi":"container"}[m]])}</span>' for m in color)+'</div>'
 buttons='<div class="maplinks">'+''.join(f'<button type="button" data-route="{rid}" aria-pressed="false" data-detail="{h(labels[i]+" · "+t["methods"][{"sea":"ship","rail":"hopper","road":"truck","multi":"container"}[mode]]+" · "+t["routing"])}">{h(labels[i])}</button>' for i,(rid,mode,coords) in enumerate(ROUTES))+'</div>'
 return '<div class="mapbox"><p class="map-note">'+h(MAP_NOTE[l])+'</p>'+legend+svg+'<p class="map-credit">Natural Earth · 1:110m</p>'+buttons+'<div class="mapdetail" aria-live="polite">'+h(MAP_NOTE[l])+' '+h(t['routing'])+'</div></div>'
def steps(l,t):
 photos=['hero','lab','cleaning','preparation','fibc','container','', 'ship','']
 return '<div class="processgrid">'+''.join(f'<details class="step">{img(photos[i],n) if photos[i] else ""}<summary><span class="num">{i+1}</span>{h(n)}</summary><p>{h((DESC[l][0],t["spec"],DESC[l][11],DESC[l][11],t["pack"],t["transport"],DESC[l][9],t["routing"],t["buyer_intro"])[i])}</p></details>' for i,n in enumerate(t['process_list']))+'</div>'
def formsec(l,t,supplier=False,standalone=False,market=''):
 return sec(t,'<div class="box formbox">'+fields(l,t,supplier,market)+'</div>',title=None if standalone else t['suppliers'] if supplier else t['request'],lead=None if standalone else t['supplier_intro'] if supplier else t['buyer_intro'])
def product_methods(k):
 if k=='bottled-sunflower-oil':return ['container','wagon','truck']
 if 'sunflower-oil' in k:return ['container','wagon','truck','ship']
 if k in CATS['grains']:return ['hopper','bulk','container','fibc','bag','wagon','truck','ship']
 return ['container','fibc','bag','wagon','truck','ship']
def product_packs(t,k):
 if k=='bottled-sunflower-oil':return [t['packs'][5],t['packs'][3]]
 if 'sunflower-oil' in k:return [t['packs'][6]]
 if k in CATS['grains']:return t['packs'][:5]
 return t['packs'][:4]
def terms_view(l):
 a,b=MODES[l].split('|')
 return (f'<p class="muted">{h(locale(l).get("terms_scope",""))}</p>' if locale(l).get('terms_scope') else '')+'<div class="terms-grid"><div><h3>'+h(a)+'</h3>'+pills(['EXW','FCA','CPT','CIP','DAP'])+'</div><div><h3>'+h(b)+'</h3>'+pills(['FOB','CFR','CIF'])+'</div></div>'
def product_desc(l,t,k):
 return t['products'][k]+' · '+', '.join(t['specs'][i] for i in SPEC_INDEX[k][:4])+'. '+t['confirm']+'.'
def market_desc(l,t,k):
 return t['markets_list'][k]+' · '+MARKET_CHECKS[l][MARKETS.index(k)]
def seo_desc(l,t,path,title):
 d=DESC[l]
 if not path:return t['intro']
 if path.startswith('products/'):return product_desc(l,t,path.split('/')[1])
 if path.startswith('markets/'):return market_desc(l,t,path.split('/')[1])
 if path.startswith('logistics/'):return title+' · '+d[METHODS.index(path.split('/')[1])+1]
 if path.startswith('presence/'):return title+' · '+d[10]
 if path in CATS:return title+' · '+', '.join(t['products'][k] for k in CATS[path])+'. '+t['confirm']
 specific={'about':d[0],'products':t['catalog']+' · '+', '.join(t['pages'][k] for k in CATS),'logistics':d[8],'packaging':d[3]+' '+d[4],'presence':d[10],'markets':d[12],'quality':d[9],'buyers':t['buyer_intro'],'suppliers':t['supplier_intro'],'rfq':t['request']+' · '+t['volume']+' · '+t['port'],'contacts':t['contact']+' · '+PHONE,'privacy':t['privacy_text'],'credits':t['illustrative']}
 return title+' · '+specific[path]
def spec_value(l,t,k,i):
 return TARGETS[k][i] if i in TARGETS.get(k,{}) else t['confirm']
def specs(l,t,k,c):
 rows=c.get('product_specs',{}).get(k,[])
 if not rows:
  rows=[{'label':t['specs'][i],'unit':'','target':TARGETS.get(k,{}).get(i,'')} for i in SPEC_INDEX[k]]
 out=[]
 for index,item in enumerate(rows):
  unit=f'<small class="spec-unit">{h(item["unit"])}</small>' if item.get('unit') else ''
  target=item.get('target') or c.get('spec_pending',t['confirm'])
  out.append(f'<div class="specrow" data-spec-id="{h(item.get('id',''))}"><span>{h(item["label"])}{unit}</span><span data-cms-field="spec_{index}">{h(target)}</span></div>')
 return '<div class="specs">'+''.join(out)+'</div>'
def brief_cards(c,facts=False):
 entries=c.get('brief_facts',c['offer_steps']) if facts else c['offer_steps']
 return '<div class="brief-grid">'+''.join(f'<article class="brief-card"><h3>{h(title)}</h3><p>{h(description)}</p></article>' for title,description in entries)+'</div>'
def profile_button(l,c):
 lang='ru' if l=='ru' else 'en'
 return f'<a class="button outline" href="{BASE}assets/docs/company-profile-{lang}.pdf">{h(c.get("company_pdf_cta",c["company_profile_cta"]).removesuffix(" (PDF)"))} (PDF, {h(LANGS[lang])})</a>'
def company_identity(l,c):
 address_lang=c['company_registered_address_lang']
 address_dir='rtl' if address_lang in ('ar','fa') else 'ltr'
 website=c.get('company_website_url',ORIGIN+'/tk-group/')
 website_display=c.get('company_website_display',website.removeprefix('https://').rstrip('/'))
 return f'<div class="company-identity"><h2>{h(c["company_legal_title"])}</h2><dl><div><dt>{h(c.get("company_name_label",c["company_legal_title"]))}</dt><dd><bdi lang="ru" dir="ltr">{h(c.get("company_legal_name","ООО «ТК ГРУПП»"))}</bdi></dd></div><div><dt>{h(c["company_tax_id_label"])}</dt><dd><bdi dir="ltr">{h(c["company_tax_id"])}</bdi></dd></div><div><dt>{h(c["company_registration_id_label"])}</dt><dd><bdi dir="ltr">{h(c["company_registration_id"])}</bdi></dd></div><div class="registered-address"><dt>{h(c["company_registered_address_label"])}</dt><dd lang="{h(address_lang)}" dir="{address_dir}">{h(c["company_registered_address"])}</dd></div><div class="registered-address"><dt>{h(c.get("company_website_label",locale(l)["source"]))}</dt><dd><a href="{h(website)}" dir="ltr">{h(website_display)}</a></dd></div></dl><a class="registry-link" href="{h(c["company_registry_url"])}">{h(c["company_registry_link"])}</a></div>'
def company_brief(l,t,c):
 return f'<div class="company-brief"><div><bdi lang="ru" dir="ltr">{h(c.get("company_legal_name","ООО «ТК ГРУПП»"))}</bdi><span>{h(c["company_tax_id_label"])} <bdi dir="ltr">{h(c["company_tax_id"])}</bdi></span><span>{h(c["company_registration_id_label"])} <bdi dir="ltr">{h(c["company_registration_id"])}</bdi></span></div><a href="{link(l,"contacts")}">{h(c["company_legal_title"])}</a></div>'
def quality_brief(l,t,c,profile=False):
 return '<div class="split trust-split"><div class="image">'+img('lab',t['quality'])+'</div><div><h2>'+h(c['trust_title'])+'</h2><p>'+h(c['trust_text'])+'</p>'+listitems(t['checks'][:4])+'<div class="hero-btns">'+button(l,'quality',t['pages']['quality'])+(profile_button(l,c) if profile else button(l,'about',t['pages']['about'],kind='outline'))+'</div></div></div>'
def market_products(l,t,path,k,c):
 selected=c['markets'][k]['products']
 return gridprod(l,t,selected,'market-products','?'+U.urlencode({'market':k,'source':path}))
def cms_slots(t,route=False):
 return ('<p data-cms-route-note data-cms-field="route_note" hidden></p>' if route else '')+f'<p data-cms-document data-cms-field="document" hidden><a class="button" href="#main">{h(t["docs"])} (PDF)</a></p>'
def page(l,t,path):
 p=t['pages'];d=DESC[l];title=p.get(path);c=commercial(l)
 if not path:
  hero=f'<section class="hero commercial-hero"><div class="wrap hero-layout"><div class="hero-copy"><h1 data-cms-field="title">{h(c["hero_title"])}</h1><p data-cms-field="description">{h(c["hero_lead"])}</p><div class="hero-btns">{button(l,"rfq",t["quote"],kind="gold")}{button(l,"products",t["explore"],kind="light")}</div></div><figure class="hero-media">{img("hero",t["illustrative"],lazy=False)}<figcaption>{h(c["hero_caption"])}</figcaption></figure></div></section><div class="hero-categories"><div class="wrap hero-foot">'+''.join(f'<a href="{link(l,k)}">{h(p[k])}</a>' for k in CATS)+'</div></div>'
  features=gridprod(l,t,['wheat-3','chickpeas','whole-coriander','bottled-sunflower-oil'],'featured-products')
  logistics=cards([card(l,t['methods'][k],'logistics/'+k,M_PHOTOS[METHODS.index(k)],DESC[l][METHODS.index(k)+1]) for k in ('container','hopper','truck')],'logistics-pathways')
  return t['tagline'],hero+sec(t,brief_cards(c,True)+company_brief(l,t,c),'brief-section',t['offer'])+sec(t,features+f'<div class="section-action">{button(l,"products",t["all_products"],kind="outline")}</div>','white',t['catalog'])+sec(t,quality_brief(l,t,c,True),'trust-section')+sec(t,logistics+f'<div class="section-action">{button(l,"logistics",p["logistics"],kind="outline")}</div>','white',p['logistics'])+sec(t,mapview(l,t)+f'<div class="section-action">{button(l,"markets",p["markets"],kind="light")}</div>','dark commercial-map',t['potential'],c['market_note'])+sec(t,cta(l,t),'closing-section')
 if path=='products':
  search='<div class="searchbar"><label for="product-search" class="small">'+h(t['search'])+'</label><input id="product-search" type="search" placeholder="'+h(t['search'])+'"></div>'
  categories='<div class="catalog-categories">'+''.join(button(l,k,p[k],kind='outline') for k in CATS)+'</div>'
  listing=gridprod(l,t,PRODS)+f'<div id="no-results" hidden>{h(t["no_results"])}</div>'
  return p[path],head(l,t,p[path],t['intro'])+sec(t,search+categories+listing,'catalog-section white',t['all_products'])
 if path in CATS:return p[path],head(l,t,p[path],d[13],'products')+sec(t,gridprod(l,t,CATS[path]),title=t['all_products'])+sec(t,cta(l,t))
 if path.startswith('products/'):
  k=path.split('/')[1];title=t['products'][k];photo=img(PRODUCT_PHOTOS.get(k,''),title+' — '+product_photo_note(l,k) if k in GENERIC_PHOTOS else title,'productimage',False)
  product=c['products'][k];packs=product_packs(t,k)
  context=quote_context(l,t,path)
  primary='<div class="hero-btns page-actions">'+button(l,'rfq',t['quote'],context,kind='gold')+wa(t,'button light')+'</div>'
  note=f'<p class="muted small spec-note">{h(c["spec_note"])}</p>'
  content=f'<div><h2>{h(c["product_specs_title"])}</h2>{note}'+specs(l,t,k,c)+cms_slots(t)+'</div>'
  presentation=('<div class="split product-presentation"><div>'+photo+f'<p class="photo-note">{h(product_photo_note(l,k))}</p></div>'+content+'</div>') if photo else '<div class="spec-focused">'+content+'</div>'
  details='<div class="grid two"><div class="box"><h3>'+h(t['origin'])+'</h3><p>'+h(d[10])+'</p>'+pills(t['regions'].values())+'</div><div class="box"><h3>'+h(t['quality'])+'</h3><p>'+h(product['quality'])+'</p>'+button(l,'quality',p['quality'],kind='outline')+'</div><div class="box"><h3>'+h(t['pack'])+'</h3><p>'+h(product['packing'])+'</p>'+pills(packs)+button(l,'packaging',p['packaging'],kind='outline')+'</div><div class="box"><h3>'+h(t['transport'])+'</h3>'+pills((t['methods'][m] for m in product_methods(k)))+button(l,'logistics',p['logistics'],kind='outline')+'</div></div>'
  return title,head(l,t,title,product['description'],'products',action=primary)+sec(t,presentation,'product-section')+sec(t,details,cls='white',title=t['details'])+sec(t,terms_view(l)+f'<p>{h(c["terms_note"])}</p>',title=t['delivery'])+sec(t,cta(l,t,path),'closing-section')
 if path=='logistics':return p[path],head(l,t,p[path],t['routing'])+sec(t,gridmethods(l,t),title=t['offer'])+sec(t,mapview(l,t),cls='dark',title=t['potential'])+sec(t,steps(l,t),title=t['process'])+sec(t,cta(l,t))
 if path.startswith('logistics/'):
  k=path.split('/')[1];i=METHODS.index(k);title=t['methods'][k]; photo=img(M_PHOTOS[i] if k!='ship' else 'ship',title)
  terms=['EXW','FCA','CPT','CIP','DAP']+(['FOB','CFR','CIF'] if k=='ship' else [])
  return title,head(l,t,title,t.get('transport_container',d[i+1]) if k=='container' else t.get('transport_multimodal',d[i+1]) if k=='ship' else d[i+1],'logistics')+sec(t,f'<div class="split"><div class="image">{photo}</div><div><h2>{h(t["details"])}</h2><p>{h(d[i+1])}</p><p>{h(t["note"])}</p>'+(f'<p>{h(t.get("gondola_note",""))}</p>'+img('gondola',t.get('gondola_note',t['illustrative']),'gondola-image') if k in ('fibc','wagon') and t.get('gondola_note') else '')+pills(terms)+cms_slots(t,True)+button(l,'rfq',t['quote'],'?source='+U.quote(path))+'</div></div>')+sec(t,gridmethods(l,t),cls='white',title=t['offer'])
 if path=='packaging':
  return p[path],head(l,t,p[path],d[11])+sec(t,cards([card(l,t['packs'][i], 'logistics/'+k, photo,PACKAGING_5L_NOTE[l] if i==5 else d[4] if k=='bag' else d[3] if k=='fibc' else d[11]) for i,k,photo in [(0,'bag','bag'),(1,'bag','bag'),(2,'fibc','fibc'),(3,'wagon','fibc'),(4,'bulk','elevator'),(5,'wagon','oil-5l-schematic')]]),title=t['pack'])+sec(t,cta(l,t))
 if path=='presence':return p[path],head(l,t,p[path],t.get("commercial_origin_note",d[10]))+sec(t,regioncards(l,t),title=t['presence'])+sec(t,mapview(l,t),cls='dark',title=t['potential'])+sec(t,cta(l,t))
 if path.startswith('presence/'):
  k=path.split('/')[1];title=t['regions'][k]
  return title,head(l,t,title,d[10],'presence')+sec(t,'<div class="split"><div class="image">'+img('hero',t['illustrative'])+'</div><div><h2>'+h(t['presence'])+'</h2><p>'+h(d[10])+'</p><p>'+h(t['no_claims'])+'</p><p>'+h(t.get('commercial_origin_note',''))+'</p>'+button(l,'contacts',t['contact'])+'</div></div>')+sec(t,gridcat(l,t),title=t['catalog'])
 if path=='markets':return p[path],head(l,t,p[path],t.get("market_other_note",d[12]))+sec(t,marketcards(l,t),title=t['potential'])+sec(t,mapview(l,t),cls='dark',title=t['potential'])+sec(t,cta(l,t))
 if path.startswith('markets/'):
  k=path.split('/')[1];title=t['markets_list'][k];route=MARKET_ENDPOINT.get(k);route_name=DESTS[l].split('|')[route[1]] if route else '';route_name += (' / '+DESTS[l].split('|')[8]) if k=='uzbekistan' else ''
  market=c['markets'][k]
  primary='<div class="hero-btns page-actions">'+button(l,'rfq',t['quote'],quote_context(l,t,path),kind='gold')+'</div>'
  freight='<div class="split"><div class="image">'+img('hopper' if k in ['iran','uzbekistan','kazakhstan'] else 'ship',t['methods']['hopper' if k in ['iran','uzbekistan','kazakhstan'] else 'ship'])+'</div><div><h2>'+h(c['buyer_checklist_title'])+'</h2>'+listitems(market['considerations'])+f'<p class="muted">{h(route_name or t["port"])}. {h(c["market_note"])}</p>'+cms_slots(t,True)+'</div></div>'
  return title,head(l,t,title,market['intro'],'markets',action=primary)+sec(t,market_products(l,t,path,k,c),'white',c['market_products_title'])+sec(t,freight)+sec(t,cta(l,t,path),'closing-section')
 if path=='quality':return p[path],head(l,t,p[path],d[13])+sec(t,'<div class="split"><div class="image">'+img('lab',t['quality'])+'</div><div>'+listitems(t['checks'])+'</div></div>')+sec(t,listitems(t['documents'])+f'<p>{h(d[9])}</p>',cls='white',title=t['docs'])+sec(t,terms_view(l)+f'<p>{h(t["routing"])}</p>',title=t['incoterms'])+sec(t,cta(l,t))
 if path=='buyers':return p[path],head(l,t,p[path],t['buyer_intro'])+sec(t,gridcat(l,t),title=t['catalog'])+formsec(l,t)+sec(t,cta(l,t))
 if path=='suppliers':return p[path],head(l,t,p[path],t['supplier_intro'],variant='utility')+formsec(l,t,True,True)
 if path=='rfq':return p[path],head(l,t,p[path],t['buyer_intro'],variant='utility')+formsec(l,t,standalone=True)
 if path=='contacts':
  panel='<div class="contact-panel">'+company_identity(l,c)+'<div class="contact-actions"><h3>'+h(t['request'])+'</h3><a class="button" dir="ltr" href="'+TEL+'">'+PHONE+'</a>'+wa(t)+button(l,'rfq',t['quote'],kind='gold')+profile_button(l,c)+'</div></div>'
  return p[path],head(l,t,p[path],t['buyer_intro'],variant='utility')+sec(t,panel,'contact-section')
 if path=='privacy':return p[path],head(l,t,p[path],t['privacy'])+sec(t,'<div class="box"><p>'+h(t['privacy_text'])+'</p><p>'+h(LOCALE_PRIVACY_NOTE[l])+'</p><p><a href="'+TEL+'" dir="ltr">'+PHONE+'</a></p></div>')
 if path=='credits':
  lst='<ul class="credits">'+''.join(f'<li>{h(k)} — {h(v.get("author",""))} · {h(v.get("license",""))} '+(f'<a href="{h(v["source"])}" target="_blank" rel="noopener noreferrer">{h(t["source"])}</a>' if v.get('source','').startswith('https://') else h(v.get('source','')))+ (f' · <a href="{h(v["license_url"])}">{h(v["license"])}</a>' if v.get('license_url') else '')+(f' · {h(v["modified"])}' if v.get('modified') else '')+'</li>' for k,v in CREDITS.items())+'</ul>'
  return p[path],head(l,t,p[path],t['illustrative'])+sec(t,lst)
 return p['about'],head(l,t,p['about'],t['commercial_brand'])+sec(t,quality_brief(l,t,c,True),'trust-section')+sec(t,company_identity(l,c),'identity-section white')+sec(t,brief_cards(c),'white',t['offer'])+sec(t,regioncards(l,t),title=t['presence'])+sec(t,steps(l,t),'white',t['process'])+sec(t,cta(l,t),'closing-section')

def render(l,path):
 t=locale(l);title,body=page(l,t,path);canonical=ORIGIN+link(l,path); desc=seo_desc(l,t,path,title)
 if 'data-cms-document' not in body:body+='<div class="wrap cms-doc-slot">'+cms_slots(t)+'</div>'
 og=ORIGIN+BASE+'assets/img/hero.webp'
 if path.startswith('products/') and path.split('/')[1] in PRODUCT_PHOTOS:og=ORIGIN+BASE+'assets/img/'+PRODUCT_PHOTOS[path.split('/')[1]]+'.webp'
 alternates=''.join(f'<link rel="alternate" hreflang="{x}" href="{ORIGIN+link(x,path)}">' for x in LANGS)+f'<link rel="alternate" hreflang="x-default" href="{ORIGIN+link("en",path)}">'
 schema={'@context':'https://schema.org','@type':'Organization','name':'TK GROUP','url':ORIGIN+BASE,'telephone':'+79219163223'}
 robots='<meta name="robots" content="noindex,follow">' if path in LOW_VALUE else ''
 # schema JSON is data not executable; all input authored
 return f'<!doctype html><html lang="{l}" dir="{"rtl" if l in ("fa","ar") else "ltr"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)} | TK GROUP</title>{robots}<meta name="description" content="{h(desc)}"><link rel="canonical" href="{canonical}">{alternates}<meta property="og:title" content="{h(title)} | TK GROUP"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:type" content="website"><meta property="og:image" content="{og}"><meta name="theme-color" content="#0c3028"><link rel="icon" href="{BASE}assets/favicon.svg?v={RELEASE}"><link rel="stylesheet" href="{BASE}assets/style.css?v={RELEASE}"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace("<","\\u003c")}</script><script src="{BASE}assets/app.js?v={RELEASE}" defer></script></head><body data-rfq-market-aliases="{h(json.dumps(market_aliases(),ensure_ascii=False))}" data-rfq-markets="{h(json.dumps(t["markets_list"],ensure_ascii=False))}"><a class="skip" href="#main">{h(SKIP[l])}</a>{nav(l,t,path)}<main id="main">{body}</main>{footer(l,t,path)}</body></html>'
def build():
 urls=[]
 for l in LANGS:
  for p in ALL:
   file=ROOT/l/p/'index.html';file.parent.mkdir(parents=True,exist_ok=True);file.write_text(render(l,p),encoding='utf-8')
   if p not in LOW_VALUE:urls.append(ORIGIN+link(l,p))
 # Root static and language preference; canonical EN
 (ROOT/'index.html').write_text(render('en','').replace(f'href="{ORIGIN+link("en")}"',f'href="{ORIGIN+link("en")}"',1),encoding='utf-8')
 (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+h(x)+'</loc></url>' for x in urls)+'</urlset>')
 (ROOT/'robots.txt').write_text('# This subdirectory file is NOT the domain robots.txt. See ops/README.md.\n# Sitemap: '+ORIGIN+BASE+'sitemap.xml\n')
 (ROOT/'assets/catalog.json').write_text(json.dumps({'products':PRODS,'methods':METHODS,'languages':list(LANGS),'pages':ALL},ensure_ascii=False))
 print('Built',len(ALL)*len(LANGS),'routes;',len(urls),'in sitemap')
if __name__=='__main__':build()
