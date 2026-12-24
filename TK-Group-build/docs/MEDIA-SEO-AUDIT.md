# Independent R005 media and SEO audit of R004 baseline

Baseline package locally reconstructed from the exact R004 source: 420 localized pages; 378 sitemap entries and 42 explicitly noindexed pages. Evidence: seo-r004-results.txt and contact-sheet.jpg (offline). This audit does not represent physical-device acceptance or deployment.

## Verified defects and corrections

| Severity | Original evidence | Correction delivered/state |
|---|---|---|
| P1 | R004 wagon.webp is an American horse-drawn covered wagon, with people, not a railway freight wagon | Actual RZD covered railway wagon, filename unchanged, Commons author and public domain license recorded |
| P1 | Bag.webp contains branded retail rice sacks | Actual unbranded stacked maize sacks as generic packaging illustration, CC BY-SA 4.0 and author/source recorded |
| P1 | Truck.webp illustrates stacked overloaded retail sacks, not professional grain transport | Actual grain truck loading at Berrigan (Australia), CC BY 3.0, author/source recorded, not claimed as company operation |
| P1 | R004 map endpoint segments cross land and may suggest actual route although note disclaims it | Marker-only map and explicit potential-destination disclaimer passed to design/content/QA ownership |
| P1 | No gondola illustration despite conditional requirement for bulk-bag gondola loading | Actual RZD gondola added, public domain. Empty wagon must be paired with FIBC visual and conditional language, not represented as actual loaded transport |
| P2 | 1,967 image references lacked dimensions and srcset; existing seven crops are only 182–504px wide | 37 optimized downsampled 480/800-width variants and image-dimensions.json delivered. No fabricated larger versions. Generator integration assigned to design owner |
| P2 | Oil picture is generic narrow bottle; capacity cannot be authenticated as 5L; no reliable unbranded 5L product image found | Use generic illustrative bottle caption, disclose that capacity and exact packaging/photo subject to confirmation. Exact 5L image remains evidence limitation |
| P2 | Generic photos repeated for grade variants; actual wheat/pea/oil grade and specifications cannot be visually authenticated | Keep product-specific generic visual and explicit photo disclaimer; authentic grade/lot photo requires supplied commercial or lab evidence |
| P2 | 105 pages skipped heading level from H1 to H3 | Sent to generator owner; verify corrected build |
| P2 | 12 duplicate title groups across 33 pages, mainly shared Latin country names across languages; 8 meta descriptions >160 chars | Locale-aware SEO copy review recommended, not a demonstrated ranking failure; descriptions already unique |
| P2 | Only Organization JSON-LD present on 420 pages | BreadcrumbList and product schema without fabricated offers/ratings recommended; no fake ratings/price/sales |
| BLOCKED | /TK-Group/robots.txt is a subdirectory information file, does not control domain crawlers | Real domain robots and Search Console index status require owner-side confirmation; sitemap exists |
| BLOCKED | Historical AI-generated assets have project attribution but no authenticated actual facility, shipment or batch | Retain illustrative disclosure; cannot validate real site, ownership or physical technical correctness from generated image |

All original canonical 27 image files had manifest entries and distinct SHA256. New photos are visually inspected and sourced under commercial-compatible licenses. Each derived WebP variant inherits original attribution and applicable license. No people visible in the four new assets. Original media baseline contact sheet includes obvious defects despite prior automated checks; visual checks are not interchangeable with structural checks.

## Reproducible structural checks

`python audit_seo.py`: 420 locale documents parsed; all 420 one H1; 0 internal same-site broken links/anchors, 0 invalid canonical/hreflang/OG image URLs, 0 missing ALT, 0 duplicate descriptions. 378 correctly indexed URLs; all 42 noindex pages excluded sitemap; no extra sitemap URL. Noindex groups: credits, privacy, products/other-oilseeds, markets/saudi-arabia, markets/turkey, markets/china, each 7 languages. Maintain utility noindex and avoid claiming generic pages deserve indexing solely because of page count. Google index status is not measured by local sitemap tests.

## Files intended for integration

Copy ONLY these from overlay/assets/img/ into the working repository's corresponding overlay:
- wagon.webp, gondola.webp, bag.webp, truck.webp
- credits.json (canonical source/license ledger)
- image-dimensions.json and 37 *-480.webp / *-800.webp responsive derivatives.

No production changes or GitHub mutations performed by this audit.

## Final integration supplement
The interim truck image was replaced at integration with the more legible CC0 original Grain_hopper_trailer_01.jpg (Wikideas1, Wikimedia Commons, original source and direct license verified by the media reviewer). It depicts a loaded grain trailer, not equipment owned by TK GROUP. The truck WebP and both size derivatives were copied with matching dimensions; credits.json is authoritative for shipped assets.

## Финальный медиа-допроход R005f

Независимый визуальный аудит после полной браузерной матрицы выявил недостаточную резкость старого изображения зерновой категории (504×166) и неприемлемое соответствие узкой маркированной бутылки (316×960) формату 5 л. Поиск Commons, Flickr CC, Pexels/Pixabay и мультиязычных запросов не дал подтверждённого небрендированного фото подсолнечного масла именно в 5 л таре. Фото другого масла, розничные марки и неподтверждённую ёмкость исключили. Оба старых файла удаляются на стадии сборки. Категория зерна использует уже лицензированную чёткую фотографию зёрен; категория масла — нейтральное публично-доступное фото самого продукта; карточка 5 л и упаковка — собственная схематичная графика, в семи языках явно отмечена как не являющаяся фотографией. Фактическая тара/этикетка подлежат подтверждению по заказу. Исходная SVG-схема хранится в source/illustrations, WebP поставляются в трёх размерах. Это не синтетическая фотография и не доказательство наличия продукции.
