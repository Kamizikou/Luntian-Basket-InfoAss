# Luntiang Basket v4

## Flow
index.html (Get Started) -> login.html (log in / sign up) -> shop.html (customer) or admin.html (administrator)
Shop and admin pages redirect to login.html when there is no session. A customer who opens admin.html is bounced
and the attempt is logged as access_denied. Admin accounts can't be created via sign up.

## Run it
Windows/VS Code: right-click index.html -> Open with Live Server (or the "Go Live" button), or run `py -m http.server 8000`
and open http://localhost:8000/index.html. Use one origin (localhost or 127.0.0.1) for all pages so they share data.

## Sample accounts
| Role | Email | Password |
|---|---|---|
| Customer | user@luntiangbasket.test | UserDemo-2026! |
| Administrator | admin@luntiangbasket.test | AdminDemo-2026! (then the 6-digit simulated MFA code shown on screen) |
Two sample orders are created for the customer on first load; both use Cash on Delivery.
New sign-ups are always customers.

## Admin POV
The administrator account opens the Web/DB Administrator view. The "View as (simulation)" dropdown switches to
Support, Warehouse, Finance, HR, or SOC views to demonstrate Table 3.1 least privilege. Locked tabs show 403 and log access_denied.
Audit/SIEM, incidents (72-hour NPC clock), inventory, and backup/restore drill are as in v3.

## Security fixes from v3 remain
PBKDF2 salted hashes, lockout after 5 failures, XSS-safe toasts, validated cart, consent checkboxes, Privacy Notice,
CSP and pinned CDNs. Known limits: client-side only, plaintext PII in localStorage, no SRI hashes.
Reset all demo data: DevTools -> Application -> Local Storage -> Clear.

## Manuscript corrections (apply in your .docx source)
1. 4.1: "Seven risks scored Critical" -> "Eight" (R-01 to R-08).
2. Residual 5 is Medium under your 3.4 rubric. Change R-01 and R-08 residual to "5 (Med)" and the sentence to "Low (4) or Medium (5 to 6)", or change the rubric.
3. Storefront RPO is 15 min in Table 4.3 but 3.10 ships logs hourly. Reconcile.
4. Asset IDs differ between R-10 and Table 4.3 (AST-12, AST-06, AST-10). Reconcile with Appendix B.
5. Add PAM, SOC, NAS, WAL, FIDO2, SOAR, ZTNA, CDE to the acronym list.
6. 3.7: "annual quarterly-segmented SETA calendar" -> "annual SETA calendar segmented by quarter".
7. Describe the website as a prototype and list the known limits so the manuscript matches what was built.
