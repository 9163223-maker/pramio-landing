# R009: public commercial UX
Base: R008, remote commit 502a47c8984ef3836b1286fcdd9f8370cb02b778. R008 is already deployed; production is not modified by this package.

## Changes and rationale
- Catalogue: search aliases originate from the canonical 17-product catalogue and seven existing locale dictionaries. Unicode normalization supports Latin accents, Cyrillic ё, Persian/Arabic letter variants and optional Arabic marks. Each alias is evaluated independently to avoid cross-language false matches. Added localized result count and clear/reset with keyboard focus. Without JavaScript, the full catalogue remains accessible.
- RFQ/supplier and inline forms: localized PDF selector, filename and size, remove action, basic client-side size/type checks (server validation remains authoritative). Freeze editable controls only after taking the exact submission snapshot; restore the input state on errors and retain unknown-result deduplication. Successful submissions reset the form. Native file input remains usable without JavaScript.
- Language: Russian root, SEO x-default and fallback on absent/invalid country determination. A manual saved language takes first priority; the primary Russian browser language takes precedence over foreign exit IP (VPN), then known country detection, then Russian fallback. No language-dependent external redirect.
- Map: localized instructions explicitly indicate selection via map or list; no new route claims or geometry changes.
- Build hygiene: generate the administrator login release label and shared CSS cache key from the existing canonical release identifier; administrator functionality and credentials are unchanged.
- No extra commercial claims, public email, external assets, product or SEO routes. Legal data, routes, pricing scope and brand are preserved.

## Acceptance
Local new UX checks: Chromium 10/10, WebKit 10/10; independent design/flow review identified the pending-edit problem. Seven-language search, no-JS fallback, invalid file prevention, pending freeze, failure retention and real local retry/reset. Full CI must pass against exact R009 manifest before distribution.
R008 live test accepted RFQ-20261224-D5C107B771. Production mail delivery and administrative readback deferred by owner; no new production submission or admin login in R009. Physical iPhone still requires device validation.
