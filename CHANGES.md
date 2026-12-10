# Project Changes

This file summarizes the changes made to the Luntiang Basket project during this work.

## Account signup and login

- Added a phone-number field to customer signup, alongside full name, email, and password.
- Added server-side validation for email format, phone number, required name, and minimum password length.
- Removed the sample/simulation customer and administrator credentials from the customer login page.
- Customer accounts are now stored in a server-side SQLite database instead of relying on browser local storage for authentication.
- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes; plaintext account passwords are not stored in the database.
- Added an email OTP step after password verification. A code is sent to the email address associated with the account that is signing in.
- OTPs are generated and verified on the server, expire after five minutes, allow a limited number of attempts, and are not displayed in the browser or printed to the server terminal.
- The OTP screen tells users to retrieve the code on a separate device, following the selected out-of-band authentication approach.
- Incorrect codes display “Wrong code, please try again.”

## Separate administrator portal

- Added [admin-login.html](./admin-login.html), a separate administrator sign-in page branded **Luntiang Basket Administration**.
- The administrator sign-in page has no signup option and requires email OTP verification.
- Visiting `/admin` opens the administrator sign-in page when the visitor is not signed in as an administrator.
- Server-side checks protect both `/admin` and `/admin.html`; a customer account cannot gain administrator access by changing browser storage or using the admin sign-in endpoint.
- The customer login endpoint rejects administrator accounts and directs them to the administrator sign-in page.
- The initial administrator account is configured through the local environment file and seeded into SQLite the first time the server starts. Secret values are intentionally not recorded in this changelog.
- Added an **Accounts / Roles** area in the admin portal to view stored accounts and set each account type to **User** or **Admin**. These changes are saved server-side.
- Admin role changes take effect in server-side access checks, including for existing sessions.

## Email and server setup

- Added [server.py](./server.py), a Python standard-library HTTP server providing account, OTP, session, and administrator-role endpoints, and serving the project pages.
- Gmail SMTP is used as the OTP sender. `LB_GMAIL_ADDRESS` identifies the sender account; `LB_GMAIL_APP_PASSWORD` supplies that account’s Google-generated App Password. OTPs go to the signing-in user’s registered address.
- Added [.env.example](./.env.example) as a configuration template and [.gitignore](./.gitignore) entries for `.env`, the SQLite database, and Python cache files.
- Added [AUTH_SETUP.md](./AUTH_SETUP.md) with local startup, Gmail App Password, administrator access, and out-of-band authentication instructions.
- The server binds to localhost by default. Network deployment requires an HTTPS front end/reverse proxy; the development HTTP server should not be exposed directly to the internet.

## Storefront, privacy, and presentation

- Updated the storefront account flow to use the server-backed signup/login path rather than creating browser-only authentication accounts.
- Storefront logout now also invalidates the server-side login session.
- Removed visible Admin links from the storefront navigation; administrators can use the `/admin` path.
- Updated [privacy.html](./privacy.html) to describe server-side account storage and browser-stored storefront demo data more accurately.
- Updated [style.css](./style.css) so the customer signup full-name input uses the same styling as the other text fields, and added telephone-input styling.

## Configuration and behavior notes

- Email OTP delivery will fail with a setup/delivery message until the sender address and valid Gmail App Password are configured locally.
- The separate-device instruction is a security policy for users. Email OTP by itself cannot prove which physical device opened the mailbox.
- Account/session authentication is server-backed; storefront order and demo data continue to use the project’s browser-side storage behavior.
