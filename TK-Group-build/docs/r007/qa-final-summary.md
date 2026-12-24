# R007 independent technical/commercial QA

## Candidate identity
Runtime candidate under final/: ZIP SHA-256 2be240e287fdfbc073cc9de66793d4a70a3867ecdcd339c09a516e898c809843; manifest SHA-256 535c21f6d0d581debeca208a9dbba09c63abc813d58549765f85c14a6b1ec0fc. All final local browser tests below use this manifest. The subsequent documentation-only README correction is a separate packaging fingerprint; browser behavior can be carried forward only if executable/served resources are byte-identical. Full exact remote CI remains the release gate.

## Verified exact candidate
- Strict actual renderer: Chromium 134.0.6998.35 and WPE WebKit 27.2; each 105/105 pages (all seven locales, five routes RFQ, suppliers, wheat product, India market and contacts, three widths 320/390/1440) and 84/84 controls. Zero defects/limitations in those selected scenarios; not the full 7560-browser matrix.
- Selector accessible WCAG 2.5.3 axe label-content-name-mismatch: 21/21 Chromium and 21/21 WebKit over all seven locales × 320/390/1440; no DOM modifications. R006 diagnostic baseline failed 9/21 with previous override.
- Commercial journey exact: 9/9 profiles Chromium and 9/9 WebKit (EN/RU/AR × 320/390/1440). Four actual CTA journeys each profile with SKU and source, curated market→product→RFQ preserving market slug, no invented company country/destination, manual language preference/context/hash and actual local submissions verified in SQLite including market context, privacy layout.
- Locale entry: 14/14 actual assertions each engine. Trusted IR, browser locale fallback, manual preference precedence, preservation, crawler and invalid URL/race checks.
- Actual PHP CMS no-JS/JavaScript renderer: both engines PASS. Empty raw 420 localized pages + 2 root URLs byte-exact; unique explicit slots; real admin save and raw HTML SEO/spec/alt/media/document/route/home, actual frontend readback, no-JS visible and static-host fallback, XSS escaping, reset and unpublished denial.
- Visual sample contact sheet qa-final-visual-sample.jpg inspected; RU/AR responsive product and RFQ, no conspicuous overlap/clipping.

## Pre-final evidence
Manifest 00beae7994ec82dc2b9699c99b01f75d7bb5900c1eb47945857cbb02657fbbfe. Static 420 pages, 378 indexed, 420 unique title/description, 21497 internally checked links, 21 central forms, exact 119 product pages and 693 spec fields (99 per locale), 28 maps, no errors. All 21 commercial profiles per engine PASS; exact market→product extension six profiles each engine PASS. Forms actual RFQ/supplier invalid PDF then valid PDF 14/14 each engine, 7/7 database/file readback; buyers and market CTA 6/6 each, 3/3 readback after correcting fixture (actual backend omits absent market_context, not empty key). Final runtime repeat independently passed all 14/14 RFQ/supplier scenarios and 7/7 SQLite/PDF readbacks per engine, and 6/6 buyer/market CTA scenarios and 3/3 SQLite/PDF readbacks per engine. Exact files: qa-final-{forms,inline}-{chromium,webkit}/forms.json. All four reports match final manifest.

## Evidence paths
qa-final-strict-{chromium,webkit}/matrix.json; qa-final-a11y-{chromium,webkit}/selector-a11y.json; qa-final-commercial-{chromium,webkit}/target.json; qa-final-locale-{chromium,webkit}.log; qa-final-cms-{chromium,webkit}.log. All test sources independent in qa-patches/. Production never touched. SQLite disposable localhost, .test email addresses, no real email delivery, no physical iPhone, no production Timeweb host proof or CrUX field data.
