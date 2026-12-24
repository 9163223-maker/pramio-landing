# Independent brand and first-screen audit TK GROUP EXPORT R005

## Scope/evidence

Read-only public-site cloud Chromium, actual 1363×936 desktop viewport, direct homepage and language-menu transition EN → RU, no account access and no production writes. Observed CSS `/TK-Group/assets/style.css?v=R003` in both languages. Public baseline therefore R003-marked, not demonstrably R004 even if repository HEAD R004. New design candidate checked locally at its generator and generated HTML/CSS/assets; direct local Chromium launch attempted twice (including isolated temporary HOME and escalated execution), fails with `process_singleton_posix.cc: socket() failed: Operation not permitted`. Candidate screenshot status BLOCKED, not PASS. Cloud tab preserved as baseline evidence.

## Baseline findings

| Finding | Severity | Evidence | R005 candidate disposition |
|---|---|---|---|
| Synthetic circle TK plus uppercase GROUP rather than approved historical lockup | P1 | EN/RU screenshots and markup `<span class="mark">TK</span><span class="brand-name">...` | Correct historical silhouette assets supplied and integrated |
| Decorative glyphs (Unicode ↗ CTAs, ◎ and ▾ language, '+' accordions) | P1 | Screenshot/AX confirms arrows, decorative language selector and accordion text; source review required across all UI | Generator uses CSS chevron, SVG menu, CSS step +/-; specific exhaustive Unicode gate remains QA team's scope |
| First-screen hierarchy: catalogue brightest, quote secondary, logistics third button; repeated brand and repeated tagline | P1 conversion | EN screenshot gold Explore products, two outlines; topbar and headline duplicate tagline | RFQ now gold first, catalogue outline second, no third CTA, plain hero h1 and intro |
| Hero photo reads as actual facilities/equipment without qualification | P1 commercial | Full-bleed photo shows combine/elevator/train and no immediate photo status label | Figure caption explicitly localized "illustrative" |
| RU headline occupies three lines on desktop, full catalog heading alone below first fold | P2 | 1363×936 RU screenshot shows 3 title lines; first catalog images below fold | HERO split grid + responsive typography, but unresolved width risk below |
| Floating WhatsApp occupies lower-right content | P2 | Persistent capsule overlays catalogue oil card at visible bottom | Candidate appears only ≥1460px; not a global overlapping bubble anymore; verify large desktop |

## Candidate evidence and checks

- Brand assets generated/copy staged are exact hashes in BRAND-PROVENANCE.md. Files in candidate assets hash-match byte-for-byte. No arbitrary image-generated logo.
- Canonical brand component in build.py gives link to current language homepage, img width=151/height=78 alt="TK GROUP EXPORT", light header variant and dark footer variant. CSS uses actual ratio auto width, 52px desktop, 42px mobile, 38px ≤360, 58px footer, max-width130px; no clipping/forced stretch at those sizes by source. Actual browser dimensions still need verification.
- Favicon preview at 16px recognizable original top glyphs TK; subordinate group text naturally tiny. No invented monogram, no unrelated symbol. Since favicon filename is unchanged across R003 and R005, recommended `?v=R005` cache bust in all template surfaces (especially admin). Header/footer image names are new and have no legacy cache conflict.
- Hero uses two columns with distinct photographic figure and illustration caption, RFQ first in gold / catalogue secondary outline; category strip below; localized markup. Accessible name on brand correctly represents business direction and parent brand in Latin text, consistent in RTL.
- **Potential P1 responsive issue, concrete glyph-width evidence, not runtime-confirmed**: 320px content area 288px; CSS 1.62rem ≈25.92px Cyrillic headline. At 26px PIL glyph measure of “Сельскохозяйственная” minus .025em tracking estimates Liberation Sans Bold 286.8px, Inter Bold 295px, Noto Sans Bold 301.2px. Browser font fallback may overflow. Near 1061px, 2-column hero activates; width left half ~465–475px while ~44.6px text can exceed 490px. Reduce responsive heading sizing and/or delay two-column breakpoint for RU; validate with actual Range metrics in both Chromium and WebKit. Do not insert arbitrary line breaks or hide overflow.
- Desktop full nav only ≥1460; 1440 standard desktop gets hamburger. It is functionally valid if tested, but hiding all navigation may impair B2B discoverability when English fits. Consider width/language-aware breakpoint after measuring actual fit, or keep only most important nav destinations visible. No forced overflow.
- One minor duplication: above 760px header RFQ button and immediate hero RFQ. Common conversion pattern; can retain unless standard discourages it. At mobile menu and hero both RFQ are discoverable.

## Qualitative assessment

Observed old baseline is ~6.5/10 for brand/first-screen hierarchy: industry-relevant photo and clear copy, but synthetic identity, generic serif display, deprecated glyphs, unclear primary conversion action, and lack of image qualification. Brand vector fidelity acceptance 9.5/10 independently measured (mask IoU 98.64% against historical source; exact logos structurally preserved). R005 candidate concept strongly improves underlying issues; visual/UI score cannot honestly be certified above 9/10 without actual candidate Chromium/WebKit screenshots, especially narrow and intermediate RU/RTL. Physical iPhone remains a separate required manual check.
