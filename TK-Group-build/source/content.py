LANGS={'en':'English','ru':'Русский','fa':'فارسی','hi':'हिन्दी','id':'Bahasa Indonesia','vi':'Tiếng Việt','ar':'العربية'}
PAGES=['home','about','products','grains','pulses','spices','oilseeds','vegetable-oils','logistics','packaging','presence','markets','quality','buyers','suppliers','rfq','contacts','privacy','credits']
CATS={'grains':['wheat-3','wheat-4','feed-wheat','barley','corn'],'pulses':['chickpeas','peas','red-lentils','green-lentils'],'spices':['whole-coriander','split-coriander','oil-coriander'],'oilseeds':['flax','other-oilseeds'],'vegetable-oils':['refined-sunflower-oil','unrefined-sunflower-oil','bottled-sunflower-oil']}
PRODS=[p for a in CATS.values() for p in a]
METHODS=['container','hopper','fibc','bag','bulk','wagon','truck','ship']
M_PHOTOS=['container','hopper','fibc','bag','elevator','wagon','truck','port']
MARKETS=['india','iran','indonesia','vietnam','uae','saudi-arabia','sri-lanka','bangladesh','china','uzbekistan','kazakhstan','turkey']
REGIONS=['simferopol','krasnodar','rostov','saint-petersburg']
KEYS=['tagline','intro','explore','quote','logistics','catalog','offer','potential','spec','confirm','pack','transport','delivery','quality','request','manager','process','process_intro','markets','presence','suppliers','contact','privacy','note','docs','incoterms','origin','prep','select','submit','required','success','error','menu','close','back','learn','consent','illustrative','details','status','phone','whatsapp','attachment','language','source','supplier_intro','buyer_intro','privacy_text','search','no_results','email','volume','country','company','name','port','date','requirements','message','crop','price','vat','location','cleaning','rail','yes','no','no_preference','terms','reference','legal','routing','no_claims','all_products']
RAW={
'en':[
'Agricultural Commodities. Global Supply.|Agricultural sourcing, preparation and export logistics arranged to the requirements of international buyers.|Explore products|Request a quotation|Export logistics|Product catalogue|Supply solutions|Potential supply routes|Technical specification|Confirmed for each lot by agreement|Packaging|Transport|Delivery terms|Quality & compliance|Send a commercial request|Contact a manager|From producer to buyer|A coordinated supply chain, with each operation agreed for your cargo.|Global markets|Our presence|For suppliers|Contact us|Privacy policy|Availability, origin, quality and delivery are subject to contract and applicable trade restrictions.|Export documentation|Incoterms® 2020|Possible origin|Preparation|Select an option|Send request|Required fields|Request registered. Reference:|Unable to submit. Please try again or contact us by phone or WhatsApp.|Menu|Close|Back|Read more|I agree to the processing of my data for this request.|Illustrative imagery, not evidence of company assets or completed shipments.|Details|Status|Telephone|WhatsApp|Attach specification or report (PDF, max. 5 MB)|Language|Source|Offer your available agricultural commodities for purchase.|Submit your specifications, quantity and destination to receive a tailored commercial proposal.|We use the data you submit to respond to your enquiry and discuss a potential contract. Do not send unnecessary personal or confidential data. Contact us to request correction or deletion; retention and processing are subject to applicable law.|Search products|No matching products|Email|Volume, tonnes|Country|Company|Name|Destination port or station|Desired delivery date|Quality requirements|Additional information|Harvest year|Price and currency|VAT|Goods location|Cleaning available|Rail loading available|Yes|No|No preference|Terms|Reference|Legal information|Route options are indicative, subject to feasibility and compliance.|No confirmed stock, assets, shipment history or contract is implied.|All products',
'Home|About us|Products|Grains|Pulses|Spices|Oilseeds|Vegetable oils|Export logistics|Packaging|Our presence|Global markets|Quality & compliance|For buyers|For suppliers|Request a quotation|Contacts|Privacy policy|Image credits',
'Grade 3 wheat|Grade 4 wheat|Feed wheat|Barley|Maize|Chickpeas|Peas|Red lentils|Green lentils|Whole coriander|Split coriander|Coriander for essential oil processing|Flaxseed|Other oilseeds on request|Refined sunflower oil|Unrefined sunflower oil|Bottled sunflower oil',
'Container shipments|Railway grain hopper shipments|Big bag / FIBC shipments|Bagged commodities|Bulk shipments|Covered railway wagons|Road transportation|Sea freight',
'India|Iran|Indonesia|Vietnam|United Arab Emirates|Saudi Arabia|Sri Lanka|Bangladesh|China|Uzbekistan|Kazakhstan|Türkiye',
'Simferopol|Krasnodar|Rostov-on-Don|Saint Petersburg',
'Sourcing|Quality testing|Cleaning|Preparation|Packing|Loading|Export clearance|International transport|Buyer',
'Protein|Gluten|Moisture|Test weight|Falling number|Foreign matter|Purity|Essential oil|Split seeds|Size grade|Uniformity|Damaged kernels|Acid value|Peroxide value',
'25 kg bags|50 kg bags|FIBC big bags|Palletized goods|Bulk cargo|5 L bottles|Custom packaging',
'Sampling|Laboratory analysis|Moisture and purity|Essential oil|Buyer specification|Independent inspection|Phytosanitary control|Fumigation if required|Loading inspection|Weighing|Container sealing',
'Commercial invoice|Packing list|Certificate of origin|Phytosanitary certificate|Certificate of analysis|Bill of lading|Railway consignment note|Inspection certificate|Fumigation certificate'],
'ru':[
'Аграрная продукция. Международные поставки.|Организация закупки, подготовки и экспортной логистики по требованиям международных покупателей.|Каталог продукции|Запросить предложение|Экспортная логистика|Каталог продукции|Способы поставки|Возможные маршруты поставки|Технические характеристики|Подтверждаются по каждой партии по согласованию|Упаковка|Транспорт|Условия поставки|Контроль качества|Отправить коммерческий запрос|Связаться с менеджером|От производителя до покупателя|Согласуем каждый этап поставки с учётом особенностей груза.|Международные рынки|География присутствия|Поставщикам|Связаться с нами|Политика конфиденциальности|Наличие, происхождение, качество и условия поставки определяются договором и применимыми торговыми ограничениями.|Экспортная документация|Инкотермс® 2020|Возможное происхождение|Подготовка|Выберите вариант|Отправить заявку|Обязательные поля|Заявка зарегистрирована. Номер:|Не удалось отправить. Повторите попытку или свяжитесь по телефону или WhatsApp.|Меню|Закрыть|Назад|Подробнее|Согласен на обработку данных для рассмотрения заявки.|Иллюстративные изображения, не подтверждающие наличие собственных объектов или выполненных поставок.|Подробнее|Статус|Телефон|WhatsApp|Спецификация или протокол (PDF, до 5 МБ)|Язык|Источник|Предлагайте сельхозпродукцию для закупки напрямую.|Укажите требования, объём и пункт назначения для индивидуального коммерческого предложения.|Переданные данные используются для ответа на запрос и обсуждения возможного договора. Не передавайте избыточные персональные и конфиденциальные сведения. Для исправления или удаления данных свяжитесь с нами; сроки хранения и обработка определяются применимым законодательством.|Поиск продукции|Ничего не найдено|Электронная почта|Объём, тонн|Страна|Компания|Имя|Порт или станция назначения|Желаемая дата поставки|Требования к качеству|Дополнительная информация|Год урожая|Цена и валюта|НДС|Местонахождение товара|Возможность очистки|Железнодорожная погрузка|Да|Нет|Не принципиально|Условия|Номер заявки|Правовая информация|Маршруты предварительные, зависят от технической возможности и правовых требований.|Не подразумевается подтверждённое наличие товара, собственных объектов, выполненных отгрузок или контрактов.|Вся продукция',
'Главная|О компании|Продукция|Зерновые|Бобовые|Специи|Масличные|Растительные масла|Экспортная логистика|Упаковка и фасовка|География присутствия|Международные рынки|Контроль качества|Покупателям|Поставщикам|Запрос предложения|Контакты|Политика конфиденциальности|Источники изображений',
'Пшеница 3 класса|Пшеница 4 класса|Фуражная пшеница|Ячмень|Кукуруза|Нут|Горох|Красная чечевица|Зелёная чечевица|Кориандр цельный|Кориандр колотый|Кориандр для эфиромасличной переработки|Лён|Другие масличные по запросу|Подсолнечное рафинированное масло|Подсолнечное нерафинированное масло|Фасованное подсолнечное масло',
'Контейнерные отгрузки|Железнодорожные зерновозы-хопперы|Поставки в биг-бэгах|Продукция в мешках|Отгрузка навалом|Крытые железнодорожные вагоны|Автомобильные перевозки|Морские перевозки',
'Индия|Иран|Индонезия|Вьетнам|ОАЭ|Саудовская Аравия|Шри-Ланка|Бангладеш|Китай|Узбекистан|Казахстан|Турция',
'Симферополь|Краснодар|Ростов-на-Дону|Санкт-Петербург',
'Закупка|Контроль качества|Очистка|Подготовка|Фасовка|Погрузка|Экспортное оформление|Международная перевозка|Покупатель',
'Протеин|Клейковина|Влажность|Натура|Число падения|Примеси|Чистота|Эфирное масло|Доля половинок|Калибр|Однородность|Повреждённые зёрна|Кислотное число|Перекисное число',
'Мешки 25 кг|Мешки 50 кг|Биг-бэги FIBC|Палеты|Навалом|Бутылки 5 л|Индивидуальная фасовка',
'Отбор проб|Лабораторный анализ|Влажность и чистота|Эфирное масло|Спецификация покупателя|Независимая инспекция|Фитосанитарный контроль|Фумигация при необходимости|Контроль загрузки|Взвешивание|Пломбирование контейнера',
'Коммерческий инвойс|Упаковочный лист|Сертификат происхождения|Фитосанитарный сертификат|Протокол анализа|Коносамент|Железнодорожная накладная|Инспекционный сертификат|Сертификат фумигации'],
'fa':[
'محصولات کشاورزی. تأمین جهانی.|تأمین، آماده‌سازی و لجستیک صادراتی محصولات کشاورزی مطابق نیاز خریداران بین‌المللی.|مشاهده محصولات|درخواست قیمت|لجستیک صادرات|فهرست محصولات|روش‌های ارسال|مسیرهای احتمالی تأمین|مشخصات فنی|برای هر محموله با توافق تأیید می‌شود|بسته‌بندی|حمل‌ونقل|شرایط تحویل|کیفیت و انطباق|ارسال درخواست تجاری|تماس با مدیر|از تولیدکننده تا خریدار|هر مرحله با توجه به محموله توافق می‌شود.|بازارهای جهانی|مناطق فعالیت|تأمین‌کنندگان|تماس با ما|سیاست حریم خصوصی|موجودی، منشأ، کیفیت و تحویل تابع قرارداد و محدودیت‌های تجاری است.|اسناد صادرات|اینکوترمز ۲۰۲۰|منشأ احتمالی|آماده‌سازی|انتخاب کنید|ارسال درخواست|فیلدهای الزامی|درخواست ثبت شد. شماره:|ارسال ناموفق بود. دوباره تلاش کنید یا تماس بگیرید.|منو|بستن|بازگشت|بیشتر|با پردازش داده‌ها برای بررسی درخواست موافقم.|تصاویر صرفاً نمایشی هستند و مالکیت یا ارسال واقعی را اثبات نمی‌کنند.|جزئیات|وضعیت|تلفن|واتساپ|پیوست مشخصات یا گزارش (PDF، حداکثر ۵ مگابایت)|زبان|منبع|محصولات کشاورزی خود را برای خرید پیشنهاد دهید.|برای دریافت پیشنهاد تجاری، مشخصات، مقدار و مقصد را ارسال کنید.|داده‌های ارسالی برای پاسخ به درخواست و بررسی قرارداد احتمالی استفاده می‌شوند. از ارسال داده‌های غیرضروری خودداری کنید. برای اصلاح یا حذف با ما تماس بگیرید.|جستجوی محصولات|محصولی یافت نشد|ایمیل|حجم به تن|کشور|شرکت|نام|بندر یا ایستگاه مقصد|تاریخ تحویل مورد نظر|الزامات کیفیت|اطلاعات تکمیلی|سال برداشت|قیمت و ارز|مالیات ارزش افزوده|محل کالا|امکان پاک‌سازی|بارگیری ریلی|بله|خیر|بدون ترجیح|شرایط|شماره درخواست|اطلاعات حقوقی|مسیرها پیشنهادی و مشروط به امکان اجرا و مقررات هستند.|هیچ موجودی، دارایی، قرارداد یا ارسال انجام‌شده‌ای تأیید نشده است.|همه محصولات',
'خانه|درباره ما|محصولات|غلات|حبوبات|ادویه‌جات|دانه‌های روغنی|روغن‌های گیاهی|لجستیک صادرات|بسته‌بندی|مناطق فعالیت|بازارهای جهانی|کیفیت و انطباق|خریداران|تأمین‌کنندگان|درخواست قیمت|تماس|حریم خصوصی|منابع تصاویر',
'گندم کلاس ۳|گندم کلاس ۴|گندم خوراک دام|جو|ذرت|نخود|نخود فرنگی|عدس قرمز|عدس سبز|تخم گشنیز کامل|تخم گشنیز شکسته|گشنیز برای استخراج اسانس|دانه کتان|دانه‌های روغنی دیگر|روغن آفتابگردان تصفیه‌شده|روغن آفتابگردان خام|روغن آفتابگردان بسته‌بندی‌شده',
'حمل کانتینری|حمل ریلی با واگن غله‌بر|حمل کیسه جامبو|محصولات کیسه‌ای|حمل فله|واگن مسقف|حمل جاده‌ای|حمل دریایی',
'هند|ایران|اندونزی|ویتنام|امارات متحده عربی|عربستان سعودی|سریلانکا|بنگلادش|چین|ازبکستان|قزاقستان|ترکیه',
'سیمفروپل|کراسنودار|روستوف-نا-دونو|سن پترزبورگ',
'خرید|کنترل کیفیت|پاک‌سازی|آماده‌سازی|بسته‌بندی|بارگیری|تشریفات صادرات|حمل بین‌المللی|خریدار',
'پروتئین|گلوتن|رطوبت|وزن حجمی|عدد سقوط|ناخالصی|خلوص|اسانس|دانه شکسته|اندازه|یکنواختی|دانه آسیب‌دیده|عدد اسیدی|عدد پراکسید',
'کیسه ۲۵ کیلوگرم|کیسه ۵۰ کیلوگرم|کیسه جامبو|پالت|فله|بطری ۵ لیتری|بسته‌بندی سفارشی',
'نمونه‌برداری|آزمایشگاه|رطوبت و خلوص|اسانس|مشخصات خریدار|بازرسی مستقل|کنترل بهداشت گیاهی|ضدعفونی در صورت نیاز|بازرسی بارگیری|توزین|پلمب کانتینر',
'فاکتور تجاری|فهرست بسته‌بندی|گواهی مبدأ|گواهی بهداشت گیاهی|گواهی آنالیز|بارنامه دریایی|بارنامه ریلی|گواهی بازرسی|گواهی ضدعفونی'],
'hi':[
'कृषि उत्पाद। वैश्विक आपूर्ति।|अंतरराष्ट्रीय खरीदारों की आवश्यकताओं के अनुसार कृषि उत्पादों की खरीद, तैयारी और निर्यात लॉजिस्टिक्स।|उत्पाद देखें|मूल्य प्रस्ताव माँगें|निर्यात लॉजिस्टिक्स|उत्पाद सूची|आपूर्ति विकल्प|संभावित आपूर्ति मार्ग|तकनीकी विनिर्देश|हर खेप के लिए सहमति से पुष्टि|पैकेजिंग|परिवहन|डिलीवरी शर्तें|गुणवत्ता और अनुपालन|व्यावसायिक अनुरोध भेजें|प्रबंधक से संपर्क करें|उत्पादक से खरीदार तक|हर चरण माल की जरूरतों के अनुसार तय होता है।|वैश्विक बाजार|हमारी उपस्थिति|आपूर्तिकर्ताओं के लिए|संपर्क करें|गोपनीयता नीति|उपलब्धता, उत्पत्ति, गुणवत्ता और डिलीवरी अनुबंध तथा व्यापार नियमों के अधीन हैं।|निर्यात दस्तावेज़|इन्कोटर्म्स® 2020|संभावित उत्पत्ति|तैयारी|विकल्प चुनें|अनुरोध भेजें|अनिवार्य फ़ील्ड|अनुरोध दर्ज हुआ। नंबर:|भेजना संभव नहीं हुआ। फिर प्रयास करें या संपर्क करें।|मेनू|बंद करें|वापस|अधिक पढ़ें|अनुरोध के लिए मेरे डेटा के प्रसंस्करण पर सहमति है।|चित्र उदाहरण हैं, कंपनी के स्वामित्व या संपन्न आपूर्ति का प्रमाण नहीं।|विवरण|स्थिति|फ़ोन|WhatsApp|विनिर्देश या रिपोर्ट संलग्न करें (PDF, अधिकतम 5 MB)|भाषा|स्रोत|खरीद के लिए अपना कृषि उत्पाद प्रस्तावित करें।|व्यावसायिक प्रस्ताव के लिए गुणवत्ता, मात्रा और गंतव्य बताएं।|दिए गए डेटा का उपयोग आपके अनुरोध और संभावित अनुबंध के लिए किया जाता है। अनावश्यक व्यक्तिगत जानकारी न भेजें। संशोधन या हटाने के लिए संपर्क करें।|उत्पाद खोजें|कोई उत्पाद नहीं मिला|ईमेल|मात्रा, टन|देश|कंपनी|नाम|गंतव्य बंदरगाह या स्टेशन|वांछित डिलीवरी तिथि|गुणवत्ता आवश्यकताएँ|अतिरिक्त जानकारी|फसल वर्ष|मूल्य और मुद्रा|वैट|माल का स्थान|सफाई उपलब्ध|रेल लोडिंग उपलब्ध|हाँ|नहीं|कोई वरीयता नहीं|शर्तें|संदर्भ संख्या|कानूनी जानकारी|मार्ग केवल संभावित हैं और व्यवहार्यता व अनुपालन पर निर्भर हैं।|स्टॉक, साधन, अनुबंध या पूरी हुई आपूर्ति का दावा नहीं है।|सभी उत्पाद',
'मुख्य पृष्ठ|हमारे बारे में|उत्पाद|अनाज|दालें|मसाले|तिलहन|वनस्पति तेल|निर्यात लॉजिस्टिक्स|पैकेजिंग|हमारी उपस्थिति|वैश्विक बाजार|गुणवत्ता और अनुपालन|खरीदारों के लिए|आपूर्तिकर्ताओं के लिए|मूल्य प्रस्ताव|संपर्क|गोपनीयता नीति|चित्र स्रोत',
'श्रेणी 3 गेहूँ|श्रेणी 4 गेहूँ|चारा गेहूँ|जौ|मक्का|चना|मटर|लाल मसूर|हरी मसूर|साबुत धनिया|टूटा धनिया|आवश्यक तेल के लिए धनिया|अलसी|अन्य तिलहन|परिष्कृत सूरजमुखी तेल|अपरिष्कृत सूरजमुखी तेल|बोतलबंद सूरजमुखी तेल',
'कंटेनर शिपमेंट|रेल अनाज हॉपर शिपमेंट|बिग बैग / FIBC|बोरों में उत्पाद|थोक शिपमेंट|कवर्ड रेलवे वैगन|सड़क परिवहन|समुद्री माल परिवहन',
'भारत|ईरान|इंडोनेशिया|वियतनाम|संयुक्त अरब अमीरात|सऊदी अरब|श्रीलंका|बांग्लादेश|चीन|उज़्बेकिस्तान|कज़ाखस्तान|तुर्किये',
'सिम्फ़रोपोल|क्रास्नोडार|रोस्तोव-ऑन-डॉन|सेंट पीटर्सबर्ग',
'खरीद|गुणवत्ता जाँच|सफाई|तैयारी|पैकिंग|लोडिंग|निर्यात मंजूरी|अंतरराष्ट्रीय परिवहन|खरीदार',
'प्रोटीन|ग्लूटेन|नमी|टेस्ट वज़न|फॉलिंग नंबर|अशुद्धियाँ|शुद्धता|आवश्यक तेल|टूटे दाने|आकार वर्ग|एकरूपता|क्षतिग्रस्त दाने|अम्ल मान|पेरॉक्साइड मान',
'25 किलो बोरे|50 किलो बोरे|FIBC बिग बैग|पैलेट|थोक|5 लीटर बोतल|विशेष पैकेजिंग',
'नमूना लेना|प्रयोगशाला विश्लेषण|नमी और शुद्धता|आवश्यक तेल|खरीदार विनिर्देश|स्वतंत्र निरीक्षण|पादप स्वच्छता नियंत्रण|आवश्यकता पर धूमन|लोडिंग निरीक्षण|तौल|कंटेनर सील',
'व्यावसायिक चालान|पैकिंग सूची|उत्पत्ति प्रमाणपत्र|पादप स्वच्छता प्रमाणपत्र|विश्लेषण प्रमाणपत्र|समुद्री बिल ऑफ लेडिंग|रेल माल पत्र|निरीक्षण प्रमाणपत्र|धूमन प्रमाणपत्र'],
'id':[
'Komoditas Pertanian. Pasokan Global.|Pengadaan, penyiapan, dan logistik ekspor komoditas pertanian sesuai kebutuhan pembeli internasional.|Jelajahi produk|Minta penawaran|Logistik ekspor|Katalog produk|Solusi pengiriman|Rute pasokan potensial|Spesifikasi teknis|Dikonfirmasi per lot sesuai kesepakatan|Kemasan|Transportasi|Ketentuan pengiriman|Mutu dan kepatuhan|Kirim permintaan komersial|Hubungi manajer|Dari produsen ke pembeli|Setiap tahap disepakati sesuai kebutuhan muatan.|Pasar global|Wilayah kegiatan|Untuk pemasok|Hubungi kami|Kebijakan privasi|Ketersediaan, asal, mutu, dan pengiriman tunduk pada kontrak serta pembatasan perdagangan.|Dokumen ekspor|Incoterms® 2020|Kemungkinan asal|Penyiapan|Pilih opsi|Kirim permintaan|Kolom wajib|Permintaan terdaftar. Nomor:|Pengiriman gagal. Coba kembali atau hubungi kami.|Menu|Tutup|Kembali|Selengkapnya|Saya menyetujui pemrosesan data untuk permintaan ini.|Gambar ilustratif, bukan bukti kepemilikan aset atau pengiriman aktual.|Rincian|Status|Telepon|WhatsApp|Lampirkan spesifikasi atau laporan (PDF, maks. 5 MB)|Bahasa|Sumber|Tawarkan komoditas pertanian yang tersedia untuk pembelian.|Kirim spesifikasi, volume, dan tujuan untuk penawaran komersial.|Data yang dikirim digunakan untuk menjawab pertanyaan dan membahas potensi kontrak. Jangan kirim data pribadi yang tidak diperlukan. Hubungi kami untuk koreksi atau penghapusan.|Cari produk|Produk tidak ditemukan|Email|Volume, ton|Negara|Perusahaan|Nama|Pelabuhan atau stasiun tujuan|Tanggal pengiriman yang diinginkan|Persyaratan mutu|Informasi tambahan|Tahun panen|Harga dan mata uang|PPN|Lokasi barang|Pembersihan tersedia|Pemuatan ke gerbong tersedia|Ya|Tidak|Tidak ada preferensi|Syarat|Nomor referensi|Informasi hukum|Rute bersifat indikatif, tergantung kelayakan dan kepatuhan.|Tidak ada klaim stok, kepemilikan aset, kontrak atau pengiriman aktual.|Semua produk',
'Beranda|Tentang kami|Produk|Serealia|Kacang-kacangan|Rempah|Biji penghasil minyak|Minyak nabati|Logistik ekspor|Kemasan|Wilayah kegiatan|Pasar global|Mutu dan kepatuhan|Untuk pembeli|Untuk pemasok|Minta penawaran|Kontak|Kebijakan privasi|Kredit gambar',
'Gandum kelas 3|Gandum kelas 4|Gandum pakan|Jelai|Jagung|Kacang arab|Kacang polong|Lentil merah|Lentil hijau|Ketumbar utuh|Ketumbar pecah|Ketumbar untuk minyak atsiri|Biji rami|Biji minyak lainnya|Minyak bunga matahari rafinasi|Minyak bunga matahari tanpa rafinasi|Minyak bunga matahari kemasan',
'Pengiriman kontainer|Gerbong hopper biji-bijian|Pengiriman big bag / FIBC|Komoditas dalam karung|Pengiriman curah|Gerbong kereta tertutup|Transportasi jalan|Angkutan laut',
'India|Iran|Indonesia|Vietnam|Uni Emirat Arab|Arab Saudi|Sri Lanka|Bangladesh|Tiongkok|Uzbekistan|Kazakhstan|Turki',
'Simferopol|Krasnodar|Rostov-on-Don|Sankt Peterburg',
'Pengadaan|Uji mutu|Pembersihan|Penyiapan|Pengemasan|Pemuatan|Dokumen ekspor|Transportasi internasional|Pembeli',
'Protein|Gluten|Kadar air|Bobot uji|Falling number|Pengotor|Kemurnian|Minyak atsiri|Biji pecah|Ukuran|Keseragaman|Biji rusak|Bilangan asam|Bilangan peroksida',
'Karung 25 kg|Karung 50 kg|Big bag FIBC|Barang berpallet|Curah|Botol 5 L|Kemasan khusus',
'Pengambilan sampel|Analisis laboratorium|Kadar air dan kemurnian|Minyak atsiri|Spesifikasi pembeli|Inspeksi independen|Karantina tumbuhan|Fumigasi bila perlu|Inspeksi pemuatan|Penimbangan|Segel kontainer',
'Faktur komersial|Daftar kemasan|Sertifikat asal|Sertifikat fitosanitari|Sertifikat analisis|Konosemen|Surat muatan kereta|Sertifikat inspeksi|Sertifikat fumigasi'],
'vi':[
'Nông sản. Nguồn cung toàn cầu.|Thu mua, chuẩn bị và tổ chức logistics xuất khẩu nông sản theo yêu cầu của khách hàng quốc tế.|Khám phá sản phẩm|Yêu cầu báo giá|Logistics xuất khẩu|Danh mục sản phẩm|Phương án vận chuyển|Tuyến cung ứng tiềm năng|Thông số kỹ thuật|Xác nhận theo từng lô hàng và thỏa thuận|Đóng gói|Vận tải|Điều kiện giao hàng|Chất lượng và tuân thủ|Gửi yêu cầu thương mại|Liên hệ quản lý|Từ nhà sản xuất đến người mua|Các công đoạn được thỏa thuận theo yêu cầu lô hàng.|Thị trường toàn cầu|Khu vực hoạt động|Dành cho nhà cung cấp|Liên hệ|Chính sách bảo mật|Nguồn hàng, xuất xứ, chất lượng và giao hàng phụ thuộc hợp đồng và quy định thương mại.|Chứng từ xuất khẩu|Incoterms® 2020|Xuất xứ có thể|Chuẩn bị|Chọn phương án|Gửi yêu cầu|Trường bắt buộc|Đã ghi nhận yêu cầu. Mã:|Không thể gửi. Vui lòng thử lại hoặc liên hệ.|Menu|Đóng|Quay lại|Xem thêm|Tôi đồng ý xử lý dữ liệu để giải quyết yêu cầu này.|Hình ảnh minh họa, không xác nhận quyền sở hữu hay các chuyến hàng thực tế.|Chi tiết|Trạng thái|Điện thoại|WhatsApp|Đính kèm thông số hoặc báo cáo (PDF, tối đa 5 MB)|Ngôn ngữ|Nguồn|Đề xuất nông sản có sẵn để chúng tôi thu mua.|Gửi thông số, số lượng và điểm đến để nhận báo giá.|Dữ liệu gửi được sử dụng để phản hồi yêu cầu và thảo luận hợp đồng tiềm năng. Không gửi thông tin cá nhân không cần thiết. Liên hệ để sửa hoặc xóa.|Tìm sản phẩm|Không tìm thấy sản phẩm|Email|Khối lượng, tấn|Quốc gia|Công ty|Tên|Cảng hoặc ga đến|Ngày giao mong muốn|Yêu cầu chất lượng|Thông tin bổ sung|Năm thu hoạch|Giá và tiền tệ|Thuế GTGT|Vị trí hàng hóa|Có làm sạch|Có xếp hàng đường sắt|Có|Không|Không yêu cầu|Điều kiện|Mã yêu cầu|Thông tin pháp lý|Tuyến đường tham khảo, tùy khả năng và tuân thủ.|Không khẳng định có tồn kho, tài sản, hợp đồng hay chuyến hàng đã hoàn thành.|Tất cả sản phẩm',
'Trang chủ|Giới thiệu|Sản phẩm|Ngũ cốc|Đậu|Gia vị|Hạt có dầu|Dầu thực vật|Logistics xuất khẩu|Bao bì|Khu vực hoạt động|Thị trường toàn cầu|Chất lượng và tuân thủ|Dành cho người mua|Dành cho nhà cung cấp|Yêu cầu báo giá|Liên hệ|Chính sách bảo mật|Nguồn hình ảnh',
'Lúa mì loại 3|Lúa mì loại 4|Lúa mì thức ăn chăn nuôi|Lúa mạch|Ngô|Đậu gà|Đậu Hà Lan|Đậu lăng đỏ|Đậu lăng xanh|Hạt rau mùi nguyên|Hạt rau mùi vỡ|Hạt rau mùi dùng chiết tinh dầu|Hạt lanh|Hạt có dầu khác|Dầu hướng dương tinh luyện|Dầu hướng dương chưa tinh luyện|Dầu hướng dương đóng chai',
'Vận chuyển container|Toa phễu chở ngũ cốc|Vận chuyển bao jumbo FIBC|Hàng đóng bao|Vận chuyển hàng rời|Toa xe đường sắt có mái|Vận tải đường bộ|Vận tải biển',
'Ấn Độ|Iran|Indonesia|Việt Nam|Các Tiểu vương quốc Ả Rập Thống nhất|Ả Rập Xê Út|Sri Lanka|Bangladesh|Trung Quốc|Uzbekistan|Kazakhstan|Thổ Nhĩ Kỳ',
'Simferopol|Krasnodar|Rostov-on-Don|Saint Petersburg',
'Thu mua|Kiểm tra chất lượng|Làm sạch|Chuẩn bị|Đóng gói|Xếp hàng|Thủ tục xuất khẩu|Vận tải quốc tế|Người mua',
'Protein|Gluten|Độ ẩm|Khối lượng thể tích|Chỉ số rơi|Tạp chất|Độ tinh khiết|Tinh dầu|Hạt vỡ|Cỡ hạt|Độ đồng đều|Hạt hư hỏng|Chỉ số axit|Chỉ số peroxide',
'Bao 25 kg|Bao 50 kg|Bao jumbo FIBC|Pallet|Hàng rời|Chai 5 L|Đóng gói theo yêu cầu',
'Lấy mẫu|Phân tích phòng thí nghiệm|Độ ẩm và độ tinh khiết|Tinh dầu|Thông số người mua|Giám định độc lập|Kiểm dịch thực vật|Hun trùng khi cần|Kiểm tra xếp hàng|Cân hàng|Niêm phong container',
'Hóa đơn thương mại|Phiếu đóng gói|Giấy chứng nhận xuất xứ|Giấy kiểm dịch thực vật|Chứng nhận phân tích|Vận đơn đường biển|Vận đơn đường sắt|Chứng nhận giám định|Chứng nhận hun trùng'],
'ar':[
'سلع زراعية. توريد عالمي.|تنظيم شراء وتجهيز ولوجستيات تصدير المنتجات الزراعية وفق متطلبات المشترين الدوليين.|استكشف المنتجات|اطلب عرض سعر|لوجستيات التصدير|كتالوج المنتجات|حلول الشحن|مسارات التوريد المحتملة|المواصفات الفنية|تؤكد لكل شحنة بالاتفاق|التعبئة|النقل|شروط التسليم|الجودة والامتثال|أرسل طلباً تجارياً|تواصل مع المدير|من المنتج إلى المشتري|تنسيق كل مرحلة بحسب متطلبات الشحنة.|الأسواق العالمية|مناطق النشاط|للموردين|اتصل بنا|سياسة الخصوصية|التوافر والمنشأ والجودة والتسليم تخضع للعقد والقيود التجارية المطبقة.|وثائق التصدير|إنكوترمز ٢٠٢٠|المنشأ المحتمل|التجهيز|اختر خياراً|إرسال الطلب|الحقول الإلزامية|تم تسجيل الطلب. الرقم:|تعذر الإرسال. حاول مرة أخرى أو اتصل بنا.|القائمة|إغلاق|رجوع|المزيد|أوافق على معالجة بياناتي لهذا الطلب.|صور توضيحية وليست إثباتاً لملكية أصول أو شحنات منفذة.|التفاصيل|الحالة|الهاتف|واتساب|إرفاق المواصفات أو التقرير (PDF، حتى ٥ ميغابايت)|اللغة|المصدر|قدم المنتجات الزراعية المتاحة للشراء.|أرسل المواصفات والكمية والوجهة للحصول على عرض تجاري.|تستخدم البيانات المرسلة للرد على الطلب ومناقشة عقد محتمل. لا ترسل بيانات شخصية غير ضرورية. تواصل معنا لتصحيحها أو حذفها.|البحث عن المنتجات|لا توجد منتجات مطابقة|البريد الإلكتروني|الكمية بالطن|الدولة|الشركة|الاسم|ميناء أو محطة الوجهة|تاريخ التسليم المطلوب|متطلبات الجودة|معلومات إضافية|سنة الحصاد|السعر والعملة|ضريبة القيمة المضافة|موقع البضاعة|إمكانية التنظيف|تحميل بالسكك الحديدية|نعم|لا|لا تفضيل|الشروط|رقم الطلب|معلومات قانونية|المسارات إرشادية ورهناً بالإمكان والامتثال.|لا دلالة على مخزون أو أصول أو عقود أو شحنات مؤكدة.|جميع المنتجات',
'الرئيسية|من نحن|المنتجات|الحبوب|البقوليات|التوابل|البذور الزيتية|الزيوت النباتية|لوجستيات التصدير|التعبئة والتغليف|مناطق النشاط|الأسواق العالمية|الجودة والامتثال|للمشترين|للموردين|طلب عرض سعر|جهات الاتصال|سياسة الخصوصية|مصادر الصور',
'قمح الفئة الثالثة|قمح الفئة الرابعة|قمح علفي|شعير|ذرة|حمص|بازلاء|عدس أحمر|عدس أخضر|كزبرة كاملة|كزبرة مجروشة|كزبرة لاستخلاص الزيت العطري|بذور الكتان|بذور زيتية أخرى|زيت دوار الشمس مكرر|زيت دوار الشمس غير مكرر|زيت دوار الشمس معبأ',
'شحن الحاويات|شحن الحبوب بعربات القادوس|شحن الأكياس الكبيرة|سلع معبأة في أكياس|شحن سائب|عربات سكك حديدية مغطاة|نقل بري|شحن بحري',
'الهند|إيران|إندونيسيا|فيتنام|الإمارات العربية المتحدة|السعودية|سريلانكا|بنغلاديش|الصين|أوزبكستان|كازاخستان|تركيا',
'سيمفروبول|كراسنودار|روستوف على الدون|سانت بطرسبرغ',
'الشراء|فحص الجودة|التنظيف|التجهيز|التعبئة|التحميل|التخليص للتصدير|النقل الدولي|المشتري',
'البروتين|الغلوتين|الرطوبة|الوزن النوعي|رقم السقوط|الشوائب|النقاء|الزيت العطري|الحبوب المكسورة|الحجم|التجانس|الحبوب التالفة|الرقم الحمضي|رقم البيروكسيد',
'أكياس ٢٥ كغ|أكياس ٥٠ كغ|أكياس كبيرة FIBC|منصات نقالة|سائب|عبوات ٥ لتر|تعبئة حسب الطلب',
'أخذ العينات|التحليل المخبري|الرطوبة والنقاء|الزيت العطري|مواصفات المشتري|تفتيش مستقل|رقابة الصحة النباتية|التبخير عند الحاجة|فحص التحميل|الوزن|ختم الحاويات',
'فاتورة تجارية|قائمة التعبئة|شهادة المنشأ|شهادة الصحة النباتية|شهادة التحليل|بوليصة الشحن البحري|بوليصة السكك الحديدية|شهادة التفتيش|شهادة التبخير']
}
# R005 copy contract: commercial enquiries, not inventory or transport promises.
# Keep the route/SKU identifiers unchanged (60 pages x 7 locales).
R005={
'en':{
'presence':'Sourcing regions','commercial_brand':'OOO “TK Grupp” (ООО «ТК Групп») — TK GROUP is the corporate brand; EXPORT identifies its export business.',
'route_to':'to','commercial_origin_note':'These are sourcing and coordination regions, not a list of owned offices, warehouses or terminals. Lot origin, trade restrictions, export eligibility, and the buyer’s import requirements are checked before quotation and contract.',
'gondola_note':'Open-top gondola wagons with securely stowed FIBC (big bags) may be considered only after the carrier, loading method, cargo protection and receiving terminal confirm suitability. No booking or loading capacity is guaranteed.',
'market_other_note':'Other destinations can be assessed on request. A potential market does not represent a completed shipment, an existing customer or a confirmed service.',
'form_privacy_note':'A request is an enquiry, not a binding order or a reservation of stock. We will use the submitted contact details to discuss the requirements. Do not attach unnecessary personal or confidential documents.',
'other_oilseeds':'Mustard seed and other oilseeds on request','transport_container':'20DC / 40HC dry containers, bagged, FIBC or palletized cargo; transloading, stuffing, weighing and sealing by agreement.',
'transport_multimodal':'Road, rail and sea legs may be combined when the proposed route, border and terminal operations are confirmed.',
'product_lines':[
'Wheat for food or milling enquiries; grade, protein, gluten, test weight and falling number require lot-specific confirmation.',
'Wheat for milling or processing enquiries; grade, protein, gluten and test weight confirmed per lot and buyer requirements.',
'Wheat intended for animal feed, with agreed moisture, test weight and impurity limits; suitability is assessed separately from milling grade.',
'Barley for feed or processing, with moisture, test weight, admixture and damaged-grain levels agreed per lot.',
'Maize for food processing or animal feed; moisture, impurities, damaged kernels and relevant food/feed safety criteria require confirmation.',
'Whole chickpeas for food processing or packing; size grade, purity and moisture agreed to the buyer’s specification.',
'Dry peas for processing or packing; whole/split proportions, purity and moisture to be agreed.',
'Red lentils for processing and packing; colour, size grade, moisture and broken-seed tolerance confirmed per lot.',
'Green lentils for processing and packing; size, uniformity, moisture and purity confirmed per lot.',
'Whole coriander seed for spice or processing enquiries. Confirm purity, moisture, volatile oil content and split-seed share.',
'Split coriander seed for processing enquiries; confirm proportion of halves, purity, moisture and volatile oil content.',
'Coriander for essential-oil extraction; confirm oil yield and test method on a representative sample, not by visual grading.',
'Flaxseed for agreed food or industrial uses; confirm purity, moisture and applicable use-specific requirements.',
'Mustard seed and other oilseed enquiries are assessed individually. Please specify the exact crop, intended use, quality and volume.',
'Refined sunflower oil for food enquiries. Confirm refining specification, acid and peroxide values, packaging and lab documentation.',
'Unrefined sunflower oil for agreed processing or edible uses; confirm specification, origin and shipping requirements.',
'Bottled sunflower oil, including 5 L refined oil by agreement; confirm bottle material, case configuration and palletization.'
]},
'ru':{
'presence':'Регионы закупочной деятельности','commercial_brand':'ООО «ТК Групп» — корпоративный бренд TK GROUP; EXPORT обозначает экспортное направление компании.',
'route_to':'в','commercial_origin_note':'Это регионы закупочной деятельности и координации, а не перечень собственных офисов, складов или терминалов. До коммерческого предложения и договора проверяются происхождение конкретной партии, торговые ограничения, допустимость экспорта и требования к импорту.',
'gondola_note':'Полувагоны с надёжно закреплёнными МКР (биг-бэгами) рассматриваются только после подтверждения перевозчиком пригодности вагона, способа погрузки, защиты груза и возможности приёма терминалом. Наличие вагонов и погрузочная ёмкость не гарантируются.',
'market_other_note':'Другие страны рассматриваются по запросу. Целевой рынок не означает выполненную отгрузку, действующего покупателя или подтверждённый сервис.',
'form_privacy_note':'Запрос не является заказом или резервированием товара. Переданные контакты используются для обсуждения требований. Не прикладывайте избыточные персональные или конфиденциальные документы.',
'other_oilseeds':'Горчица и другие масличные по запросу','transport_container':'Сухие контейнеры 20DC / 40HC, мешки, МКР или палеты; перетарка, загрузка, взвешивание и пломбирование по согласованию.',
'transport_multimodal':'Автомобильные, железнодорожные и морские плечи могут сочетаться после подтверждения маршрута, пограничных и терминальных операций.',
'product_lines':[
'Пшеница для пищевой и мукомольной переработки; по партии подтверждаются класс, протеин, клейковина, натура и число падения.',
'Пшеница для мукомольной или иной переработки; класс, протеин, клейковина и натура подтверждаются по партии и требованиям покупателя.',
'Пшеница кормового назначения; согласуются влажность, натура и содержание примесей. Пригодность определяется отдельно от мукомольного класса.',
'Ячмень для кормового использования или переработки; по партии согласуются влажность, натура, примеси и доля повреждённых зёрен.',
'Кукуруза для пищевой переработки или кормового использования; подтверждаются влажность, примеси, повреждения и применимые параметры безопасности.',
'Цельный нут для пищевой переработки и фасовки; согласуются калибр, чистота и влажность.',
'Сухой горох для переработки и фасовки; согласуются доля целых и колотых семян, чистота и влажность.',
'Красная чечевица для переработки и фасовки; по партии подтверждаются цвет, калибр, влажность и допуск дроблёных семян.',
'Зелёная чечевица для переработки и фасовки; согласуются калибр, однородность, влажность и чистота.',
'Цельные семена кориандра для специй и переработки; подтверждаются чистота, влажность, содержание эфирного масла и доля половинок.',
'Колотый кориандр для переработки; согласуются доля половинок, чистота, влажность и содержание эфирного масла.',
'Кориандр для получения эфирного масла; выход масла и метод анализа подтверждаются по представительной пробе, а не визуальной оценкой.',
'Лён масличный для согласованного пищевого или промышленного использования; подтверждаются чистота, влажность и требования конкретного применения.',
'Горчица и другие масличные рассматриваются индивидуально. Укажите культуру, назначение, требования к качеству и объём.',
'Рафинированное подсолнечное масло для пищевых целей; согласуются параметры рафинации, кислотное и перекисное числа, тара и лабораторные документы.',
'Нерафинированное подсолнечное масло для согласованной переработки или пищевого использования; подтверждаются спецификация, происхождение и требования перевозки.',
'Фасованное подсолнечное масло, в том числе рафинированное в бутылках 5 л по согласованию; уточняются материал тары, конфигурация коробов и палетизация.'
]},
'fa':{
'presence':'مناطق تأمین کالا','commercial_brand':'شرکت با مسئولیت محدود «ТК Групп»؛ نام تجاری اصلی TK GROUP است و EXPORT حوزه فعالیت صادراتی شرکت را نشان می‌دهد.',
'route_to':'به','commercial_origin_note':'این نقاط مناطق تأمین و هماهنگی هستند، نه فهرست دفاتر، انبارها یا پایانه‌های ملکی. پیش از پیشنهاد قیمت و قرارداد، منشأ محموله، محدودیت‌های تجاری، امکان صادرات و شرایط واردات خریدار بررسی می‌شود.',
'gondola_note':'واگن روباز با کیسه‌های بزرگ FIBC مهارشده تنها پس از تأیید نوع واگن، روش بارگیری، حفاظت کالا و امکان پذیرش در پایانه مقصد قابل بررسی است. رزرو و ظرفیت بارگیری تضمین نمی‌شود.',
'market_other_note':'مقاصد دیگر بنا به درخواست بررسی می‌شوند. بازار هدف به معنای ارسال انجام‌شده، خریدار موجود یا سرویس تأییدشده نیست.',
'form_privacy_note':'درخواست، سفارش قطعی یا رزرو موجودی نیست. برای بررسی نیازها از اطلاعات تماس ارسالی استفاده می‌شود. مدارک شخصی یا محرمانه غیرضروری پیوست نکنید.',
'other_oilseeds':'دانه خردل و سایر دانه‌های روغنی بنا به درخواست','transport_container':'کانتینر خشک 20DC / 40HC، کیسه، جامبو بگ یا پالت؛ انتقال بار، بارگیری، توزین و پلمب طبق توافق.',
'transport_multimodal':'حمل جاده‌ای، ریلی و دریایی پس از تأیید مسیر و عملیات مرزی و پایانه‌ای می‌تواند ترکیب شود.',
'product_lines':[
'گندم برای مصرف غذایی یا آسیاب؛ کلاس، پروتئین، گلوتن، وزن حجمی و عدد سقوط برای هر محموله تأیید می‌شود.',
'گندم برای آسیاب یا فرآوری؛ کلاس، پروتئین، گلوتن و وزن حجمی طبق نیاز خریدار تأیید می‌شود.',
'گندم خوراک دام؛ رطوبت، وزن حجمی و ناخالصی با توافق تعیین می‌شود.',
'جو برای خوراک دام یا فرآوری؛ رطوبت، وزن حجمی، ناخالصی و دانه آسیب‌دیده بررسی می‌شود.',
'ذرت برای فرآوری غذایی یا خوراک دام؛ رطوبت، ناخالصی و معیارهای ایمنی تأیید می‌شود.',
'نخود کامل برای فرآوری یا بسته‌بندی؛ اندازه، خلوص و رطوبت طبق مشخصات خریدار.',
'نخود فرنگی خشک برای فرآوری؛ نسبت دانه کامل و شکسته، خلوص و رطوبت توافق می‌شود.',
'عدس قرمز برای فرآوری؛ رنگ، اندازه، رطوبت و دانه شکسته بررسی می‌شود.',
'عدس سبز برای فرآوری؛ اندازه، یکنواختی، رطوبت و خلوص تأیید می‌شود.',
'دانه کامل گشنیز برای ادویه و فرآوری؛ خلوص، رطوبت، اسانس و نسبت دانه شکسته بررسی می‌شود.',
'گشنیز شکسته برای فرآوری؛ نسبت شکسته، خلوص، رطوبت و اسانس توافق می‌شود.',
'گشنیز برای استخراج اسانس؛ بازده اسانس و روش آزمون روی نمونه نماینده محموله تأیید می‌شود.',
'دانه کتان برای کاربرد غذایی یا صنعتی توافق‌شده؛ خلوص، رطوبت و الزامات کاربرد تأیید می‌شود.',
'خردل و سایر دانه‌های روغنی جداگانه بررسی می‌شوند؛ نوع دقیق محصول، کاربرد، کیفیت و مقدار را مشخص کنید.',
'روغن آفتابگردان تصفیه‌شده برای مصرف غذایی؛ مشخصات تصفیه، عدد اسیدی و پراکسید، بسته‌بندی و مدارک آزمایشگاهی توافق می‌شود.',
'روغن آفتابگردان تصفیه‌نشده برای کاربرد توافق‌شده؛ مشخصات، منشأ و شرایط حمل تأیید می‌شود.',
'روغن آفتابگردان بسته‌بندی‌شده، از جمله روغن تصفیه‌شده در بطری ۵ لیتری طبق توافق؛ نوع ظرف، کارتن و پالت مشخص می‌شود.'
]},
'hi':{
'presence':'खरीद के क्षेत्र','commercial_brand':'रूसी कानूनी इकाई ООО «ТК Групп» का मुख्य ब्रांड TK GROUP है; EXPORT कंपनी की निर्यात गतिविधि को दर्शाता है।',
'route_to':'से','commercial_origin_note':'ये खरीद और समन्वय के क्षेत्र हैं, स्वामित्व वाले कार्यालयों, गोदामों या टर्मिनलों की सूची नहीं। प्रस्ताव और अनुबंध से पहले खेप का मूल, व्यापार प्रतिबंध, निर्यात की पात्रता और खरीदार की आयात शर्तें जाँची जाती हैं।',
'gondola_note':'सुरक्षित ढंग से रखे FIBC बिग बैग के लिए खुले माल वैगन तभी विचाराधीन हैं जब वैगन, लोडिंग, माल की सुरक्षा और प्राप्ति टर्मिनल की उपयुक्तता की पुष्टि हो। बुकिंग या लोडिंग क्षमता की गारंटी नहीं है।',
'market_other_note':'अन्य गंतव्यों पर अनुरोध के अनुसार विचार होगा। संभावित बाजार पहले हुई आपूर्ति, मौजूदा ग्राहक या पुष्टि की गई सेवा का प्रमाण नहीं है।',
'form_privacy_note':'यह पूछताछ है, पक्का ऑर्डर या स्टॉक आरक्षण नहीं। आवश्यकताओं पर बातचीत के लिए दिए गए संपर्क उपयोग किए जाएंगे। अनावश्यक व्यक्तिगत या गोपनीय दस्तावेज़ न जोड़ें।',
'other_oilseeds':'सरसों और अन्य तिलहन अनुरोध पर','transport_container':'20DC / 40HC सूखे कंटेनर, बोरे, FIBC या पैलेट; माल का स्थानांतरण, लोडिंग, तौल और सीलिंग सहमति से।',
'transport_multimodal':'मार्ग, सीमा और टर्मिनल की पुष्टि होने पर सड़क, रेल और समुद्री परिवहन को जोड़ा जा सकता है।',
'product_lines':[
'खाद्य या पिसाई के लिए गेहूँ; श्रेणी, प्रोटीन, ग्लूटेन, टेस्ट वज़न और फॉलिंग नंबर हर खेप में पुष्टि किए जाते हैं।',
'पिसाई या प्रसंस्करण के लिए गेहूँ; श्रेणी और गुणवत्ता खरीदार की जरूरत और खेप के अनुसार तय होती है।',
'पशु आहार के लिए गेहूँ; नमी, टेस्ट वज़न और अशुद्धियाँ तय की जाती हैं।',
'आहार या प्रसंस्करण के लिए जौ; नमी, टेस्ट वज़न, अशुद्धियाँ और क्षतिग्रस्त दाने जाँचे जाते हैं।',
'खाद्य प्रसंस्करण या पशु आहार के लिए मक्का; नमी, अशुद्धियाँ और सुरक्षा मानदंड तय होते हैं।',
'खाद्य प्रसंस्करण या पैकिंग के लिए साबुत चना; आकार, शुद्धता और नमी खरीदार के विनिर्देश पर।',
'सूखी मटर; साबुत और टूटे दाने का अनुपात, शुद्धता और नमी तय की जाती है।',
'लाल मसूर; रंग, आकार, नमी और टूटे दाने की सीमा हर खेप में जाँची जाती है।',
'हरी मसूर; आकार, एकरूपता, नमी और शुद्धता हर खेप में तय की जाती है।',
'मसाले या प्रसंस्करण के लिए साबुत धनिया; शुद्धता, नमी, सुगंधित वाष्पशील तेल और टूटे बीज की मात्रा तय होती है।',
'प्रसंस्करण के लिए टूटा धनिया; टूटे अंश, शुद्धता, नमी और सुगंधित वाष्पशील तेल की पुष्टि।',
'सुगंधित वाष्पशील तेल निकालने हेतु धनिया; तेल की प्राप्ति और परीक्षण विधि प्रतिनिधि नमूने से तय होती है।',
'सहमत खाद्य या औद्योगिक उपयोग के लिए अलसी; शुद्धता, नमी और उपयोग की जरूरतें तय होती हैं।',
'सरसों और अन्य तिलहन की पूछताछ अलग-अलग जाँची जाती है; फसल, उपयोग, गुणवत्ता और मात्रा बताएं।',
'खाद्य उपयोग हेतु परिष्कृत सूरजमुखी तेल; परिष्करण, अम्ल मान, पेरॉक्साइड मान, पैकेजिंग और लैब दस्तावेज़ तय किए जाते हैं।',
'सहमत प्रसंस्करण या खाद्य उपयोग के लिए अपरिष्कृत सूरजमुखी तेल; विनिर्देश, उत्पत्ति और परिवहन आवश्यकताएँ तय होती हैं।',
'बोतलबंद सूरजमुखी तेल, सहमति अनुसार 5 लीटर परिष्कृत तेल सहित; बोतल, कार्टन और पैलेट का विन्यास तय किया जाता है।'
]},
'id':{
'presence':'Wilayah pengadaan','commercial_brand':'TK GROUP adalah merek perusahaan OOO «ТК Групп»; EXPORT menunjukkan bidang kegiatan ekspornya.',
'route_to':'ke','commercial_origin_note':'Wilayah ini adalah wilayah pengadaan dan koordinasi, bukan daftar kantor, gudang atau terminal milik perusahaan. Asal lot, pembatasan perdagangan, kelayakan ekspor dan syarat impor pembeli diperiksa sebelum penawaran dan kontrak.',
'gondola_note':'Gerbong terbuka dengan big bag FIBC yang diikat aman hanya dapat dipertimbangkan setelah kesesuaian gerbong, metode pemuatan, perlindungan kargo dan penerimaan terminal dikonfirmasi. Reservasi dan kapasitas muat tidak dijamin.',
'market_other_note':'Tujuan lain dapat dipertimbangkan berdasarkan permintaan. Pasar potensial bukan bukti pengiriman yang telah selesai, pelanggan yang ada maupun layanan yang telah dikonfirmasi.',
'form_privacy_note':'Permintaan ini adalah pertanyaan, bukan pesanan tetap atau reservasi stok. Kontak yang disampaikan digunakan untuk membahas kebutuhan. Jangan lampirkan dokumen pribadi atau rahasia yang tidak diperlukan.',
'other_oilseeds':'Biji mustard dan biji penghasil minyak lain sesuai permintaan','transport_container':'Kontainer kering 20DC / 40HC untuk karung, FIBC atau palet; alih muat, pengisian, penimbangan dan penyegelan sesuai kesepakatan.',
'transport_multimodal':'Angkutan jalan, kereta dan laut dapat digabung setelah rute, operasi perbatasan dan terminal dikonfirmasi.',
'product_lines':[
'Gandum untuk pangan atau penggilingan; kelas, protein, gluten, bobot uji dan falling number dikonfirmasi per lot.',
'Gandum untuk penggilingan atau pengolahan; kelas dan mutu sesuai hasil per lot serta kebutuhan pembeli.',
'Gandum pakan ternak; kadar air, bobot uji dan pengotor disepakati.',
'Jelai untuk pakan atau pengolahan; kadar air, bobot uji, pengotor dan biji rusak diperiksa.',
'Jagung untuk pangan atau pakan; kadar air, pengotor, biji rusak dan kriteria keamanan ditentukan.',
'Kacang arab utuh untuk pengolahan pangan atau kemasan; ukuran, kemurnian dan kadar air disepakati.',
'Kacang polong kering; proporsi biji utuh dan pecah, kemurnian dan kadar air disepakati.',
'Lentil merah untuk pengolahan dan kemasan; warna, ukuran, kadar air dan biji pecah dikonfirmasi.',
'Lentil hijau; ukuran, keseragaman, kadar air dan kemurnian dikonfirmasi per lot.',
'Ketumbar utuh untuk rempah atau pengolahan; kemurnian, kadar air, minyak atsiri dan biji pecah dikonfirmasi.',
'Ketumbar pecah untuk pengolahan; proporsi pecahan, kemurnian, kadar air dan minyak atsiri disepakati.',
'Ketumbar untuk ekstraksi minyak atsiri; rendemen minyak dan metode uji dikonfirmasi dari sampel representatif.',
'Biji rami untuk pangan atau industri sesuai kesepakatan; kemurnian, kadar air dan ketentuan penggunaan dikonfirmasi.',
'Biji mustard dan biji penghasil minyak lain dinilai satu per satu; sebutkan komoditas, penggunaan, mutu dan volume.',
'Minyak bunga matahari rafinasi untuk pangan; spesifikasi rafinasi, bilangan asam dan peroksida, kemasan dan hasil laboratorium disepakati.',
'Minyak bunga matahari tanpa rafinasi untuk pengolahan atau pangan sesuai kesepakatan; spesifikasi, asal dan persyaratan angkutan dikonfirmasi.',
'Minyak bunga matahari dalam botol, termasuk minyak rafinasi 5 L sesuai kesepakatan; jenis botol, karton dan palet ditentukan.'
]},
'vi':{
'presence':'Khu vực thu mua','commercial_brand':'TK GROUP là thương hiệu chính của pháp nhân Nga ООО «ТК Групп»; EXPORT chỉ lĩnh vực xuất khẩu của công ty.',
'route_to':'đến','commercial_origin_note':'Đây là các khu vực thu mua và điều phối, không phải danh sách văn phòng, kho hay bến thuộc sở hữu công ty. Xuất xứ lô hàng, hạn chế thương mại, điều kiện xuất khẩu và yêu cầu nhập khẩu được kiểm tra trước khi báo giá và ký hợp đồng.',
'gondola_note':'Toa xe hở chở bao jumbo FIBC được chằng buộc an toàn chỉ được xem xét khi xác nhận toa xe phù hợp, cách xếp hàng, bảo vệ hàng và khả năng tiếp nhận tại ga đích. Không đảm bảo đặt chỗ hoặc năng lực xếp hàng.',
'market_other_note':'Các điểm đến khác được xem xét theo yêu cầu. Thị trường mục tiêu không chứng minh chuyến hàng đã thực hiện, khách hàng hiện có hoặc dịch vụ đã xác nhận.',
'form_privacy_note':'Đây là yêu cầu thông tin, không phải đơn hàng ràng buộc hoặc giữ hàng. Thông tin liên hệ được dùng để trao đổi yêu cầu. Không đính kèm tài liệu cá nhân hoặc mật không cần thiết.',
'other_oilseeds':'Hạt mù tạt và các hạt có dầu khác theo yêu cầu','transport_container':'Container khô 20DC / 40HC, hàng bao, FIBC hoặc pallet; chuyển tải, đóng hàng, cân và niêm phong theo thỏa thuận.',
'transport_multimodal':'Có thể kết hợp vận tải đường bộ, đường sắt và đường biển khi tuyến đường, thủ tục biên giới và hoạt động tại bến được xác nhận.',
'product_lines':[
'Lúa mì cho thực phẩm hoặc xay xát; xác nhận hạng, protein, gluten, khối lượng thể tích và chỉ số rơi theo lô.',
'Lúa mì cho xay xát hoặc chế biến; hạng và chất lượng được xác nhận theo lô và yêu cầu của người mua.',
'Lúa mì làm thức ăn chăn nuôi; thống nhất độ ẩm, khối lượng thể tích và tạp chất.',
'Lúa mạch cho thức ăn chăn nuôi hoặc chế biến; kiểm tra độ ẩm, khối lượng thể tích, tạp chất và hạt hư.',
'Ngô cho chế biến thực phẩm hoặc thức ăn chăn nuôi; xác nhận độ ẩm, tạp chất và tiêu chí an toàn.',
'Đậu gà nguyên hạt cho chế biến hoặc đóng gói; thống nhất cỡ hạt, độ tinh khiết và độ ẩm.',
'Đậu Hà Lan khô; thống nhất tỷ lệ nguyên hạt và hạt vỡ, độ tinh khiết và độ ẩm.',
'Đậu lăng đỏ; xác nhận màu sắc, cỡ hạt, độ ẩm và hạt vỡ theo lô.',
'Đậu lăng xanh; xác nhận cỡ hạt, độ đồng đều, độ ẩm và độ tinh khiết.',
'Hạt rau mùi nguyên cho gia vị hoặc chế biến; xác nhận độ tinh khiết, độ ẩm, tinh dầu và tỷ lệ hạt vỡ.',
'Hạt rau mùi vỡ cho chế biến; thống nhất tỷ lệ hạt vỡ, độ tinh khiết, độ ẩm và tinh dầu.',
'Hạt rau mùi để chiết tinh dầu; xác nhận hiệu suất dầu và phương pháp thử trên mẫu đại diện.',
'Hạt lanh cho thực phẩm hoặc công nghiệp theo thỏa thuận; xác nhận độ tinh khiết, độ ẩm và yêu cầu sử dụng.',
'Hạt mù tạt và hạt có dầu khác được xem xét riêng; nêu rõ loại cây, mục đích sử dụng, chất lượng và số lượng.',
'Dầu hướng dương tinh luyện cho thực phẩm; thống nhất quy cách tinh luyện, chỉ số axit và peroxide, bao bì và hồ sơ xét nghiệm.',
'Dầu hướng dương chưa tinh luyện cho chế biến hoặc thực phẩm theo thỏa thuận; xác nhận quy cách, xuất xứ và điều kiện vận tải.',
'Dầu hướng dương đóng chai, kể cả dầu tinh luyện 5 L theo thỏa thuận; xác định chất liệu chai, thùng và pallet.'
]},
'ar':{
'presence':'مناطق شراء السلع','commercial_brand':'TK GROUP هي العلامة الرئيسية للشركة الروسية ООО «ТК Групп»؛ يشير EXPORT إلى نشاطها التصديري.',
'route_to':'إلى','commercial_origin_note':'هذه مناطق للشراء والتنسيق وليست قائمة مكاتب أو مخازن أو محطات مملوكة للشركة. يتم التحقق من منشأ الدفعة والقيود التجارية وأهلية التصدير ومتطلبات الاستيراد قبل العرض والعقد.',
'gondola_note':'يمكن دراسة عربات السكك الحديدية المكشوفة مع أكياس FIBC المثبتة بأمان فقط بعد تأكيد ملاءمة العربة وطريقة التحميل وحماية الشحنة وقبول المحطة المستلمة. لا ضمان للحجز أو سعة التحميل.',
'market_other_note':'يمكن دراسة وجهات أخرى حسب الطلب. السوق المستهدف لا يعني شحنة منفذة أو عميلاً قائماً أو خدمة مؤكدة.',
'form_privacy_note':'هذا استفسار وليس طلب شراء ملزماً أو حجز مخزون. تستخدم بيانات الاتصال المقدمة لمناقشة المتطلبات. لا ترفق مستندات شخصية أو سرية غير ضرورية.',
'other_oilseeds':'بذور الخردل وبذور زيتية أخرى حسب الطلب','transport_container':'حاويات جافة 20DC / 40HC، أكياس أو FIBC أو منصات؛ نقل الحمولة والتعبئة والوزن وختم الحاويات حسب الاتفاق.',
'transport_multimodal':'يمكن الجمع بين النقل البري والسكك الحديدية والبحري بعد تأكيد المسار وعمليات الحدود والمحطات.',
'product_lines':[
'قمح للاستخدام الغذائي أو الطحن؛ تؤكد الفئة والبروتين والغلوتين والوزن الحجمي ورقم السقوط لكل دفعة.',
'قمح للطحن أو التصنيع؛ تؤكد الفئة والجودة لكل دفعة حسب متطلبات المشتري.',
'قمح لعلف الحيوانات؛ يتم الاتفاق على الرطوبة والوزن الحجمي والشوائب.',
'شعير للعلف أو التصنيع؛ تفحص الرطوبة والوزن الحجمي والشوائب والحبوب التالفة.',
'ذرة للتصنيع الغذائي أو العلف؛ تؤكد الرطوبة والشوائب ومعايير السلامة.',
'حمص كامل للتصنيع أو التعبئة؛ يتم الاتفاق على الحجم والنقاء والرطوبة.',
'بازلاء جافة؛ يتم الاتفاق على نسبة الحبوب الكاملة والمكسورة والنقاء والرطوبة.',
'عدس أحمر؛ يؤكد اللون والحجم والرطوبة ونسبة الحبوب المكسورة لكل دفعة.',
'عدس أخضر؛ يؤكد الحجم والتجانس والرطوبة والنقاء لكل دفعة.',
'بذور كزبرة كاملة للتوابل أو التصنيع؛ يؤكد النقاء والرطوبة ومحتوى الزيت العطري ونسبة الكسر.',
'بذور كزبرة مجروشة للتصنيع؛ يتفق على نسبة الكسر والنقاء والرطوبة ومحتوى الزيت العطري.',
'كزبرة لاستخلاص الزيت العطري؛ يؤكد مردود الزيت وطريقة الاختبار بعينة ممثلة للدفعة.',
'بذور الكتان للاستخدام الغذائي أو الصناعي المتفق عليه؛ يؤكد النقاء والرطوبة ومتطلبات الاستخدام.',
'تدرس بذور الخردل والبذور الزيتية الأخرى كل على حدة؛ حدد المحصول والاستخدام والجودة والكمية.',
'زيت دوار الشمس المكرر للأغذية؛ يتفق على مواصفات التكرير والرقم الحمضي ورقم البيروكسيد والتعبئة ووثائق المختبر.',
'زيت دوار الشمس غير المكرر للتصنيع أو الغذاء حسب الاتفاق؛ تؤكد المواصفات والمنشأ ومتطلبات النقل.',
'زيت دوار الشمس المعبأ، بما فيه الزيت المكرر في عبوات ٥ لتر حسب الاتفاق؛ يحدد نوع العبوة والكرتون والمنصات.'
]}
}

# RFQ diagnostics: map only known public API codes, never display exception text.
FORM_ERROR_CODES=('required','email','product_volume','transport','incoterms','incoterms_transport','date','option','packaging','attachment','attachment_type','consent','rate','too_large','unavailable')
FORM_ERRORS={
'en':[
'Complete all required fields.','Enter a valid email address.','Choose a product and enter 0.01 to 1,000,000 tonnes (up to two decimal places).','Select a listed dispatch option.','Select an offered Incoterms rule.','FOB, CFR and CIF require maritime transport. For container or multimodal transport, consider FCA, CPT or CIP.','Enter a valid delivery date.','Select a listed option.','Select an offered packaging option.','Attach a PDF file no larger than 5 MB.','The attachment must be a genuine PDF.','Consent is required to process the request.','Too many requests. Please try later or contact us.','The request is too large. Reduce the attachment size.','The service is temporarily unavailable. Please try again or contact us.'],
'ru':[
'Заполните обязательные поля.','Введите корректный email.','Выберите товар и укажите от 0,01 до 1 000 000 тонн (до двух знаков после запятой).','Выберите вариант отгрузки из списка.','Выберите предложенное условие Инкотермс.','FOB, CFR и CIF требуют морской перевозки. Для контейнерной или мультимодальной перевозки рассмотрите FCA, CPT или CIP.','Укажите корректную дату поставки.','Выберите вариант из списка.','Выберите предложенный вариант упаковки.','Приложите PDF-файл размером не более 5 МБ.','Вложение должно быть настоящим PDF-файлом.','Для рассмотрения заявки требуется согласие на обработку данных.','Слишком много заявок. Повторите позднее или свяжитесь с нами.','Слишком большой запрос. Уменьшите размер вложения.','Сервис временно недоступен. Повторите попытку или свяжитесь с нами.'],
'fa':[
'فیلدهای الزامی را تکمیل کنید.','نشانی ایمیل معتبر وارد کنید.','محصول و مقدار بین ۰٫۰۱ تا ۱٬۰۰۰٬۰۰۰ تن (حداکثر دو رقم اعشار) را وارد کنید.','یکی از گزینه‌های حمل را انتخاب کنید.','یکی از شرایط اینکوترمز ارائه‌شده را انتخاب کنید.','FOB، CFR و CIF برای حمل دریایی هستند. برای حمل کانتینری یا چندوجهی FCA، CPT یا CIP را در نظر بگیرید.','تاریخ تحویل معتبر وارد کنید.','یکی از گزینه‌های فهرست را انتخاب کنید.','نوع بسته‌بندی را از فهرست انتخاب کنید.','فایل PDF با حجم حداکثر ۵ مگابایت پیوست کنید.','پیوست باید یک فایل PDF معتبر باشد.','برای بررسی درخواست، رضایت پردازش داده لازم است.','تعداد درخواست‌ها زیاد است. بعداً تلاش کنید یا با ما تماس بگیرید.','حجم درخواست زیاد است. حجم پیوست را کاهش دهید.','سرویس موقتاً در دسترس نیست. دوباره تلاش کنید یا با ما تماس بگیرید.'],
'hi':[
'सभी आवश्यक फ़ील्ड भरें।','मान्य ईमेल पता दर्ज करें।','उत्पाद चुनें और 0.01 से 1,000,000 टन तक की मात्रा दर्ज करें (अधिकतम दो दशमलव अंक)।','सूची से प्रेषण का विकल्प चुनें।','उपलब्ध इन्कोटर्म्स नियम चुनें।','FOB, CFR और CIF समुद्री परिवहन के लिए हैं। कंटेनर या बहुविध परिवहन के लिए FCA, CPT या CIP पर विचार करें।','मान्य डिलीवरी की तारीख दर्ज करें।','सूची से विकल्प चुनें।','उपलब्ध पैकेजिंग विकल्प चुनें।','अधिकतम 5 MB की PDF फ़ाइल संलग्न करें।','संलग्नक वास्तविक PDF फ़ाइल होना चाहिए।','अनुरोध संसाधित करने के लिए सहमति आवश्यक है।','बहुत अधिक अनुरोध हैं। कुछ समय बाद प्रयास करें या हमसे संपर्क करें।','अनुरोध बहुत बड़ा है। संलग्नक का आकार घटाएं।','सेवा अस्थायी रूप से अनुपलब्ध है। पुनः प्रयास करें या संपर्क करें।'],
'id':[
'Lengkapi semua kolom wajib.','Masukkan alamat email yang valid.','Pilih produk dan masukkan 0,01 hingga 1.000.000 ton (maksimal dua angka desimal).','Pilih opsi pengiriman dalam daftar.','Pilih aturan Incoterms yang ditawarkan.','FOB, CFR, dan CIF memerlukan angkutan laut. Untuk angkutan kontainer atau multimoda, pertimbangkan FCA, CPT, atau CIP.','Masukkan tanggal pengiriman yang valid.','Pilih opsi dalam daftar.','Pilih opsi kemasan yang tersedia.','Lampirkan PDF berukuran maksimum 5 MB.','Lampiran harus berupa berkas PDF yang valid.','Persetujuan pemrosesan data diperlukan untuk permintaan ini.','Terlalu banyak permintaan. Coba lagi nanti atau hubungi kami.','Permintaan terlalu besar. Kurangi ukuran lampiran.','Layanan sementara tidak tersedia. Coba lagi atau hubungi kami.'],
'vi':[
'Điền đầy đủ các trường bắt buộc.','Nhập địa chỉ email hợp lệ.','Chọn sản phẩm và nhập từ 0,01 đến 1.000.000 tấn (tối đa hai chữ số thập phân).','Chọn phương án giao hàng trong danh sách.','Chọn điều kiện Incoterms được cung cấp.','FOB, CFR và CIF yêu cầu vận tải biển. Với vận tải container hoặc đa phương thức, hãy cân nhắc FCA, CPT hoặc CIP.','Nhập ngày giao hàng hợp lệ.','Chọn một phương án trong danh sách.','Chọn phương án đóng gói được cung cấp.','Đính kèm tệp PDF dung lượng không quá 5 MB.','Tệp đính kèm phải là tệp PDF hợp lệ.','Cần có sự đồng ý xử lý dữ liệu để tiếp nhận yêu cầu.','Có quá nhiều yêu cầu. Hãy thử lại sau hoặc liên hệ với chúng tôi.','Yêu cầu quá lớn. Hãy giảm dung lượng tệp đính kèm.','Dịch vụ tạm thời không khả dụng. Vui lòng thử lại hoặc liên hệ.'],
'ar':[
'أكمل جميع الحقول المطلوبة.','أدخل عنوان بريد إلكتروني صالحاً.','اختر المنتج وأدخل كمية من ٠٫٠١ إلى ١٬٠٠٠٬٠٠٠ طن (حتى منزلتين عشريتين).','اختر طريقة شحن من القائمة.','اختر شرط إنكوترمز متاحاً.','تتطلب FOB وCFR وCIF النقل البحري. للنقل بالحاويات أو متعدد الوسائط، يمكن النظر في FCA أو CPT أو CIP.','أدخل تاريخ تسليم صالحاً.','اختر خياراً من القائمة.','اختر نوع تعبئة متاحاً.','أرفق ملف PDF لا يتجاوز ٥ ميغابايت.','يجب أن يكون المرفق ملف PDF صالحاً.','يلزم الموافقة على معالجة البيانات لهذا الطلب.','عدد الطلبات كبير. حاول لاحقاً أو اتصل بنا.','حجم الطلب كبير جداً. قلل حجم المرفق.','الخدمة غير متاحة مؤقتاً. حاول مجدداً أو اتصل بنا.'],
}
TERMS_SCOPE={
'en':'Selected Incoterms® 2020 rules for enquiries; agree the named place or port in the contract.',
'ru':'Предлагаемые условия Инкотермс® 2020 для запросов; согласуйте в договоре конкретный пункт или порт.',
'fa':'شرایط منتخب اینکوترمز ۲۰۲۰ برای استعلام؛ محل یا بندر مشخص را در قرارداد توافق کنید.',
'hi':'पूछताछ के लिए चयनित इन्कोटर्म्स 2020 नियम; अनुबंध में निर्दिष्ट स्थान या बंदरगाह तय करें।',
'id':'Pilihan aturan Incoterms® 2020 untuk permintaan; sepakati tempat atau pelabuhan tertentu dalam kontrak.',
'vi':'Các điều kiện Incoterms® 2020 được cung cấp để hỏi giá; thống nhất địa điểm hoặc cảng cụ thể trong hợp đồng.',
'ar':'شروط إنكوترمز ٢٠٢٠ المختارة للاستفسارات؛ اتفق على المكان أو الميناء المحدد في العقد.',
}

def locale(lang):
 a=RAW[lang]; parts=[s.split('|') for s in a]
 expected=[len(KEYS),len(PAGES),len(PRODS),len(METHODS),len(MARKETS),len(REGIONS),9,14,7,11,9]
 assert list(map(len,parts))==expected,(lang,list(map(len,parts)),expected)
 assert all(s.strip() for group in parts for s in group),lang
 out=dict(zip(KEYS,parts[0]))|{'pages':dict(zip(PAGES,parts[1])),'products':dict(zip(PRODS,parts[2])),'methods':dict(zip(METHODS,parts[3])),'markets_list':dict(zip(MARKETS,parts[4])),'regions':dict(zip(REGIONS,parts[5])),'process_list':parts[6],'specs':parts[7],'packs':parts[8],'checks':parts[9],'documents':parts[10]}
 extra=R005[lang]
 assert len(extra['product_lines'])==len(PRODS),lang
 out.update({k:v for k,v in extra.items() if k!='product_lines'})
 out['pages']['presence']=out['presence']
 out['products']['other-oilseeds']=out['other_oilseeds']
 out['product_intro']=dict(zip(PRODS,extra['product_lines']))
 assert len(FORM_ERRORS[lang])==len(FORM_ERROR_CODES),lang
 out['form_errors']=dict(zip(FORM_ERROR_CODES,FORM_ERRORS[lang]))
 out['terms_scope']=TERMS_SCOPE[lang]
 out['terms_transport_hint']=out['form_errors']['incoterms_transport']
 return out
if __name__=='__main__':
 for lang in LANGS: print(lang,len(locale(lang)['products']),len(locale(lang)['product_intro']))

# Country localization is only a default preference; no external IP service.
LOCALE_PRIVACY_NOTE={
'en':'On the first visit, the site may use the connection IP to suggest a language at country level, using a local database. The site does not send the visitor IP to an external geolocation service. This estimate may be wrong when using a proxy or VPN. The language selected manually is saved in the browser.',
'ru':'При первом посещении сайт может предложить язык по стране соединения, определённой по IP-адресу с помощью локальной базы. Сайт не передаёт IP посетителя внешнему сервису геолокации. При использовании прокси или VPN определение может быть неточным. Выбранный вручную язык сохраняется в браузере.',
'fa':'در نخستین بازدید، سایت ممکن است با استفاده از پایگاه داده محلی و نشانی IP اتصال، زبان را بر اساس کشور پیشنهاد دهد. سایت IP بازدیدکننده را به سرویس خارجی مکان‌یابی ارسال نمی‌کند. هنگام استفاده از پراکسی یا VPN این برآورد ممکن است نادرست باشد. زبان انتخاب‌شده به‌صورت دستی در مرورگر ذخیره می‌شود.',
'hi':'पहली बार आने पर साइट स्थानीय डेटाबेस और कनेक्शन के IP पते से देश के आधार पर भाषा सुझा सकती है। साइट आगंतुक का IP किसी बाहरी स्थान निर्धारण सेवा को नहीं भेजती। प्रॉक्सी या VPN के उपयोग पर अनुमान गलत हो सकता है। स्वयं चुनी गई भाषा ब्राउज़र में सहेजी जाती है।',
'id':'Saat kunjungan pertama, situs dapat menyarankan bahasa berdasarkan negara koneksi menggunakan alamat IP dan basis data lokal. Situs tidak mengirim IP pengunjung ke layanan geolokasi eksternal. Perkiraan dapat keliru jika menggunakan proksi atau VPN. Bahasa yang dipilih secara manual disimpan di peramban.',
'vi':'Khi truy cập lần đầu, trang web có thể dùng địa chỉ IP của kết nối và cơ sở dữ liệu cục bộ để đề xuất ngôn ngữ theo quốc gia. Trang web không gửi IP của khách truy cập đến dịch vụ định vị bên ngoài. Kết quả có thể không chính xác khi dùng proxy hoặc VPN. Ngôn ngữ chọn thủ công được lưu trong trình duyệt.',
'ar':'عند الزيارة الأولى، قد يقترح الموقع لغة حسب بلد الاتصال باستخدام عنوان IP وقاعدة بيانات محلية. لا يرسل الموقع عنوان IP للزائر إلى خدمة تحديد موقع خارجية. قد يكون التقدير غير دقيق عند استخدام خادم وسيط أو VPN. تُحفظ اللغة المختارة يدويًا في المتصفح.'
}
