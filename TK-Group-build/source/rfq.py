"""Canonical buyer/supplier RFQ form, progressive disclosure and market context.

The form is generated for all seven locales; no market is assumed to be the
buyer's address, confirmed destination, business origin, or delivery eligibility.
"""
from html import escape as E
import json,unicodedata
from functools import lru_cache
from content import LANGS,MARKETS,locale

# A delayed/aborted response does not establish whether the server registered a request.
SUBMIT_STATE={
'en':('Sending your request. Please wait.','Registration could not be confirmed. Your entries are retained. Retry with the same details, or contact us by WhatsApp.'),
'ru':('Отправляем заявку. Пожалуйста, подождите.','Не удалось подтвердить регистрацию. Данные сохранены в форме. Повторите с теми же данными или свяжитесь с нами по WhatsApp.'),
'fa':('در حال ارسال درخواست؛ لطفاً منتظر بمانید.','ثبت درخواست تأیید نشد. اطلاعات فرم حفظ شده است. با همان اطلاعات دوباره تلاش کنید یا از طریق واتس‌اپ تماس بگیرید.'),
'hi':('आपका अनुरोध भेजा जा रहा है। कृपया प्रतीक्षा करें।','अनुरोध का पंजीकरण सुनिश्चित नहीं हो सका। आपकी जानकारी फ़ॉर्म में बनी हुई है। उसी जानकारी से दोबारा प्रयास करें या WhatsApp पर संपर्क करें।'),
'id':('Permintaan sedang dikirim. Harap tunggu.','Pendaftaran permintaan belum dapat dikonfirmasi. Data formulir tetap tersimpan. Coba lagi dengan data yang sama atau hubungi kami via WhatsApp.'),
'vi':('Đang gửi yêu cầu. Vui lòng chờ.','Chưa thể xác nhận việc đăng ký yêu cầu. Thông tin vẫn còn trong biểu mẫu. Hãy thử lại với cùng thông tin hoặc liên hệ qua WhatsApp.'),
'ar':('جارٍ إرسال طلبك. يرجى الانتظار.','تعذّر تأكيد تسجيل الطلب. بقيت البيانات في النموذج. أعد المحاولة بالبيانات نفسها أو تواصل معنا عبر واتساب.')
}

# The native file control remains usable without JavaScript; enhanced controls
# keep application language independent of a device's browser language.
FILE_COPY={
'en':('Choose PDF','Remove file','No file selected','Select a PDF file.','The file must be nonempty and no larger than 5 MB.','KB','MB'),
'ru':('Выбрать PDF','Убрать файл','Файл не выбран','Выберите файл PDF.','Файл должен быть непустым и не больше 5 МБ.','КБ','МБ'),
'fa':('انتخاب PDF','حذف فایل','فایلی انتخاب نشده است','یک فایل PDF انتخاب کنید.','فایل باید غیرخالی و حداکثر ۵ مگابایت باشد.','کیلوبایت','مگابایت'),
'hi':('PDF चुनें','फ़ाइल हटाएँ','कोई फ़ाइल नहीं चुनी गई','PDF फ़ाइल चुनें।','फ़ाइल खाली नहीं होनी चाहिए और 5 MB से अधिक नहीं होनी चाहिए।','KB','MB'),
'id':('Pilih PDF','Hapus berkas','Belum ada berkas dipilih','Pilih berkas PDF.','Berkas harus berisi data dan tidak lebih dari 5 MB.','KB','MB'),
'vi':('Chọn PDF','Xóa tệp','Chưa chọn tệp','Hãy chọn tệp PDF.','Tệp phải có dữ liệu và không lớn hơn 5 MB.','KB','MB'),
'ar':('اختر PDF','إزالة الملف','لم يتم اختيار ملف','اختر ملف PDF.','يجب ألا يكون الملف فارغاً وألا يتجاوز ٥ ميغابايت.','كيلوبايت','ميغابايت')
}

BASE='/TK-Group/'
COPY={
'en':{
 'goods':'Order requirements','supplier_goods':'Available lot','contact':'Company and contact','company_country':'Company’s country','product':'Product','optional':'Technical and delivery details (optional)','supplier_optional':'Lot specification and documents (optional)','optional_hint':'Add quality, packing, transport, delivery terms and a PDF if available.','supplier_hint':'Add quality, harvest, price, handling and a PDF if available.','market':'Market of interest','market_note':'This is your selected target market, not your company’s country or a confirmed destination. Enter both separately below.','remove':'Remove market context','market_error':'The selected market is invalid. Remove it and submit again.'},
'ru':{
 'goods':'Параметры заказа','supplier_goods':'Предлагаемая партия','contact':'Компания и контакт','company_country':'Страна компании','product':'Товар','optional':'Спецификация и доставка (необязательно)','supplier_optional':'Характеристики партии и документы (необязательно)','optional_hint':'Укажите требования к качеству, упаковку, транспорт, условия поставки и приложите PDF, если он есть.','supplier_hint':'Укажите качество, урожай, цену, обработку и приложите PDF, если он есть.','market':'Целевой рынок','market_note':'Это выбранный рынок сбыта, а не страна вашей компании или подтверждённый пункт назначения. Укажите их отдельно.','remove':'Убрать контекст рынка','market_error':'Выбран некорректный рынок. Уберите его и отправьте заявку повторно.'},
'fa':{
 'goods':'مشخصات سفارش','supplier_goods':'محموله موجود','contact':'شرکت و اطلاعات تماس','company_country':'کشور محل شرکت','product':'محصول','optional':'مشخصات فنی و حمل (اختیاری)','supplier_optional':'مشخصات محموله و اسناد (اختیاری)','optional_hint':'در صورت وجود، کیفیت، بسته‌بندی، حمل، شرایط تحویل و فایل PDF را اضافه کنید.','supplier_hint':'در صورت وجود، کیفیت، سال برداشت، قیمت، آماده‌سازی و فایل PDF را اضافه کنید.','market':'بازار مورد نظر','market_note':'این بازار هدف انتخاب‌شده است، نه کشور محل شرکت یا مقصد قطعی. هر دو را جداگانه وارد کنید.','remove':'حذف بازار مورد نظر','market_error':'بازار انتخاب‌شده معتبر نیست. آن را حذف و درخواست را دوباره ارسال کنید.'},
'hi':{
 'goods':'ऑर्डर की आवश्यकताएँ','supplier_goods':'उपलब्ध खेप','contact':'कंपनी और संपर्क','company_country':'कंपनी का देश','product':'उत्पाद','optional':'तकनीकी और वितरण विवरण (वैकल्पिक)','supplier_optional':'खेप के विनिर्देश और दस्तावेज़ (वैकल्पिक)','optional_hint':'उपलब्ध होने पर गुणवत्ता, पैकिंग, परिवहन, वितरण की शर्तें और PDF जोड़ें।','supplier_hint':'उपलब्ध होने पर गुणवत्ता, फसल वर्ष, मूल्य, हैंडलिंग और PDF जोड़ें।','market':'लक्षित बाजार','market_note':'यह चुना गया लक्षित बाजार है, कंपनी का देश या पुष्ट गंतव्य नहीं। दोनों को अलग-अलग दर्ज करें।','remove':'बाजार संदर्भ हटाएँ','market_error':'चुना गया बाजार अमान्य है। इसे हटाकर अनुरोध फिर भेजें।'},
'id':{
 'goods':'Kebutuhan pesanan','supplier_goods':'Lot yang tersedia','contact':'Perusahaan dan kontak','company_country':'Negara perusahaan','product':'Produk','optional':'Rincian teknis dan pengiriman (opsional)','supplier_optional':'Spesifikasi lot dan dokumen (opsional)','optional_hint':'Tambahkan mutu, kemasan, transportasi, ketentuan pengiriman, dan PDF jika tersedia.','supplier_hint':'Tambahkan mutu, tahun panen, harga, penanganan, dan PDF jika tersedia.','market':'Pasar tujuan','market_note':'Ini adalah pasar target yang dipilih, bukan negara perusahaan atau tujuan pengiriman yang terkonfirmasi. Masukkan keduanya secara terpisah.','remove':'Hapus konteks pasar','market_error':'Pasar yang dipilih tidak valid. Hapus lalu kirim ulang permintaan.'},
'vi':{
 'goods':'Yêu cầu đơn hàng','supplier_goods':'Lô hàng sẵn có','contact':'Doanh nghiệp và liên hệ','company_country':'Quốc gia của doanh nghiệp','product':'Sản phẩm','optional':'Thông số kỹ thuật và giao hàng (không bắt buộc)','supplier_optional':'Thông số lô hàng và chứng từ (không bắt buộc)','optional_hint':'Bổ sung chất lượng, bao bì, vận tải, điều kiện giao hàng và tệp PDF nếu có.','supplier_hint':'Bổ sung chất lượng, năm thu hoạch, giá, xử lý và tệp PDF nếu có.','market':'Thị trường quan tâm','market_note':'Đây là thị trường mục tiêu đã chọn, không phải quốc gia của doanh nghiệp hoặc điểm đến đã xác nhận. Hãy nhập riêng cả hai.','remove':'Bỏ thông tin thị trường','market_error':'Thị trường đã chọn không hợp lệ. Hãy bỏ thông tin và gửi lại yêu cầu.'},
'ar':{
 'goods':'متطلبات الطلب','supplier_goods':'الدفعة المتاحة','contact':'الشركة وبيانات الاتصال','company_country':'بلد الشركة','product':'المنتج','optional':'المواصفات الفنية والتسليم (اختياري)','supplier_optional':'مواصفات الدفعة والمستندات (اختياري)','optional_hint':'أضف الجودة والتعبئة والنقل وشروط التسليم وملف PDF إن توفر.','supplier_hint':'أضف الجودة وسنة الحصاد والسعر والتجهيز وملف PDF إن توفر.','market':'السوق المستهدفة','market_note':'هذه السوق المستهدفة التي اخترتها، وليست بلد الشركة أو وجهة التسليم المؤكدة. أدخل البيانات بشكل منفصل.','remove':'إزالة السوق المستهدفة','market_error':'السوق المحددة غير صالحة. أزلها وأرسل الطلب مجدداً.'},
}

@lru_cache(maxsize=1)
def market_aliases():
    # Legacy R006 URLs used localized labels instead of stable IDs. Match only
    # labels from the controlled seven-language catalogue; reject ambiguity.
    aliases={}
    for language in LANGS:
        for market,label in locale(language)['markets_list'].items():
            key=unicodedata.normalize('NFKC',label).strip().lower()
            aliases.setdefault(key,set()).add(market)
    return {key:next(iter(ids)) for key,ids in sorted(aliases.items()) if len(ids)==1}

def h(value):
    return E(str(value),quote=True)

def fields(l,t,supplier=False,market=''):
    c=COPY[l]
    # A page-level market is an explicit visitor journey context only.
    market=market if not supplier and market in MARKETS else ''
    def f(name,label,typ='text',req=False,opts=None,full=False,autofill=''):
        cls='field'+(' full' if full else '')
        attrs=f'name="{name}" id="{name}"'+(' required' if req else '')
        if autofill: attrs+=f' autocomplete="{h(autofill)}"'
        if opts is not None:
            inp=f'<select {attrs}><option value="">{h(t["select"])}</option>'+''.join(f'<option value="{h(v)}">{h(n)}</option>' for v,n in opts)+'</select>'
        elif typ=='textarea': inp=f'<textarea {attrs} maxlength="3000"></textarea>'
        elif typ=='file':
            choose,remove,none,badtype,badsize,kb,mb=FILE_COPY[l]
            inp=(f'<input type="file" {attrs} accept="application/pdf,.pdf">'
                 f'<div class="attachment-ui" data-rfq-file data-empty="{h(none)}" data-bad-type="{h(badtype)}" data-bad-size="{h(badsize)}" data-kb="{h(kb)}" data-mb="{h(mb)}" hidden>'
                 f'<div class="attachment-actions"><button type="button" class="button outline" data-file-pick aria-describedby="attachment-feedback">{h(choose)}</button>'
                 f'<button type="button" class="button outline" data-file-remove disabled aria-describedby="attachment-feedback">{h(remove)}</button></div>'
                 f'<p id="attachment-feedback" class="small muted attachment-feedback" role="status" aria-live="polite">{h(none)}</p></div>')
        else:
            limits=' min="0.01" max="1000000" step="0.01" inputmode="decimal"' if typ=='number' else (' maxlength="240"' if typ in ('text','email','tel') else '')
            inp=f'<input type="{typ}" {attrs}{limits}>'
        helptext=f'<p class="field-help" id="{name}-help">{h(t.get("terms_transport_hint",""))}</p>' if name=='incoterms' and t.get('terms_transport_hint') else ''
        if helptext: inp=inp.replace(f'id="{name}"',f'id="{name}" aria-describedby="{name}-help"')
        return f'<div class="{cls}"><label for="{name}">{h(label)}{" *" if req else ""}</label>{inp}{helptext}</div>'
    def group(title,items):
        return f'<fieldset class="rfq-section full"><legend>{h(title)}</legend><div class="form-grid">{"".join(items)}</div></fieldset>'
    opts=list(t['products'].items())
    pack=list(zip(['bag25','bag50','fibc','pallet','bulk','bottle5','custom'],t['packs']))
    goods=[f('product',c['product'],opts=opts,req=True),f('volume',t['volume'],'number',True),f('location' if supplier else 'destination',t['location'] if supplier else t['port'],req=True,full=True)]
    contacts=[f('company',t['company'],req=True,autofill='organization'),f('name',t['name'],req=True,autofill='name'),f('country',c['company_country'],req=True,autofill='country-name'),f('email',t['email'],'email',True,autofill='email'),f('phone',t['phone'],'tel',autofill='tel'),f('whatsapp',t['whatsapp'],'tel')]
    optional=[f('requirements',t['requirements'],'textarea',full=True)]
    if supplier:
        optional += [f('crop',t['crop']),f('price',t['price']),f('vat',t['vat'],opts=[('yes',t['yes']),('no',t['no'])]),f('cleaning',t['cleaning'],opts=[('yes',t['yes']),('no',t['no'])]),f('rail',t['rail'],opts=[('yes',t['yes']),('no',t['no'])])]
    else:
        optional += [f('packaging',t['pack'],opts=pack),f('transport',t['transport'],opts=list(t['methods'].items())),f('incoterms',t['incoterms'],opts=[(k,k) for k in ['EXW','FCA','FOB','CFR','CIF','CPT','CIP','DAP']]),f('delivery_date',t['date'],'date')]
    optional += [f('message',t['message'],'textarea',full=True),f('attachment',t['attachment'],'file',full=True)]
    errors=dict(t.get('form_errors',{}),market_context=c['market_error'])
    marker='' if market else ' hidden'
    context='' if supplier else (
        f'<input type="hidden" name="market_context" value="{h(market)}">'
        f'<aside class="rfq-market-context full" data-rfq-market-context{marker}>'
        f'<div><p><strong>{h(c["market"])}</strong></p><p class="rfq-market-name" data-rfq-market-label>{h(t["markets_list"].get(market,""))}</p>'
        f'<p class="small muted">{h(c["market_note"])}</p></div>'
        f'<button type="button" class="rfq-market-clear" data-rfq-market-clear>{h(c["remove"])}</button></aside>'
    )
    detail_title=c['supplier_optional'] if supplier else c['optional']
    detail_hint=c['supplier_hint'] if supplier else c['optional_hint']
    detail=f'<details class="rfq-details full" data-rfq-details><summary><span>{h(detail_title)}</span></summary><div class="rfq-details-body"><p class="muted small">{h(detail_hint)}</p><div class="form-grid">{"".join(optional)}</div></div></details>'
    body=context+group(c['supplier_goods'] if supplier else c['goods'],goods)+group(c['contact'],contacts)+detail
    return (
        f'<form class="form-grid rfq-form" data-rfq data-pending="{h(SUBMIT_STATE[l][0])}" data-unconfirmed="{h(SUBMIT_STATE[l][1])}" data-success="{h(t["success"])}" data-error="{h(t["error"])}" data-errors="{h(json.dumps(errors,ensure_ascii=False))}" action="{BASE}api.php" method="post" enctype="multipart/form-data">'
        f'<input type="hidden" name="kind" value="{"supplier" if supplier else "buyer"}"><input type="hidden" name="language" value="{l}"><input type="hidden" name="source" value="">'
        f'<div class="honey" aria-hidden="true"><label>{h(t["select"])}<input name="website" tabindex="-1" autocomplete="off"></label></div>'
        f'{body}<div class="full"><label class="consent"><input type="checkbox" name="consent" value="1" required><span>{h(t["consent"])} <a href="{BASE+l+"/privacy/"}" style="text-decoration:underline">{h(t["privacy"])}</a></span></label></div>'
        f'<div class="full"><button class="button" type="submit">{h(t["submit"])}</button><p class="status-msg" role="status" tabindex="-1" aria-live="polite"></p><p class="small muted">{h(t.get("form_privacy_note",t["note"]))}</p></div></form>'
    )
