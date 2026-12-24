# TK GROUP EXPORT — R001
Packaging-only branch; never merge or deploy as a replacement of PRAMIO's public_html. ZIP root is TK-Group/. Extract ZIP to hosting public_html. Public domain deployment remains manual and subject to review.

Rebuild: unzip package here, then `python3 source/build.py`. Verify `python3 source/test_static.py`; PHP smoke test: `bash source/smoke_php.sh` (PHP 8.2+, PDO SQLite). The ZIP contains actual source PHP, CSS and JS, local images, 420 generated localised routes; source generator remains here. No secrets or real customer requests. See TK-Group/ops/README.md for server instructions.
