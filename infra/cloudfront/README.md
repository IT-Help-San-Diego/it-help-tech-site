# CloudFront security headers

- **csp-policy-v1.json** — canonical policy (`security-headers`, ID `521afb15-34af-416e-980a-f5bf48c8f71e`: CSP + HSTS + nosniff + referrer-policy + permissions-policy + `CORP: same-origin` + `COEP: credentialless`).  
- **csp-policy-signatures-v1.json** — policy for hosted email-signature + animation pages (`security-headers-signatures`, ID `f87acc66-f75e-44e5-bbbb-8c9d45a3824a`: allows inline styles).  
- **csp-policy-images-v1.json** — policy for public image assets under `/images/*` (`it-help-images-headers`, ID `70577fbd-9def-481e-a7b3-73f993f35492`: `CORP: cross-origin` + `COEP: unsafe-none` so iMessage, Slack, Discord, and webmail link-preview/signature fetchers can load OG and signature PNGs without relaxing document isolation on `/`).  
- **strip-server-header.js** — canonical `viewer-response` CloudFront Function (`strip-server-header`) attached to `EQ3CZ9QIS55YX`: deletes `Server` and defaults `Cross-Origin-Resource-Policy: same-origin` **only when absent**, preserving `/images/*`'s explicit `cross-origin`.  
- **csp-policy-v0.json** — baseline snapshot of the CSP before automation changes (for easy rollback).  
- **generate_policy.py** — regenerates CSP hashes from `public/**/*.html`.  
- **update_policy.sh**   — regenerates site CSP hashes, merges in existing CloudFront hashes, then idempotently pushes (fetches current ETag first).
- **update_policy_signatures.sh** — regenerates signature-page CSP hashes and updates the signatures policy (requires `POLICY_ID_SIGNATURES`).
- **restore_policy.sh**  — restores the CloudFront policy from a specific JSON file (defaults to `csp-policy-v0.json`).

## Refresh workflow
1. Build the site so `public/` is current (same as deploy): `zola build`  
2. Update the **site** policy: `./update_policy.sh`  
3. Update the **signature-pages** policy (optional): `POLICY_ID_SIGNATURES=... ./update_policy_signatures.sh`  
4. Invalidate CloudFront: `aws cloudfront create-invalidation --distribution-id EQ3CZ9QIS55YX --paths "/*"`

## Split policies (live on `EQ3CZ9QIS55YX`)
To keep a strict CSP + `CORP: same-origin` on the main site **and** keep hosted signature pages and social/email image previews working:

1. Default behavior (`*`) → `security-headers` (`521afb15-34af-416e-980a-f5bf48c8f71e`, `csp-policy-v1.json`).
2. `ithelp-logo-sig-*` and `ithelp-anilogo.html` → `security-headers-signatures` (`f87acc66-f75e-44e5-bbbb-8c9d45a3824a`, `csp-policy-signatures-v1.json`).
3. `/images/*` → `it-help-images-headers` (`70577fbd-9def-481e-a7b3-73f993f35492`, `csp-policy-images-v1.json`), serving `Cross-Origin-Resource-Policy: cross-origin` and `Cross-Origin-Embedder-Policy: unsafe-none`.
4. All behaviors attach `viewer-response` function `strip-server-header` (`strip-server-header.js`), which strips `Server` and leaves any explicit `cross-origin-resource-policy` header intact.
5. `verify-live-headers.sh` asserts both `CORP: same-origin` on HTML documents and `CORP: cross-origin` on `/images/og-home.png` + `/images/tetrasemaphore-metacognitive.png` after every deploy.

## Rollback workflow
- Restore the pre-automation policy: `./restore_policy.sh ./csp-policy-v0.json`
