"""Public catalogue UX. Alias index comes from existing translated catalogue names only."""
from functools import lru_cache
import json
from html import escape
from content import CATS, LANGS, locale

COPY={
'en':('Try coriander or chickpeas','Clear','Showing {n} of {total} products'),
'ru':('Например, кориандр или нут','Очистить','Показано товаров: {n} из {total}'),
'fa':('مثلاً گشنیز یا نخود','پاک کردن','نمایش {n} از {total} محصول'),
'hi':('जैसे धनिया या चना','साफ़ करें','{total} में से {n} उत्पाद दिख रहे हैं'),
'id':('Contoh: ketumbar atau kacang arab','Hapus','Menampilkan {n} dari {total} produk'),
'vi':('Ví dụ: hạt mùi hoặc đậu gà','Xóa','Hiển thị {n} trên {total} sản phẩm'),
'ar':('مثلاً الكزبرة أو الحمص','مسح','عرض {n} من {total} منتج'),
}

def h(x):return escape(str(x),quote=True)

@lru_cache(maxsize=None)
def search_aliases(key):
    category=next(c for c,keys in CATS.items() if key in keys)
    # No guessed HS codes or quality claims. All names are catalogued translations.
    return json.dumps(list(dict.fromkeys([key.replace('-',' '),*(locale(l)['products'][key]+' '+locale(l)['pages'][category] for l in LANGS)])),ensure_ascii=False)

def search_markup(lang,t):
    placeholder,clear,count=COPY[lang]
    return (f'<div class="searchbar" data-catalog-search data-count-template="{h(count)}" hidden>'
            f'<label for="product-search" class="small">{h(t["search"])}</label>'
            f'<div class="catalog-search-row"><input id="product-search" type="search" placeholder="{h(placeholder)}" autocomplete="off" enterkeyhint="search" aria-describedby="product-search-count">'
            f'<button class="button outline catalog-clear" type="button" data-catalog-clear disabled>{h(clear)}</button></div>'
            '<p id="product-search-count" class="small muted catalog-result-count" role="status" aria-live="polite"></p></div>')
