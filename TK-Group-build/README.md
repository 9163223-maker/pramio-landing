# TK GROUP EXPORT R006 FULL

Packaging branch only: `packaging/tk-group-export-r001-2026-12-24`. Production and main are never changed by the build.

The package reconstructs the full site from the immutable R001.1 base ZIP (verified Git blob), applies the tracked overlay, regenerates all declared locale routes, builds a SHA-256 manifest, checks every packed file, and writes `TK-GROUP-EXPORT-R006-FULL-UNZIP-PUBLIC_HTML.zip`. Use a clean disposable checkout; the build refuses to overwrite an existing extracted site. No private database, configuration, uploaded documents, keys, or archive of the original corporate card may be shipped.

Run from `TK-Group-build/`:

    python3 source/package.py
    python3 source/test_static.py
    bash source/smoke_php.sh
    node --check TK-Group/assets/app.js

For browser QA use the workflow's pinned Playwright engines and PHP 8.2/PDO SQLite, with a fresh **private** directory outside the document root. Both Chromium and WebKit are required; software WebKit is not a physical iPhone. See audit evidence and limitations in the R005 acceptance journal (GitHub issue #4); do not treat a structurally valid archive as production acceptance.

The owner must perform the deployment and run Timeweb host preflight. Existing SQLite/private uploads/config are preserved outside the public ZIP.
