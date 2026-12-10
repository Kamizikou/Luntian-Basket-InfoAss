# Email OTP and account setup

Authentication now uses the Python standard-library server and SQLite (PDF option 2). All accounts, including admins, must pass a six-digit email OTP after the password check. OTPs are generated and checked server-side, expire after five minutes, are single-use, and are never shown in the page or terminal. Wrong entries show “Wrong code, please try again.”

## Start locally

1. Install Python 3.10 or newer.
2. The local `.env` is prefilled with the requested admin seed. Fill in `LB_GMAIL_ADDRESS` and `LB_GMAIL_APP_PASSWORD`. If `.env` is missing, copy `.env.example` to `.env` and set the admin email/password there as well.
3. In the Gmail account used as the sender, enable Google 2-Step Verification and create an App Password. Put the sender address in `LB_GMAIL_ADDRESS` and the 16-character App Password in `LB_GMAIL_APP_PASSWORD`. Do not use your normal Gmail password or commit `.env`.
4. Start the app from this directory with `python server.py`, then open `http://localhost:8000`.

No OTP is sent if Gmail SMTP is not configured or email delivery fails; login displays a setup/delivery error instead of accepting a local demo code.

## Accounts and admin access

On first start, the server creates `luntiang_basket.sqlite3` and seeds the admin email/password configured in `.env` (the requested NTC account is prefilled there). Change that password after first login. The seed runs only when the database does not already contain that email. Account type changes are available at **Accounts / Roles** in the admin portal; regular users are blocked from `/admin` and `/admin.html` by the server, not just hidden by the page.

To access the administrator sign-in, go to `http://localhost:8000/admin`. It opens a separate **Luntiang Basket Administration** login page with no signup option. Customers use the regular storefront/login and cannot promote themselves; the server rejects users at the admin login endpoint. Admin promotion and demotion are server-side account updates.

## Out-of-band device note

The sign-in screen instructs users to read the OTP on a separate device, consistent with the PDF's No Same-Device/out-of-bounds option. Email OTP cannot technically prove which physical device opened an inbox; the out-of-band device rule is a user/security policy. Do not open the mailbox on the login workstation when following that policy.

For access beyond this machine, deploy behind HTTPS and set `LB_HOST` appropriately (never expose the development HTTP server directly to the internet). The default bind is localhost.
