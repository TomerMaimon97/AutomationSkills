# Login requirements

Source: the behaviour of the private copy (preprod) and the [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0. Analysed on 2026-12-28.

Covers signing in and out, lockout, session expiry, forgotten passwords and the one-time code (TOTP) step.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| LOGIN-01 | Signing in with a registered email and its password opens the My account page. | `/auth/login`, `POST /users/login` | High | Ready | |
| LOGIN-02 | The API gives the same answer (401, "Unauthorized") for a wrong password and for an unknown email. | `POST /users/login` | High | Ready | |
| LOGIN-03 | After a wrong password, the shop stays on the login page and says "Invalid email or password". | `/auth/login` | Medium | Ready | |
| LOGIN-04 | After three failed sign-ins in a row, the account is locked: further attempts get 423 and a locked-account message, even with the right password. | `POST /users/login`; message also seen on `/auth/login` | High | Ready | |
| LOGIN-05 | A successful sign-in before the third failure sets the failure count back to zero. | `POST /users/login` | Medium | Ready | |
| LOGIN-06 | A locked account stays locked until an administrator unlocks it. | Locked-account message, `POST /users/login` | High | Partly | Q3 |
| LOGIN-07 | Signing out opens the login page, and opening `/account` afterwards leads back to it. | Account menu, `/account` | High | Ready | |
| LOGIN-08 | *Inferred:* after signing out in the shop, the access token used in that session is refused. The documentation says signing out invalidates the token. | API documentation, `GET /users/logout` | High | Ready | |
| LOGIN-09 | An access token is refused with 401 once its 300 seconds have passed. | `POST /users/login` (`expires_in`), `GET /users/me` | High | Ready | |
| LOGIN-10 | When the token has expired, opening another account page renews the session without asking the user to sign in. | `/account/invoices`, `GET /users/refresh` | Medium | Partly | Q4 |
| LOGIN-11 | Requesting a new password for a registered email shows a readable confirmation. | `/auth/forgot-password` | Medium | Partly | Q5 |
| LOGIN-12 | Requesting a new password replaces the account's password at once with one fixed, publicly documented value. | API documentation and `POST /users/forgot-password` | High | Blocked | Q1 |
| LOGIN-13 | *Inferred:* a reset does not give an account a password that registration would refuse. The password rules protect the account however the password was set. | `POST /users/forgot-password`, `POST /users/register` | High | Blocked | Q1 |
| LOGIN-14 | Requesting a new password for an unregistered email is refused, and the shop says the email is invalid. | `/auth/forgot-password`, `POST /users/forgot-password` | Medium | Blocked | Q2 |
| LOGIN-15 | When TOTP is enabled, the right password alone does not sign the user in: the shop asks for a code, and the token returned at that point cannot read the account. | `/auth/login`, `GET /users/me` | High | Ready | |
| LOGIN-16 | A valid current TOTP code completes the sign-in and opens the My account page. | `/auth/login` | High | Ready | |
| LOGIN-17 | A wrong TOTP code is refused with "Invalid TOTP", and the user stays on the login page. | `/auth/login` | High | Ready | |

## Contradictions

- **LOGIN-12 and LOGIN-13:** the documentation and the behaviour agree on a fixed reset password, but it has no capital letter and no symbol, so the registration rules would refuse it.
- **LOGIN-14:** the documentation lists 200, 400, 401 and 403 for a password request. The API answers an unknown email with 422.

## Questions

- **Q1** (LOGIN-12, LOGIN-13): is the fixed reset password intended? Anyone who knows a customer's email can reset that account without proving who they are, and then sign in with the documented value.
- **Q2** (LOGIN-14): which status is right for an unknown email? Should the answer reveal at all that an email is not registered, when sign-in (LOGIN-02) hides it?
- **Q3** (LOGIN-06): does a lock ever end by itself? A password request succeeds for a locked account but does not unlock it. A longer wait was not tested.
- **Q4** (LOGIN-10): for how long may an expired token still be renewed? It worked a few seconds after expiry. No limit is documented.
- **Q5** (LOGIN-11): what should the confirmation say? See LOGIN-DEFECT-02.
- **Q6** (LOGIN-04): should the lock message appear to anyone? It confirms that the email is registered.
- **Q7** (LOGIN-17): do wrong TOTP codes count towards the lock? This was not tested.

## Known defects

All were found on preprod on 2026-12-28.

- **LOGIN-DEFECT-01** (LOGIN-08): signing out in the shop only removes the token from the browser and never calls `GET /users/logout`. To reproduce it, sign in, copy `auth-token` from local storage, sign out, then call `GET /users/me` with it: the answer is 200 instead of 401. Calling `GET /users/logout` directly does invalidate the token.
- **LOGIN-DEFECT-02** (LOGIN-11): after a successful password request, the shop shows the raw text key `page.forgot-password.confirm` instead of a message.
- **LOGIN-DEFECT-03**: `GET /users/refresh` without a token answers 500 with internal error details instead of 401. The shop triggers it when a guest opens `/account`.
- **LOGIN-DEFECT-04** (LOGIN-05): a completed sign-in with a TOTP code does not set the failure count back to zero, so a later wrong password can lock the account too early. To reproduce it, register an account and turn on TOTP, then send `POST /users/login` with: a wrong password twice (401 each), the right password (200, `requires_totp`), the returned token with a valid code (200), a wrong password once (401), then the right password. The last answer is 423, "Account locked", instead of 200. The same steps work with only one wrong password at the start. Found by TC-0027.

## Not covered

- Whether a password request also ends open sessions. The API still accepted an older token after a reset.
- Recovery when the user loses the device that creates TOTP codes, and how to turn TOTP off.
- Limits on sign-in attempts across many accounts or from one address.
- Sign-in through other providers. The API has a `provider` field, but the login page offers none.
- What the page shows when sign-in is slow or the API is down.
