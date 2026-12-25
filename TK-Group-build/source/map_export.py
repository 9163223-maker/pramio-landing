"""Localized export geography. All markers are conditional locations, not routings."""
from html import escape
from land import LAND_PATH

def h(value):
    return escape(str(value), quote=True)

# City/port vicinity coordinates in WGS84 (longitude, latitude), not specific facilities.
# Astara and Galaba are gateways on SEPARATE potential branches.
PORTS = [
    ('saint-petersburg', 30.30, 59.90), ('novorossiysk', 37.77, 44.72),
    ('vladivostok', 131.89, 43.12),
]
# The same geographic base/projection as the former SVG. Extent now includes the Far East.
WIDTH, HEIGHT = 780, 340
def xy(lon, lat):
    return ((lon-15)*6.0+15, (64-lat)*4.2+15)

# Labels, explanatory commercial language and gateway details. Always clear: availability
# and specific modality require feasibility, origin and compliance checks.
COPY={
'en':{
 'title':'Export geography','lead':'Explore potential dispatch ports, overland gateways and destination markets. Select a point on the map or in the list below for details. No specific itinerary, owned terminal or confirmed shipment is shown.',
 'all':'All points','ports':'Maritime dispatch ports','land':'Overland gateways','markets':'Destination markets','north':'North–South corridor','central':'Central Asia corridor','pick':'View location',
 'ports_names':['Saint Petersburg','Novorossiysk','Vladivostok'],
 'ports_notes':['Baltic Sea. Container and other sea dispatch options subject to availability.','Black Sea. Bulk and container options subject to booking and feasibility.','Russian Far East. Potential sea and multimodal dispatch options toward Asian markets.'],
 'land_notes':{'astara':'North–South corridor via Azerbaijan toward Iran. Rail and transfer arrangements require confirmation; continuous rail service is not implied.','galaba':'Central Asian overland gateway in Uzbekistan toward Afghanistan (Hairatan crossing), distinct from the Astara corridor. Transit and handling must be confirmed.'},
 'source':'Geography: Natural Earth (1:110m). Gateway references: Azerbaijan presidency; CAREC cross-border study. Source links below.'},
'ru':{
 'title':'География экспортных поставок','lead':'Потенциальные порты отправления, сухопутные переходы и рынки назначения. Выберите точку на карте или в списке ниже. Карта не показывает утверждённые маршруты, собственные терминалы или выполненные поставки.',
 'all':'Все точки','ports':'Морские порты отправления','land':'Сухопутные переходы','markets':'Рынки назначения','north':'Коридор Север–Юг','central':'Коридор Центральной Азии','pick':'Выбрать точку',
 'ports_names':['Санкт-Петербург','Новороссийск','Владивосток'],
 'ports_notes':['Балтийское море. Контейнерные и другие варианты морской отправки при подтверждении доступности.','Чёрное море. Навальные и контейнерные отправки при подтверждении бронирования и возможности.','Дальний Восток России. Потенциальные морские и мультимодальные отправки к рынкам Азии.'],
 'land_notes':{'astara':'Коридор Север–Юг через Азербайджан в сторону Ирана. Возможность железнодорожных и перегрузочных операций подтверждается отдельно; непрерывное железнодорожное сообщение не подразумевается.','galaba':'Сухопутный переход в Узбекистане в сторону Афганистана (Хайратон), отдельно от коридора через Астару. Транзит и перегрузка требуют подтверждения.'},
 'source':'Географическая основа: Natural Earth (1:110m). Источники по переходам: президентство Азербайджана; исследование CAREC. Ссылки ниже.'},
'fa':{
 'title':'جغرافیای صادرات','lead':'بندرهای احتمالی ارسال، گذرگاه‌های زمینی و بازارهای مقصد را بررسی کنید. برای جزئیات، نقطه‌ای روی نقشه یا در فهرست زیر انتخاب کنید. مسیر قطعی، پایانه ملکی یا ارسال انجام‌شده نشان داده نمی‌شود.',
 'all':'همه نقاط','ports':'بندرهای ارسال دریایی','land':'گذرگاه‌های زمینی','markets':'بازارهای مقصد','north':'کریدور شمال–جنوب','central':'کریدور آسیای مرکزی','pick':'انتخاب مکان',
 'ports_names':['سن پترزبورگ','نووروسیسک','ولادی‌وستوک'],
 'ports_notes':['دریای بالتیک. ارسال کانتینری و دیگر گزینه‌های دریایی بسته به دسترسی.','دریای سیاه. گزینه‌های فله و کانتینر پس از تأیید رزرو و امکان حمل.','خاور دور روسیه. گزینه‌های احتمالی دریایی و چندوجهی به سوی بازارهای آسیا.'],
 'land_notes':{'astara':'کریدور شمال–جنوب از طریق آذربایجان به سوی ایران. حمل ریلی و انتقال بار باید تأیید شود؛ سرویس پیوسته ریلی مفروض نیست.','galaba':'گذرگاه زمینی در ازبکستان به سوی افغانستان (حیرتان)، جدا از کریدور آستارا. ترانزیت و انتقال بار نیازمند تأیید است.'},
 'source':'جغرافیا: Natural Earth (1:110m). منابع گذرگاه‌ها: ریاست جمهوری آذربایجان و مطالعه فرامرزی CAREC. پیوندها در زیر.'},
'hi':{
 'title':'निर्यात का भूगोल','lead':'संभावित प्रेषण बंदरगाह, स्थल मार्ग के प्रवेश बिंदु और गंतव्य बाजार देखें। विवरण के लिए मानचित्र या नीचे दी गई सूची में बिंदु चुनें। किसी निश्चित यात्रा-मार्ग, स्वामित्व वाले टर्मिनल या पुष्टि किए गए शिपमेंट को नहीं दर्शाया गया है।',
 'all':'सभी बिंदु','ports':'समुद्री प्रेषण बंदरगाह','land':'स्थल प्रवेश बिंदु','markets':'गंतव्य बाजार','north':'उत्तर–दक्षिण गलियारा','central':'मध्य एशिया गलियारा','pick':'स्थान चुनें',
 'ports_names':['सेंट पीटर्सबर्ग','नोवोरोस्सिय्स्क','व्लादिवोस्तोक'],
 'ports_notes':['बाल्टिक सागर। उपलब्धता के अनुसार कंटेनर व अन्य समुद्री प्रेषण विकल्प।','काला सागर। बुकिंग व व्यवहार्यता की पुष्टि पर थोक और कंटेनर विकल्प।','रूस का सुदूर पूर्व। एशियाई बाजारों की ओर संभावित समुद्री और मल्टीमॉडल विकल्प।'],
 'land_notes':{'astara':'अज़रबैजान से ईरान की ओर उत्तर–दक्षिण गलियारा। रेल और ट्रांसफर व्यवस्था की पुष्टि आवश्यक है; निरंतर रेल सेवा नहीं मानी जाती।','galaba':'उज़्बेकिस्तान में अफ़ग़ानिस्तान (हैरातन) की ओर स्थल प्रवेश बिंदु, अस्तारा गलियारे से अलग। ट्रांज़िट और हैंडलिंग की पुष्टि आवश्यक है।'},
 'source':'भौगोलिक आधार: Natural Earth (1:110m)। प्रवेश बिंदु संदर्भ: अज़रबैजान राष्ट्रपति कार्यालय और CAREC अध्ययन। लिंक नीचे।'},
'id':{
 'title':'Geografi ekspor','lead':'Jelajahi pelabuhan pengiriman, pintu lintas darat, dan pasar tujuan potensial. Pilih titik pada peta atau daftar di bawah untuk rincian. Tidak menunjukkan rute pasti, terminal milik perusahaan, atau pengiriman terkonfirmasi.',
 'all':'Semua titik','ports':'Pelabuhan pengiriman laut','land':'Pintu lintas darat','markets':'Pasar tujuan','north':'Koridor Utara–Selatan','central':'Koridor Asia Tengah','pick':'Pilih lokasi',
 'ports_names':['St. Petersburg','Novorossiysk','Vladivostok'],
 'ports_notes':['Laut Baltik. Pengiriman kontainer dan opsi laut lain sesuai ketersediaan.','Laut Hitam. Opsi curah dan kontainer sesuai pemesanan dan kelayakan.','Timur Jauh Rusia. Opsi laut dan multimoda potensial menuju pasar Asia.'],
 'land_notes':{'astara':'Koridor Utara–Selatan melalui Azerbaijan menuju Iran. Pengaturan rel dan alih muat perlu dikonfirmasi; layanan rel berkelanjutan tidak diasumsikan.','galaba':'Pintu lintas darat di Uzbekistan menuju Afghanistan (penyeberangan Hairatan), berbeda dari koridor Astara. Transit dan penanganan perlu dikonfirmasi.'},
 'source':'Geografi: Natural Earth (1:110m). Referensi pintu lintas: kepresidenan Azerbaijan; studi lintas batas CAREC. Tautan di bawah.'},
'vi':{
 'title':'Địa lý xuất khẩu','lead':'Khám phá các cảng gửi hàng tiềm năng, cửa ngõ đường bộ và thị trường đích. Chọn điểm trên bản đồ hoặc trong danh sách bên dưới để xem chi tiết. Không thể hiện hành trình xác định, cảng sở hữu hay lô hàng đã xác nhận.',
 'all':'Tất cả các điểm','ports':'Cảng gửi hàng đường biển','land':'Cửa ngõ đường bộ','markets':'Thị trường đích','north':'Hành lang Bắc–Nam','central':'Hành lang Trung Á','pick':'Chọn địa điểm',
 'ports_names':['Saint Petersburg','Novorossiysk','Vladivostok'],
 'ports_notes':['Biển Baltic. Container và các phương án đường biển khác tùy khả năng cung ứng.','Biển Đen. Hàng rời và container tùy xác nhận đặt chỗ và tính khả thi.','Viễn Đông Nga. Các phương án đường biển và đa phương thức tiềm năng hướng tới châu Á.'],
 'land_notes':{'astara':'Hành lang Bắc–Nam qua Azerbaijan hướng tới Iran. Cần xác nhận vận tải sắt và chuyển tải; không ngụ ý dịch vụ đường sắt liên tục.','galaba':'Cửa ngõ tại Uzbekistan hướng tới Afghanistan (điểm qua Hairatan), khác với hành lang Astara. Cần xác nhận quá cảnh và chuyển tải.'},
 'source':'Địa lý: Natural Earth (1:110m). Nguồn cửa ngõ: Phủ Tổng thống Azerbaijan và nghiên cứu biên giới CAREC. Liên kết bên dưới.'},
'ar':{
 'title':'جغرافيا التصدير','lead':'استكشف موانئ الإرسال المحتملة والمعابر البرية والأسواق المستهدفة. اختر نقطة على الخريطة أو من القائمة أدناه للتفاصيل. لا تمثل الخريطة مساراً مؤكداً أو محطة مملوكة أو شحنة منجزة.',
 'all':'جميع النقاط','ports':'موانئ الإرسال البحري','land':'المعابر البرية','markets':'الأسواق المستهدفة','north':'ممر الشمال–الجنوب','central':'ممر آسيا الوسطى','pick':'اختر الموقع',
 'ports_names':['سانت بطرسبرغ','نوفوروسيسك','فلاديفوستوك'],
 'ports_notes':['بحر البلطيق. خيارات الحاويات وغيرها من الشحنات البحرية حسب التوافر.','البحر الأسود. خيارات السائب والحاويات وفق تأكيد الحجز والجدوى.','الشرق الأقصى الروسي. خيارات بحرية ومتعددة الوسائط محتملة تجاه أسواق آسيا.'],
 'land_notes':{'astara':'ممر الشمال–الجنوب عبر أذربيجان نحو إيران. يلزم تأكيد ترتيبات السكك وإعادة التحميل؛ لا يفترض وجود خدمة سككية متصلة.','galaba':'معبر بري في أوزبكستان نحو أفغانستان (حيرتان)، منفصل عن ممر أستارا. يلزم تأكيد العبور والمناولة.'},
 'source':'الجغرافيا: Natural Earth (1:110m). مراجع المعابر: رئاسة أذربيجان ودراسة CAREC الحدودية. الروابط أدناه.'}
}

def map_markup(lang, t, routes, labels):
    c = COPY[lang]
    points=[]
    for i,(rid,lon,lat) in enumerate(PORTS):
        points.append(dict(id=rid, group='ports', mode='sea', lon=lon, lat=lat, label=c['ports_names'][i], detail=c['ports_notes'][i]))
    for i,(rid,mode,coords) in enumerate(routes):
        lon,lat=coords[-1]
        group='land' if rid in ('astara','galaba','saryagash','samur') else 'markets'
        method=t['methods'][{'sea':'ship','rail':'hopper','road':'truck','multi':'container'}[mode]]
        detail=c['land_notes'].get(rid,method+' · '+t['routing'])
        points.append(dict(id=rid,group=group,mode=mode,lon=lon,lat=lat,label=labels[i],detail=detail))
    # All markers use WGS84 positions projected through the same transform as Natural Earth.
    svg=f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" role="group" aria-label="{h(c["title"])}"><rect class="export-ocean" width="{WIDTH}" height="{HEIGHT}" rx="10" fill="#10352b"/><path class="land" fill="#35624d" fill-rule="evenodd" d="{LAND_PATH}"/>'
    for lon in range(20,141,20):
        x,_=xy(lon,0);svg+=f'<line x1="{x}" x2="{x}" y1="10" y2="330" stroke="#527467" stroke-dasharray="2 6"/><text x="{x}" y="14" fill="#c4d3ca" font-size="10" text-anchor="{"end" if lon==140 else "start"}">{lon}°E</text>'
    for lat in range(0,61,20):
        _,y=xy(20,lat);svg+=f'<line x1="10" x2="{WIDTH-10}" y1="{y}" y2="{y}" stroke="#527467" stroke-dasharray="2 6"/><text x="12" y="{y-3}" fill="#c4d3ca" font-size="10">{lat}°N</text>'
    # Draw background region dots first; active actionable port dots remain unobscured.
    for lon,lat,key in [(34.1,44.95,'simferopol'),(39,45,'krasnodar'),(39.7,47.2,'rostov')]:
        x,y=xy(lon,lat);svg+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#d6e4da" stroke="#173e32" stroke-width="2" role="img" aria-label="{h(t["regions"][key])}"/>'
    for p in points:
        x,y=xy(p['lon'],p['lat'])
        rid,group=p['id'],p['group']
        svg+=f'<circle class="mapdot route {p["mode"]} export-point-{group}" tabindex="0" role="button" aria-pressed="false" aria-label="{h(p["label"])}" data-target="{rid}" data-map-route="{rid}" data-map-group="{group}" cx="{x:.1f}" cy="{y:.1f}" r="{7 if group=="ports" else 6}"/>'
        if rid in ('saint-petersburg','novorossiysk','vladivostok','astara','galaba'):
            # Small label + high contrast stroke; controls below remain the readable mobile equivalent.
            # Place the east-most label to the west, other labels to the east.
            tx=x-13 if rid=='vladivostok' else x+12
            ty=y-10 if rid=='novorossiysk' else y+17 if rid in ('astara','galaba') else y+4
            anchor='end' if rid=='vladivostok' else 'start'
            svg+=f'<text class="export-point-label" data-map-group="{group}" x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="13" aria-hidden="true">{h(p["label"])}</text>'
    svg+='</svg>'
    legend='<div class="maplegend export-legend">'+''.join(f'<span class="legend"><i class="export-key export-key-{g}"></i>{h(c[g])}</span>' for g in ('ports','land','markets'))+'</div>'
    filters='<div class="export-filters" role="group" aria-label="'+h(c['title'])+'" hidden>'+''.join(f'<button type="button" data-map-filter="{g}" aria-pressed="{"true" if g=="all" else "false"}">{h(c[g])}</button>' for g in ('all','ports','land','markets'))+'</div>'
    groups=[]
    for group in ('ports','land','markets'):
        btns=[]
        for p in points:
            if p['group']!=group:continue
            rid=p['id']; label=p['label']; detail=label+' · '+p['detail']
            subtitle=c['north'] if rid=='astara' else c['central'] if rid=='galaba' else ''
            btns.append(f'<button type="button" data-route="{rid}" aria-pressed="false" data-detail="{h(detail)}"><span class="export-marker export-key-{group}" aria-hidden="true"></span><span>{h(label)}'+(f'<small>{h(subtitle)}</small>' if subtitle else '')+'</span></button>')
        groups.append(f'<section class="export-point-group" data-map-panel="{group}"><h3>{h(c[group])}</h3><div class="maplinks export-point-list">'+''.join(btns)+'</div></section>')
    refs='<p class="map-credit">'+h(c['source'])+' <a href="https://president.az/en/pages/view/azerbaijan/silkroad" lang="en" dir="ltr" target="_blank" rel="noopener noreferrer">Azerbaijan</a> · <a href="https://www.carecprogram.org/uploads/Scoping-study-on-Cross-Border-Communities.pdf#page=46" lang="en" dir="ltr" target="_blank" rel="noopener noreferrer">CAREC</a></p>'
    return '<div class="mapbox" data-export-map><p class="map-note">'+h(c['lead'])+'</p>'+legend+filters+'<div class="export-map-stage"><canvas class="export-map-gpu" aria-hidden="true" hidden></canvas><canvas class="export-map-gl" aria-hidden="true" hidden></canvas>'+svg+'</div><div class="mapdetail" aria-live="polite">'+h(c['lead'])+'</div>'+''.join(groups)+refs+'</div>'
