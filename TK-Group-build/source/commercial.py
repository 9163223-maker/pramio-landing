"""R007 canonical public commercial enquiry data.

All statements concern potential enquiries and verification, not offers, stock,
certifications, owned infrastructure or completed shipments. Units describe
the requested measurement, not a universal commodity limit. Use plain text
escaped by renderer; keep Latin industry acronyms and reference IDs intact.
"""
from content import locale, PRODS, MARKETS, LANGS
from quality import SPEC_INDEX, TARGETS

# Stable identifiers; localized labels from content.py remain canonical.
SPEC_IDS = ('protein','gluten','moisture','test_weight','falling_number',
            'foreign_matter','purity','essential_oil','split_share','size',
            'uniformity','damaged','acid_value','peroxide_value')
# Essential oil measurement and size criteria are explicitly method-dependent.
# Do not silently map v/w to w/w, wet gluten to dry, or moisture to purity.
EXTRA_SPECS = {
    'wheat-3': ['crop_year'], 'wheat-4': ['crop_year'], 'feed-wheat': ['crop_year'],
    'barley': ['crop_year'], 'corn': ['crop_year'],
    'chickpeas': ['crop_year'], 'peas': ['crop_year'],
    'red-lentils': ['crop_year'], 'green-lentils': ['crop_year'],
    'whole-coriander': ['crop_year','test_method'],
    'split-coriander': ['crop_year','test_method'],
    'oil-coriander': ['crop_year','test_method'],
    'flax': ['crop_year','oil_content'], 'other-oilseeds': ['crop_year','crop_type'],
    'refined-sunflower-oil': ['pack_format','shelf_life'],
    'unrefined-sunflower-oil': ['pack_format','shelf_life'],
    'bottled-sunflower-oil': ['pack_format','shelf_life','case_format'],
}
# RFQ priorities, not evidence of demand, customer or eligible imports.
MARKET_PRODUCTS = {
    'india': ('whole-coriander','split-coriander','oil-coriander','chickpeas'),
    'iran': ('wheat-3','wheat-4','bottled-sunflower-oil','refined-sunflower-oil'),
    'indonesia': ('whole-coriander','split-coriander','chickpeas','peas'),
    'vietnam': ('corn','peas','whole-coriander','refined-sunflower-oil'),
    'uae': ('whole-coriander','chickpeas','bottled-sunflower-oil','red-lentils'),
    'saudi-arabia': ('chickpeas','barley','whole-coriander','bottled-sunflower-oil'),
    'sri-lanka': ('red-lentils','green-lentils','whole-coriander','split-coriander'),
    'bangladesh': ('wheat-3','chickpeas','red-lentils','whole-coriander'),
    'china': ('flax','peas','barley','whole-coriander'),
    'uzbekistan': ('wheat-3','wheat-4','bottled-sunflower-oil','refined-sunflower-oil'),
    'kazakhstan': ('wheat-3','barley','other-oilseeds','refined-sunflower-oil'),
    'turkey': ('whole-coriander','chickpeas','flax','refined-sunflower-oil'),
}
MARKET_CHECKS = {
    'india': ('spice','sea','origin','quality_docs'),
    'iran': ('wheat','rail','oil','origin'),
    'indonesia': ('spice','sea','quality_docs','origin'),
    'vietnam': ('food','sea','quality_docs','origin'),
    'uae': ('oil','sea','distribution','origin'),
    'saudi-arabia': ('food','sea','distribution','origin'),
    'sri-lanka': ('pulses','sea','quality_docs','origin'),
    'bangladesh': ('pulses','sea','food','origin'),
    'china': ('food','route','quality_docs','origin'),
    'uzbekistan': ('wheat','rail','oil','origin'),
    'kazakhstan': ('wheat','rail','route','origin'),
    'turkey': ('spice','route','quality_docs','origin'),
}
PRODUCT_GROUP = {
    **dict.fromkeys(('wheat-3','wheat-4','feed-wheat','barley','corn'),'grain'),
    **dict.fromkeys(('chickpeas','peas','red-lentils','green-lentils'),'pulses'),
    **dict.fromkeys(('whole-coriander','split-coriander','oil-coriander'),'spices'),
    **dict.fromkeys(('flax','other-oilseeds'),'seeds'),
    **dict.fromkeys(('refined-sunflower-oil','unrefined-sunflower-oil'),'oil'),
    'bottled-sunflower-oil':'bottled',
}
# Field order: short labels, extra labels, group packing, group quality, market buyer checks.
# Every display string is localized; no switch to English for a missing locale.
TEXT = {
'en': {
'hero': ('Agricultural commodities for international buyers',
         'Enquire about wheat, pulses, coriander, oilseeds and sunflower oil. Agree the lot specification, packaging and destination before confirming a supply proposal.'),
'steps': [('Specify your requirement','Share commodity, quantity, quality targets and destination.'),
          ('Agree the lot and terms','Confirm product origin, tests, packing and commercial terms.'),
          ('Plan shipment','Check documentation, transport availability and the agreed delivery point.')],
'trust': ('A clear supply process','TK GROUP is the corporate brand of OOO «ТК Групп». EXPORT identifies its export business. Sourcing and delivery are arranged according to the agreed lot and contract.'),
'labels': ['Request company profile','Specification checklist','Products to enquire about','Before requesting a quote','Parameters and measurement basis are agreed for each lot; stated examples are enquiry targets, not stock or guaranteed specifications.','Potential enquiries only. The actual origin, import eligibility, route, availability and delivery are subject to confirmation.','Selected Incoterms® 2020 rules; agree the named place or port and mode in the contract.','Enquiries may include'],
'extra': ['Crop year','Test method and sample basis','Oil content','Crop identity','Packing format','Shelf life','Case and pallet configuration'],
'units': ['by agreed method','seconds','g/L','mm or agreed grading','year','as agreed','mg KOH/g','meq O₂/kg','% (basis agreed)','months'],
'pack': ['Bulk cargo or bags, subject to lot and loading conditions.','25 or 50 kg bags, FIBC or pallets as agreed.','25 or 50 kg bags, FIBC or pallets with suitable cargo protection as agreed.','Bagged, FIBC or palletized according to commodity and receiving requirements.','Food-compatible transport or agreed packaging; confirm container, tank or bulk handling with carrier.','5 L bottles by agreement; specify cases, pallet and label requirements.'],
'quality': ['Specify protein/quality purpose, moisture, test weight and relevant contaminants.','Specify size, purity, moisture, broken/damaged share and intended use.','Specify purity, moisture, split share and volatile oil method/basis for processing.','Specify purity, moisture, end use and oil concentration if relevant.','Confirm refining grade, acid and peroxide values, test method and food safety requirements.','Confirm oil quality, bottle volume, case configuration, shelf life and destination label requirements.'],
'checks': ['Provide purity, moisture, split allowance, and volatile oil specification including test method and measurement basis.','Specify wheat grade, target protein/gluten, test weight and intended use.','Identify the named port or terminal, quantities, packing and required arrival window.','Identify the border crossing and receiving station separately; confirm wagon acceptance and unloading.','Specify refining grade, bottle size/case format or bulk handling, and applicable label requirements.','Specify food or processing use, grade and relevant quality/safety tests.','Specify whether cargo is for local import, wholesale distribution or re-export and the packaging/label requirements.','Confirm allowed commodity and true origin with the importer; verify applicable trade and entry restrictions before booking.','Confirm applicable plant-health, food safety, inspection and document requirements for the exact commodity and origin.','Specify whole/split form, size, purity, moisture and damaged-share targets.','Agree the exact named delivery point, available transport and border/transit conditions.'],
},
'ru': {
'hero': ('Сельхозпродукция для международных покупателей','Запросите пшеницу, бобовые, кориандр, масличные культуры и подсолнечное масло. Согласуем характеристики партии, упаковку и пункт назначения до подтверждения предложения.'),
'steps': [('Укажите потребность','Товар, объём, требования к качеству и пункт назначения.'),
          ('Согласуйте партию и условия','Подтвердите происхождение, испытания, упаковку и коммерческие условия.'),
          ('Спланируйте перевозку','Проверим документы, доступность транспорта и согласованный пункт поставки.')],
'trust': ('Прозрачный процесс поставки','ТК Групп — корпоративный бренд ООО «ТК Групп». EXPORT обозначает экспортное направление. Закупка и доставка организуются согласно согласованной партии и договору.'),
'labels': ['Запросить карточку предприятия','Показатели для спецификации','Товары для запроса','До запроса предложения','Показатели и методика измерения согласуются по партии; указанные примеры — ориентиры для запроса, а не наличие или гарантированная спецификация.','Возможные запросы. Фактическое происхождение, допуск к ввозу, маршрут, наличие и доставка требуют подтверждения.','Выбранные условия Инкотермс® 2020; в договоре согласуйте вид транспорта и конкретный пункт или порт.','Возможные товары для запроса'],
'extra': ['Год урожая','Метод анализа и основа отбора проб','Содержание масла','Вид культуры','Формат упаковки','Срок хранения','Комплектация коробов и палет'],
'units': ['по согласованной методике','с','г/л','мм или согласованная фракция','год','по согласованию','мг KOH/г','мэкв O₂/кг','% (основа согласуется)','мес.'],
'pack': ['Навалом или в мешках с учётом партии и условий погрузки.','Мешки 25 или 50 кг, МКР или палеты по согласованию.','Мешки 25 или 50 кг, МКР или палеты с согласованной защитой груза.','Мешки, МКР или палеты с учётом культуры и условий приёмки.','Пищевой транспорт или согласованная тара; контейнер, цистерну или налив подтвердить с перевозчиком.','Бутылки 5 л по согласованию; укажите короба, палеты и требования к этикетке.'],
'quality': ['Укажите назначение зерна, белок, влажность, натуру и применимые показатели загрязнений.','Укажите калибр, чистоту, влажность, долю дроблёных/повреждённых зёрен и назначение.','Укажите чистоту, влажность, долю дроблёных семян и метод и основу анализа эфирного масла для переработки.','Укажите чистоту, влажность, назначение и содержание масла при необходимости.','Подтвердите степень рафинации, кислотное и перекисное числа, метод анализа и требования безопасности.','Подтвердите качество масла, объём бутылки, комплектацию коробов, срок годности и требования к маркировке.'],
'checks': ['Укажите чистоту, влажность, долю дроблёных семян и требования к эфирному маслу с методом и единицами анализа.','Укажите класс пшеницы, целевой белок/клейковину, натуру и назначение.','Укажите конкретный порт или терминал, объём, упаковку и требуемый срок прибытия.','Укажите отдельно погранпереход и конечную станцию; подтвердите приём вагона и выгрузку.','Укажите степень рафинации, объём бутылки/короба или условия налива и требования к маркировке.','Укажите пищевое или перерабатывающее назначение, сорт и требуемые анализы качества/безопасности.','Укажите назначение партии: ввоз на местный рынок, оптовая торговля или реэкспорт, а также требования к упаковке и маркировке.','С импортёром подтвердите допустимость товара и фактического происхождения; до бронирования проверьте торговые ограничения и условия ввоза.','Подтвердите применимые фитосанитарные требования, безопасность пищевой продукции, контроль и документы по конкретному товару и происхождению.','Укажите цельную/колотую форму, калибр, чистоту, влажность и допустимый процент повреждений.','Согласуйте конкретный пункт назначения, доступный транспорт и условия границы/транзита.'],
},
'fa': {
'hero': ('محصولات کشاورزی برای خریداران بین‌المللی','برای گندم، حبوبات، گشنیز، دانه‌های روغنی و روغن آفتابگردان استعلام بگیرید. پیش از تأیید پیشنهاد، مشخصات محموله، بسته‌بندی و مقصد را توافق کنید.'),
'steps': [('نیاز خود را مشخص کنید','محصول، مقدار، کیفیت مورد نظر و مقصد را اعلام کنید.'),('محموله و شرایط را توافق کنید','منشأ، آزمایش‌ها، بسته‌بندی و شرایط تجاری را تأیید کنید.'),('حمل را برنامه‌ریزی کنید','مدارک، امکان حمل و محل تحویل توافق‌شده را بررسی کنید.')],
'trust': ('فرایند روشن تأمین','TK GROUP نام تجاری شرکت ООО «ТК Групп» است. EXPORT به فعالیت صادراتی اشاره دارد. تأمین و تحویل طبق محموله و قرارداد توافق‌شده انجام می‌شود.'),
'labels': ['درخواست معرفی شرکت','فهرست مشخصات','محصولات قابل استعلام','پیش از درخواست قیمت','شاخص‌ها و روش اندازه‌گیری برای هر محموله توافق می‌شوند؛ نمونه‌ها هدف استعلام هستند، نه تضمین موجودی یا مشخصات.','صرفاً استعلام‌های احتمالی؛ منشأ واقعی، مجوز ورود، مسیر، موجودی و تحویل نیاز به تأیید دارند.','شرایط منتخب اینکوترمز ۲۰۲۰؛ محل یا بندر مشخص و روش حمل را در قرارداد توافق کنید.','استعلام ممکن است شامل این محصولات باشد'],
'extra': ['سال برداشت','روش آزمون و مبنای نمونه‌گیری','مقدار روغن','نوع محصول','نوع بسته‌بندی','مدت ماندگاری','چیدمان کارتن و پالت'],
'units': ['طبق روش توافق‌شده','ثانیه','گرم بر لیتر','میلی‌متر یا درجه‌بندی توافقی','سال','طبق توافق','میلی‌گرم KOH بر گرم','میلی‌اکی‌والان O₂ بر کیلوگرم','٪ (مبنای توافقی)','ماه'],
'pack': ['فله یا کیسه، بسته به شرایط محموله و بارگیری.','کیسه ۲۵ یا ۵۰ کیلوگرمی، جامبو بگ یا پالت طبق توافق.','کیسه ۲۵ یا ۵۰ کیلوگرمی، جامبو بگ یا پالت با حفاظت توافقی.','کیسه، جامبو بگ یا پالت متناسب با محصول و محل دریافت.','حمل مناسب مواد غذایی یا بسته‌بندی توافقی؛ نوع مخزن یا حمل فله با حمل‌کننده تأیید شود.','بطری ۵ لیتری طبق توافق؛ کارتن، پالت و برچسب را مشخص کنید.'],
'quality': ['کاربرد، پروتئین، رطوبت، وزن حجمی و آزمون آلاینده‌های مرتبط را مشخص کنید.','اندازه، خلوص، رطوبت، سهم دانه‌های شکسته یا آسیب‌دیده و کاربرد را مشخص کنید.','خلوص، رطوبت، سهم دانه‌های شکسته و روش و مبنای آزمون اسانس را مشخص کنید.','خلوص، رطوبت، کاربرد و در صورت نیاز مقدار روغن را مشخص کنید.','درجه تصفیه، عدد اسیدی و پراکسید، روش آزمون و الزامات ایمنی غذایی را تأیید کنید.','کیفیت روغن، حجم بطری، چیدمان کارتن، ماندگاری و برچسب مقصد را تأیید کنید.'],
'checks': ['خلوص، رطوبت، درصد شکستگی مجاز و مشخصات اسانس شامل روش و مبنای آزمون را اعلام کنید.','درجه گندم، پروتئین و گلوتن هدف، وزن حجمی و کاربرد را مشخص کنید.','بندر یا پایانه مشخص، مقدار، بسته‌بندی و زمان ورود را اعلام کنید.','گذرگاه مرزی و ایستگاه مقصد را جداگانه مشخص و پذیرش واگن و تخلیه را تأیید کنید.','درجه تصفیه، اندازه بطری یا کارتن یا حمل فله و الزامات برچسب را مشخص کنید.','کاربرد غذایی یا فرآوری، درجه و آزمون‌های کیفیت و ایمنی را مشخص کنید.','واردات محلی، توزیع عمده یا صادرات مجدد و الزامات بسته‌بندی و برچسب را مشخص کنید.','مجاز بودن محصول و منشأ واقعی را با واردکننده و محدودیت‌های تجاری و ورود را پیش از رزرو بررسی کنید.','الزامات سلامت گیاه، ایمنی غذا، بازرسی و مدارک مربوط به محصول و منشأ دقیق را تأیید کنید.','شکل کامل یا شکسته، اندازه، خلوص، رطوبت و سهم آسیب‌دیده را مشخص کنید.','محل تحویل دقیق، روش حمل موجود و شرایط مرزی و ترانزیت را توافق کنید.'],
},
'hi': {
'hero': ('अंतरराष्ट्रीय खरीदारों के लिए कृषि उत्पाद','गेहूं, दलहन, धनिया, तिलहन और सूरजमुखी तेल के लिए पूछताछ करें। आपूर्ति प्रस्ताव की पुष्टि से पहले खेप के विनिर्देश, पैकेजिंग और गंतव्य तय करें।'),
'steps': [('अपनी आवश्यकता बताएं','उत्पाद, मात्रा, गुणवत्ता लक्ष्य और गंतव्य बताएं।'),('खेप और शर्तें तय करें','मूल स्थान, परीक्षण, पैकिंग और व्यापार शर्तों की पुष्टि करें।'),('परिवहन की योजना बनाएं','दस्तावेज़, परिवहन उपलब्धता और सहमत गंतव्य जांचें।')],
'trust': ('स्पष्ट आपूर्ति प्रक्रिया','TK GROUP कंपनी ООО «ТК Групп» का कॉरपोरेट ब्रांड है। EXPORT निर्यात गतिविधि को दर्शाता है। खरीद और डिलीवरी सहमत खेप और अनुबंध के अनुसार तय होती है।'),
'labels': ['कंपनी प्रोफ़ाइल मांगें','विनिर्देश सूची','पूछताछ के लिए उत्पाद','मूल्य प्रस्ताव मांगने से पहले','मापदंड और माप विधि प्रत्येक खेप के लिए तय होते हैं; उदाहरण केवल पूछताछ के लक्ष्य हैं, उपलब्ध स्टॉक या गारंटी नहीं।','केवल संभावित पूछताछ। वास्तविक मूल स्थान, आयात पात्रता, मार्ग, उपलब्धता और डिलीवरी की पुष्टि आवश्यक है।','चयनित इन्कोटर्म्स 2020 नियम; अनुबंध में निर्दिष्ट स्थान या बंदरगाह और परिवहन तय करें।','पूछताछ में ये उत्पाद शामिल हो सकते हैं'],
'extra': ['फसल वर्ष','परीक्षण विधि और नमूना आधार','तेल की मात्रा','फसल की पहचान','पैकिंग प्रकार','शेल्फ लाइफ','कार्टन और पैलेट व्यवस्था'],
'units': ['सहमति की विधि से','सेकंड','ग्राम/लीटर','मिमी या निर्धारित वर्ग','वर्ष','सहमति के अनुसार','मिग्रा KOH/ग्राम','मिली-समतुल्य O₂/किग्रा','% (आधार सहमति से)','महीने'],
'pack': ['खेप और लोडिंग के अनुसार खुला माल या बोरे।','सहमति से 25 या 50 किग्रा बोरे, FIBC या पैलेट।','सहमत सुरक्षा के साथ 25 या 50 किग्रा बोरे, FIBC या पैलेट।','फसल और प्राप्ति की शर्तों के अनुसार बोरे, FIBC या पैलेट।','खाद्य-संगत परिवहन या सहमत पैकिंग; कैरियर से टैंक, कंटेनर या खुले माल की पुष्टि करें।','सहमति से 5 लीटर की बोतलें; कार्टन, पैलेट और लेबल बताएं।'],
'quality': ['उपयोग, प्रोटीन, नमी, परीक्षण भार और संबंधित दूषक बताएं।','आकार, शुद्धता, नमी, टूटे या क्षतिग्रस्त दानों का अंश और उपयोग बताएं।','शुद्धता, नमी, टूटे दानों का अंश और वाष्पशील तेल के परीक्षण की विधि व आधार बताएं।','शुद्धता, नमी, उपयोग और जरूरत होने पर तेल की मात्रा बताएं।','रिफाइनिंग ग्रेड, अम्ल व पेरॉक्साइड मान, परीक्षण विधि और खाद्य सुरक्षा की पुष्टि करें।','तेल गुणवत्ता, बोतल, कार्टन, शेल्फ लाइफ और गंतव्य लेबल की पुष्टि करें।'],
'checks': ['शुद्धता, नमी, टूटे दानों की स्वीकार्य सीमा और वाष्पशील तेल की परीक्षण विधि व माप आधार बताएं।','गेहूं का ग्रेड, लक्षित प्रोटीन/ग्लूटेन, परीक्षण भार और उपयोग बताएं।','विशिष्ट बंदरगाह या टर्मिनल, मात्रा, पैकिंग और आवश्यक आगमन समय बताएं।','सीमा पार बिंदु और प्राप्ति स्टेशन अलग बताएं; वैगन स्वीकार्यता और उतराई की पुष्टि करें।','रिफाइनिंग ग्रेड, बोतल या कार्टन का आकार अथवा थोक ढुलाई और लेबल आवश्यकताएं बताएं।','खाद्य या प्रसंस्करण उपयोग, ग्रेड और गुणवत्ता/सुरक्षा जांच बताएं।','स्थानीय आयात, थोक वितरण या पुनर्निर्यात और पैकिंग/लेबल आवश्यकताएं बताएं।','आयातक से उत्पाद और वास्तविक मूल स्थान की अनुमति जांचें; बुकिंग से पहले व्यापार और प्रवेश शर्तें जांचें।','विशिष्ट उत्पाद और मूल स्थान की पादप स्वास्थ्य, खाद्य सुरक्षा, निरीक्षण तथा दस्तावेज़ आवश्यकताओं की पुष्टि करें।','साबुत या टूटे रूप, आकार, शुद्धता, नमी और क्षतिग्रस्त अंश बताएं।','निर्दिष्ट डिलीवरी स्थान, उपलब्ध परिवहन और सीमा/ट्रांजिट शर्तें तय करें।'],
},
'id': {
'hero': ('Komoditas pertanian untuk pembeli internasional','Ajukan kebutuhan gandum, kacang-kacangan, ketumbar, biji minyak, dan minyak bunga matahari. Sepakati spesifikasi lot, kemasan, dan tujuan sebelum konfirmasi penawaran.'),
'steps': [('Sampaikan kebutuhan','Sampaikan komoditas, jumlah, sasaran mutu, dan tujuan.'),('Sepakati lot dan ketentuan','Konfirmasikan asal, pengujian, kemasan, dan syarat komersial.'),('Rencanakan pengiriman','Periksa dokumen, ketersediaan transportasi, dan titik serah yang disepakati.')],
'trust': ('Proses pasokan yang jelas','TK GROUP adalah merek korporat OOO «ТК Групп». EXPORT menandai kegiatan ekspornya. Pengadaan dan pengiriman diatur menurut lot dan kontrak yang disepakati.'),
'labels': ['Minta profil perusahaan','Daftar spesifikasi','Produk untuk permintaan','Sebelum meminta penawaran','Parameter dan dasar pengukuran disepakati per lot; contoh adalah sasaran permintaan, bukan stok atau spesifikasi yang dijamin.','Hanya potensi permintaan. Asal aktual, kelayakan impor, rute, ketersediaan, dan pengiriman perlu dikonfirmasi.','Pilihan aturan Incoterms® 2020; sepakati tempat atau pelabuhan dan moda dalam kontrak.','Permintaan dapat meliputi'],
'extra': ['Tahun panen','Metode uji dan dasar sampel','Kadar minyak','Jenis tanaman','Format kemasan','Masa simpan','Konfigurasi karton dan palet'],
'units': ['metode disepakati','detik','g/L','mm atau kelas disepakati','tahun','sesuai kesepakatan','mg KOH/g','meq O₂/kg','% (dasar disepakati)','bulan'],
'pack': ['Curah atau karung, sesuai kondisi lot dan pemuatan.','Karung 25 atau 50 kg, FIBC atau palet sesuai kesepakatan.','Karung 25 atau 50 kg, FIBC atau palet dengan perlindungan yang disepakati.','Karung, FIBC atau palet menurut komoditas dan kondisi penerimaan.','Angkutan yang sesuai untuk pangan atau kemasan yang disepakati; konfirmasikan tangki, kontainer atau penanganan curah dengan pengangkut.','Botol 5 L sesuai kesepakatan; tentukan karton, palet, dan label.'],
'quality': ['Tentukan penggunaan, protein, kadar air, berat uji, dan kontaminan yang relevan.','Tentukan ukuran, kemurnian, kadar air, bagian pecah/rusak, dan penggunaan.','Tentukan kemurnian, kadar air, bagian pecah, metode dan dasar uji minyak atsiri.','Tentukan kemurnian, kadar air, penggunaan, dan kadar minyak jika relevan.','Konfirmasikan tingkat pemurnian, bilangan asam dan peroksida, metode uji, serta keamanan pangan.','Konfirmasikan mutu minyak, volume botol, konfigurasi karton, masa simpan, dan label tujuan.'],
'checks': ['Sampaikan kemurnian, kadar air, toleransi pecah dan spesifikasi minyak atsiri termasuk metode dan dasar pengukuran.','Tentukan kelas gandum, target protein/gluten, berat uji, dan penggunaan.','Tentukan pelabuhan atau terminal, jumlah, kemasan, dan rentang waktu kedatangan.','Tentukan perlintasan perbatasan dan stasiun penerima secara terpisah; konfirmasikan penerimaan gerbong dan pembongkaran.','Tentukan tingkat pemurnian, ukuran botol/karton atau penanganan curah, serta label.','Tentukan penggunaan pangan atau pengolahan, kelas, dan uji mutu/keamanan.','Tentukan impor lokal, distribusi grosir atau ekspor ulang serta kebutuhan kemasan/label.','Konfirmasikan komoditas dan asal aktual yang diizinkan dengan importir; periksa pembatasan perdagangan dan masuk sebelum pemesanan.','Konfirmasikan persyaratan kesehatan tumbuhan, keamanan pangan, inspeksi dan dokumen menurut komoditas serta asal.','Tentukan bentuk utuh/pecah, ukuran, kemurnian, kadar air, dan bagian rusak.','Sepakati titik penyerahan, transportasi tersedia, serta kondisi perbatasan/transit.'],
},
'vi': {
'hero': ('Nông sản cho khách hàng quốc tế','Gửi yêu cầu về lúa mì, đậu đỗ, hạt rau mùi, hạt có dầu và dầu hướng dương. Thống nhất thông số lô hàng, bao bì và điểm đến trước khi xác nhận chào hàng.'),
'steps': [('Nêu nhu cầu','Nêu mặt hàng, số lượng, mục tiêu chất lượng và điểm đến.'),('Thống nhất lô hàng và điều kiện','Xác nhận xuất xứ, phép thử, bao bì và điều kiện thương mại.'),('Lập kế hoạch vận chuyển','Kiểm tra chứng từ, khả năng vận chuyển và điểm giao đã thống nhất.')],
'trust': ('Quy trình cung ứng rõ ràng','TK GROUP là thương hiệu doanh nghiệp của OOO «ТК Групп». EXPORT chỉ hoạt động xuất khẩu. Việc thu mua và giao hàng được sắp xếp theo lô hàng và hợp đồng đã thống nhất.'),
'labels': ['Yêu cầu hồ sơ doanh nghiệp','Danh mục thông số','Sản phẩm có thể hỏi hàng','Trước khi hỏi giá','Thông số và cơ sở đo lường được thống nhất cho từng lô; ví dụ chỉ là mục tiêu hỏi hàng, không phải tồn kho hay thông số bảo đảm.','Chỉ là yêu cầu tiềm năng. Xuất xứ thực tế, khả năng nhập khẩu, tuyến, nguồn hàng và giao hàng cần xác nhận.','Các điều kiện Incoterms® 2020 được chọn; thống nhất địa điểm/cảng cụ thể và phương thức vận chuyển trong hợp đồng.','Yêu cầu có thể bao gồm'],
'extra': ['Năm thu hoạch','Phương pháp thử và cơ sở lấy mẫu','Hàm lượng dầu','Loại cây trồng','Dạng bao bì','Hạn sử dụng','Cấu hình thùng và pallet'],
'units': ['theo phương pháp thống nhất','giây','g/L','mm hoặc cấp cỡ thống nhất','năm','theo thỏa thuận','mg KOH/g','meq O₂/kg','% (cơ sở thống nhất)','tháng'],
'pack': ['Hàng rời hoặc đóng bao tùy lô và điều kiện xếp hàng.','Bao 25 hoặc 50 kg, FIBC hoặc pallet theo thỏa thuận.','Bao 25 hoặc 50 kg, FIBC hoặc pallet với biện pháp bảo vệ đã thống nhất.','Bao, FIBC hoặc pallet tùy mặt hàng và điều kiện tiếp nhận.','Vận tải phù hợp thực phẩm hoặc bao bì thống nhất; xác nhận bồn, container hoặc hàng rời với đơn vị vận tải.','Chai 5 L theo thỏa thuận; quy định thùng, pallet và nhãn.'],
'quality': ['Nêu mục đích sử dụng, protein, độ ẩm, khối lượng thể tích và chất ô nhiễm liên quan.','Nêu kích cỡ, độ tinh khiết, độ ẩm, tỷ lệ hạt vỡ/hỏng và mục đích sử dụng.','Nêu độ tinh khiết, độ ẩm, tỷ lệ hạt vỡ, phương pháp và cơ sở đo tinh dầu.','Nêu độ tinh khiết, độ ẩm, mục đích sử dụng và hàm lượng dầu nếu liên quan.','Xác nhận cấp tinh luyện, chỉ số axit/peroxit, phép thử và an toàn thực phẩm.','Xác nhận chất lượng dầu, dung tích chai, quy cách thùng, hạn dùng và nhãn tại nơi đến.'],
'checks': ['Nêu độ tinh khiết, độ ẩm, tỷ lệ hạt vỡ cho phép và yêu cầu tinh dầu gồm phương pháp và cơ sở đo.','Nêu cấp lúa mì, mục tiêu protein/gluten, khối lượng thể tích và mục đích sử dụng.','Nêu cảng hoặc ga hàng cụ thể, số lượng, bao bì và thời gian cần đến.','Nêu riêng cửa khẩu và ga tiếp nhận; xác nhận chấp nhận toa xe và dỡ hàng.','Nêu cấp tinh luyện, dung tích chai/thùng hoặc phương án hàng rời và nhãn.','Nêu mục đích thực phẩm hoặc chế biến, cấp hạng và các phép thử chất lượng/an toàn.','Nêu nhập khẩu nội địa, phân phối bán buôn hay tái xuất và yêu cầu bao bì/nhãn.','Xác nhận mặt hàng và xuất xứ thực tế được phép với nhà nhập khẩu; kiểm tra hạn chế thương mại và nhập cảnh trước khi đặt chỗ.','Xác nhận quy định kiểm dịch thực vật, an toàn thực phẩm, kiểm tra và chứng từ theo mặt hàng và xuất xứ cụ thể.','Nêu dạng nguyên/tách, kích cỡ, độ tinh khiết, độ ẩm và tỷ lệ hạt hỏng.','Thống nhất điểm giao cụ thể, phương thức vận tải và điều kiện biên giới/quá cảnh.'],
},
'ar': {
'hero': ('سلع زراعية للمشترين الدوليين','استفسر عن القمح والبقول والكزبرة والبذور الزيتية وزيت دوار الشمس. اتفق على مواصفات الدفعة والتعبئة والوجهة قبل تأكيد عرض التوريد.'),
'steps': [('حدد احتياجاتك','اذكر السلعة والكمية والجودة المطلوبة والوجهة.'),('اتفق على الدفعة والشروط','أكد المنشأ والفحوص والتعبئة والشروط التجارية.'),('خطط للشحن','تحقق من المستندات وتوافر النقل ونقطة التسليم المتفق عليها.')],
'trust': ('عملية توريد واضحة','TK GROUP هي العلامة التجارية لشركة ООО «ТК Групп». يشير EXPORT إلى نشاط التصدير. يتم ترتيب التوريد والتسليم وفق الدفعة والعقد المتفق عليهما.'),
'labels': ['اطلب ملف الشركة','قائمة المواصفات','منتجات للاستفسار','قبل طلب عرض السعر','يتم الاتفاق على المؤشرات وأساس القياس لكل دفعة؛ الأمثلة أهداف للاستفسار وليست مخزوناً أو مواصفات مضمونة.','استفسارات محتملة فقط. يلزم تأكيد المنشأ الفعلي وأهلية الاستيراد والمسار والتوافر والتسليم.','شروط إنكوترمز ٢٠٢٠ المختارة؛ اتفق على المكان أو الميناء المحدد ووسيلة النقل في العقد.','قد يشمل الاستفسار'],
'extra': ['سنة الحصاد','طريقة الاختبار وأساس أخذ العينة','محتوى الزيت','نوع المحصول','شكل التعبئة','مدة الصلاحية','ترتيب الكراتين والمنصات'],
'units': ['حسب الطريقة المتفق عليها','ثانية','غرام/لتر','مم أو تصنيف متفق عليه','سنة','حسب الاتفاق','ملغ KOH/غ','ملي مكافئ O₂/كغ','٪ (الأساس متفق عليه)','أشهر'],
'pack': ['سائب أو معبأ في أكياس حسب الدفعة وظروف التحميل.','أكياس ٢٥ أو ٥٠ كغ أو FIBC أو منصات حسب الاتفاق.','أكياس ٢٥ أو ٥٠ كغ أو FIBC أو منصات مع حماية متفق عليها.','أكياس أو FIBC أو منصات حسب المحصول وشروط الاستلام.','نقل ملائم للغذاء أو تعبئة متفق عليها؛ أكد الخزان أو الحاوية أو المناولة السائبة مع الناقل.','عبوات ٥ لتر حسب الاتفاق؛ حدد الكراتين والمنصات ومتطلبات الملصقات.'],
'quality': ['حدد الاستخدام والبروتين والرطوبة والوزن الحجمي والملوثات ذات الصلة.','حدد الحجم والنقاء والرطوبة ونسبة الحبوب المكسورة أو التالفة والاستخدام.','حدد النقاء والرطوبة ونسبة الكسر وطريقة وأساس تحليل الزيت العطري.','حدد النقاء والرطوبة والاستخدام ومحتوى الزيت إن لزم.','أكد درجة التكرير والرقمين الحمضي والبيروكسيدي وطريقة الاختبار ومتطلبات سلامة الغذاء.','أكد جودة الزيت وحجم العبوة وترتيب الكراتين والصلاحية ومتطلبات الملصقات في الوجهة.'],
'checks': ['اذكر النقاء والرطوبة ونسبة الكسر المقبولة ومواصفات الزيت العطري مع طريقة وأساس القياس.','حدد درجة القمح والبروتين والغلوتين المستهدفين والوزن الحجمي والاستخدام.','حدد الميناء أو المحطة والكمية والتعبئة وفترة الوصول المطلوبة.','حدد المعبر الحدودي ومحطة الاستلام بشكل منفصل وأكد قبول العربات والتفريغ.','حدد درجة التكرير وحجم العبوة أو الكرتون أو المناولة السائبة ومتطلبات الملصقات.','حدد الاستخدام الغذائي أو التصنيعي والدرجة وفحوص الجودة والسلامة.','حدد ما إذا كانت الشحنة للاستيراد المحلي أو التوزيع بالجملة أو إعادة التصدير ومتطلبات التعبئة والملصقات.','أكد مع المستورد السماح بالسلعة ومنشئها الحقيقي وافحص قيود التجارة والدخول قبل الحجز.','أكد متطلبات الصحة النباتية وسلامة الغذاء والتفتيش والمستندات للسلعة والمنشأ المحددين.','حدد الشكل الكامل أو المجروش والحجم والنقاء والرطوبة ونسبة التلف.','اتفق على نقطة التسليم المحددة والنقل المتاح وشروط الحدود والعبور.'],
},
}

CHECK_KEYS = ('spice','wheat','sea','rail','oil','food','distribution','origin','quality_docs','pulses','route')
GROUP_KEYS = ('grain','pulses','spices','seeds','oil','bottled')
EXTRA_KEYS = ('crop_year','test_method','oil_content','crop_type','pack_format','shelf_life','case_format')
# These are suggested reporting units; confirm precise analytical basis.
BASE_UNIT_INDEX = (8,8,8,2,1,8,8,0,8,3,0,8,6,7)
EXTRA_UNIT_INDEX = (4,0,8,5,5,9,5)

SPEC_PENDING={'en':'Per lot','ru':'По партии','fa':'طبق محموله','hi':'खेप अनुसार','id':'Per lot','vi':'Theo lô','ar':'حسب الدفعة'}

# User-confirmed public corporate identifiers. Address is legal registration,
# not an operating office, warehouse or logistics facility.
REGISTERED_ADDRESS_RU='353556, Краснодарский край, Темрюкский район, ст-ца Тамань, ул. Калинина, д. 67, офис 1'
REGISTERED_ADDRESS_EN='67 Kalinina St., office 1, Taman, Temryuksky District, Krasnodar Krai, 353556, Russian Federation'
LEGAL_LABELS={
'en':('Legal company details','Registered address','Tax ID (INN)','State registration number (OGRN)','Verify in the Russian company register','Company profile (PDF, English / Russian)'),
'ru':('Реквизиты юридического лица','Юридический адрес','ИНН','ОГРН','Проверить в ЕГРЮЛ ФНС России','Карточка предприятия (PDF, русский / английский)'),
'fa':('مشخصات ثبتی شرکت','نشانی ثبت‌شده','شماره مالیاتی (INN)','شماره ثبت دولتی (OGRN)','بررسی در سامانه ثبت شرکت‌های روسیه','معرفی شرکت (PDF، انگلیسی / روسی)'),
'hi':('कंपनी के कानूनी विवरण','पंजीकृत पता','कर पहचान (INN)','राज्य पंजीकरण संख्या (OGRN)','रूसी कंपनी रजिस्टर में जांचें','कंपनी प्रोफ़ाइल (PDF, अंग्रेज़ी / रूसी)'),
'id':('Rincian legal perusahaan','Alamat terdaftar','Nomor pajak (INN)','Nomor registrasi negara (OGRN)','Verifikasi di registri perusahaan Rusia','Profil perusahaan (PDF, Inggris / Rusia)'),
'vi':('Thông tin pháp lý doanh nghiệp','Địa chỉ đăng ký','Mã số thuế (INN)','Số đăng ký nhà nước (OGRN)','Kiểm tra trong sổ đăng ký doanh nghiệp Nga','Hồ sơ doanh nghiệp (PDF, tiếng Anh / Nga)'),
'ar':('البيانات القانونية للشركة','العنوان المسجل','الرقم الضريبي (INN)','رقم التسجيل الحكومي (OGRN)','التحقق في سجل الشركات الروسي','ملف الشركة (PDF، الإنجليزية / الروسية)'),
}

# Locale-specific address components; proper names are transliterated, not translated.
ADDRESS_BY_LOCALE={
'en':REGISTERED_ADDRESS_EN,'ru':REGISTERED_ADDRESS_RU,
'fa':'فدراسیون روسیه، منطقه کراسنودار، شهرستان تمریوکسکی، تامان، خیابان کالینینا، پلاک ۶۷، دفتر ۱، 353556',
'hi':'रूसी संघ, क्रास्नोदार क्षेत्र, तेमर्यूक्स्की जिला, तामान, कालिनीना सड़क, भवन 67, कार्यालय 1, 353556',
'id':'Federasi Rusia, Krai Krasnodar, Distrik Temryuksky, Taman, Jl. Kalinina No. 67, kantor 1, 353556',
'vi':'Liên bang Nga, vùng Krasnodar, huyện Temryuksky, Taman, phố Kalinina, số 67, văn phòng 1, 353556',
'ar':'الاتحاد الروسي، إقليم كراسنودار، منطقة تيمريوكسكي، تامان، شارع كالينينا، مبنى ٦٧، مكتب ١، 353556',
}
COMPANY_EXTRA={
'en':('Legal company name','Company profile (PDF)','Website'),
'ru':('Наименование юридического лица','Карточка предприятия (PDF)','Сайт'),
'fa':('نام حقوقی شرکت','معرفی شرکت (PDF)','وب‌سایت'),
'hi':('कंपनी का कानूनी नाम','कंपनी प्रोफ़ाइल (PDF)','वेबसाइट'),
'id':('Nama legal perusahaan','Profil perusahaan (PDF)','Situs web'),
'vi':('Tên pháp lý doanh nghiệp','Hồ sơ doanh nghiệp (PDF)','Trang web'),
'ar':('الاسم القانوني للشركة','ملف الشركة (PDF)','الموقع الإلكتروني'),
}
BRIEF_FACTS={
'en':[('17 catalogue products','Wheat, pulses, coriander, oilseeds and sunflower oil; catalogue entries are not stock.'),('Lot-specific quality','Agree the product parameters, measurement basis and required documentation.'),('Dispatch options','Container, rail or road options are subject to confirmation.')],
'ru':[('17 товарных позиций','Пшеница, бобовые, кориандр, масличные и подсолнечное масло; каталог не отражает наличие.'),('Качество по партии','Согласовываются показатели, методика измерения и комплект документов.'),('Варианты отгрузки','Контейнерная, железнодорожная или автомобильная доставка по подтверждению.')],
'fa':[('۱۷ محصول در کاتالوگ','گندم، حبوبات، گشنیز، دانه‌های روغنی و روغن آفتابگردان؛ کاتالوگ موجودی را تضمین نمی‌کند.'),('کیفیت هر محموله','شاخص‌ها، مبنای اندازه‌گیری و مدارک لازم توافق می‌شوند.'),('روش‌های ارسال','حمل کانتینری، ریلی یا جاده‌ای نیاز به تأیید دارد.')],
'hi':[('कैटलॉग में 17 उत्पाद','गेहूं, दलहन, धनिया, तिलहन और सूरजमुखी तेल; कैटलॉग उपलब्ध स्टॉक नहीं दर्शाता।'),('खेप के अनुसार गुणवत्ता','मापदंड, माप का आधार और जरूरी दस्तावेज़ तय करें।'),('प्रेषण विकल्प','कंटेनर, रेल या सड़क के विकल्प पुष्टि के अधीन हैं।')],
'id':[('17 produk dalam katalog','Gandum, kacang-kacangan, ketumbar, biji minyak dan minyak bunga matahari; katalog bukan stok.'),('Mutu per lot','Sepakati parameter, dasar pengukuran dan dokumen yang diperlukan.'),('Opsi pengiriman','Opsi kontainer, kereta api atau jalan perlu dikonfirmasi.')],
'vi':[('17 sản phẩm trong danh mục','Lúa mì, đậu đỗ, hạt rau mùi, hạt có dầu và dầu hướng dương; danh mục không phải tồn kho.'),('Chất lượng theo từng lô','Thống nhất thông số, cơ sở đo lường và chứng từ cần thiết.'),('Phương án giao hàng','Container, đường sắt hoặc đường bộ cần được xác nhận.')],
'ar':[('١٧ منتجاً في الكتالوج','القمح والبقول والكزبرة والبذور الزيتية وزيت دوار الشمس؛ الكتالوج لا يعني مخزوناً متاحاً.'),('جودة حسب الدفعة','اتفق على المؤشرات وأساس القياس والمستندات اللازمة.'),('خيارات الشحن','خيارات الحاويات أو السكك الحديدية أو الطرق تحتاج إلى تأكيد.')],
}

def commercial(lang):
    t=locale(lang)
    x=TEXT[lang]
    legal_title,address_label,tax_label,reg_label,registry_label,pdf_cta=LEGAL_LABELS[lang]
    (profile, spec_title, market_title, checklist, spec_note, market_note, terms_note, enquiries) = x['labels']
    unit=x['units']
    check=dict(zip(CHECK_KEYS,x['checks']))
    packing=dict(zip(GROUP_KEYS,x['pack']))
    quality=dict(zip(GROUP_KEYS,x['quality']))
    extra=dict(zip(EXTRA_KEYS,zip(x['extra'],EXTRA_UNIT_INDEX)))
    specs={}
    products={}
    for k in PRODS:
        specs[k]=[{'id':SPEC_IDS[i], 'label':t['specs'][i], 'unit':unit[BASE_UNIT_INDEX[i]], 'target':TARGETS.get(k,{}).get(i,'')} for i in SPEC_INDEX[k]]
        specs[k]+=[{'id':eid, 'label':extra[eid][0], 'unit':unit[extra[eid][1]], 'target':''} for eid in EXTRA_SPECS[k]]
        group=PRODUCT_GROUP[k]
        products[k]={'description':t['product_intro'][k], 'packing':packing[group], 'quality':quality[group]}
    markets={}
    for m in MARKETS:
        # Product selection is editorial enquiry guidance; do not convey market volume or eligible origin.
        markets[m]={'intro':t['markets_list'][m]+'. '+enquiries+': '+', '.join(t['products'][k] for k in MARKET_PRODUCTS[m])+'. '+market_note,
                    'products':list(MARKET_PRODUCTS[m]),'considerations':[check[c] for c in MARKET_CHECKS[m]]}
    return {'hero_title':x['hero'][0], 'hero_lead':x['hero'][1],
            'hero_caption':{'en':'Illustrative agricultural scene; not a company facility.','ru':'Иллюстрация сельскохозяйственной отрасли, не объект компании.','fa':'تصویر نمونهٔ کشاورزی؛ نه تأسیسات شرکت.','hi':'कृषि का उदाहरणात्मक दृश्य, कंपनी की अपनी सुविधा नहीं।','id':'Ilustrasi pertanian, bukan fasilitas perusahaan.','vi':'Hình ảnh minh họa nông nghiệp, không phải cơ sở của công ty.','ar':'مشهد زراعي توضيحي، وليس منشأة تابعة للشركة.'}[lang],
            'offer_steps':x['steps'],'brief_facts':BRIEF_FACTS[lang], 'trust_title':x['trust'][0], 'trust_text':x['trust'][1],
            'company_profile_cta':profile,
            'company_legal_title':legal_title,'company_registered_address_label':address_label,
            'company_registered_address':ADDRESS_BY_LOCALE[lang],
            'company_registered_address_lang':lang,
            'company_tax_id_label':tax_label,'company_registration_id_label':reg_label,
            'company_registry_link':registry_label,'company_registry_url':'https://egrul.nalog.ru/',
            'company_tax_id':'2352056312','company_registration_id':'1202300008900','company_pdf_cta':COMPANY_EXTRA[lang][1],
            'company_name_label':COMPANY_EXTRA[lang][0],'company_website_label':COMPANY_EXTRA[lang][2],
            'company_website_url':'https://pramio.ru/tk-group/','company_website_display':'pramio.ru/tk-group/','product_specs_title':spec_title,'market_products_title':market_title,'buyer_checklist_title':checklist,
            'spec_pending':SPEC_PENDING[lang],'spec_note':spec_note,'market_note':market_note,'terms_note':terms_note,
            'product_specs':specs,'products':products,'markets':markets}

def validate():
    assert set(TEXT)==set(LANGS)
    assert set(PRODS)==set(PRODUCT_GROUP)==set(EXTRA_SPECS)==set(SPEC_INDEX)
    assert set(MARKETS)==set(MARKET_PRODUCTS)==set(MARKET_CHECKS)
    for lang,x in TEXT.items():
        assert [len(x[k]) for k in ('hero','steps','trust','labels','extra','units','pack','quality','checks')]==[2,3,2,8,7,10,6,6,11],lang
        c=commercial(lang)
        for sku, rows in c['product_specs'].items():
            assert len(rows)>=4 and len({r['id'] for r in rows})==len(rows)
            assert all(r['label'] and r['unit'] for r in rows)
            assert not any(r['target'] for r in rows) or sku in ('wheat-3','wheat-4')
        for slug,market in c['markets'].items():
            assert len(market['products'])==4 and set(market['products'])<=set(PRODS)
            assert len(market['considerations'])==4 and all(market['considerations'])
        print(lang, len(c['products']),len(c['markets']),sum(map(len,c['product_specs'].values())))
    assert all(len(set(c['intro'] for c in commercial(l)['markets'].values()))==12 for l in LANGS)

if __name__=='__main__':
    validate()
