# Account requirements

Source: the behaviour of the private copy (preprod) and the [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0. Analysed on 2026-12-28.

Covers the signed-in area: profile, password, favourites, invoices and messages. Access between users was checked with two accounts made for this analysis.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| ACCOUNT-01 | Without a valid token, the API refuses the profile, favourites, invoices and messages with 401. | `GET /users/me`, `/favorites`, `/invoices`, `/messages` | High | Ready | |
| ACCOUNT-02 | A customer can change their phone number on the profile page, and the new number is still there after a reload. | `/account/profile` | Medium | Ready | |
| ACCOUNT-03 | *Inferred:* saving the profile leaves details the user did not change as they were. The user has not asked to change them. | `/account/profile` | High | Ready | |
| ACCOUNT-04 | A customer can neither read nor change another customer's profile. | `GET`, `PUT` and `PATCH /users/{userId}` | High | Ready | |
| ACCOUNT-05 | Changing the password needs the current password. A wrong one is refused with a message. | `/account/profile`, `POST /users/change-password` | High | Ready | |
| ACCOUNT-06 | A new password must meet the registration rules, match its confirmation and differ from the current one. | `POST /users/change-password` | High | Ready | |
| ACCOUNT-07 | After a password change, only the new password signs in. | `POST /users/change-password`, `POST /users/login` | High | Ready | |
| ACCOUNT-08 | After changing the password in the shop, the user sees a confirmation and is sent to the login page. | `/account/profile` | Medium | Ready | |
| ACCOUNT-09 | A product added to favourites appears on the user's favourites page and can be removed there. | Product page, `/account/favorites` | Medium | Ready | |
| ACCOUNT-10 | Adding the same favourite twice is refused, and the shop says it is already in the list. | Product page, `POST /favorites` | Low | Ready | |
| ACCOUNT-11 | *Inferred:* a customer cannot read a favourite that belongs to someone else. The list shows only the user's own. | `GET /favorites/{favoriteId}` | High | Ready | |
| ACCOUNT-12 | A customer sees and finds only their own invoices, and opening another customer's invoice answers 404. | API documentation, `GET /invoices`, `/invoices/search`, `/invoices/{invoiceId}` | High | Ready | |
| ACCOUNT-13 | A customer's message list contains only their own messages, and opening another customer's message does not reveal it. | API documentation, `GET /messages`, `GET /messages/{messageId}` | High | Partly | Q2 |
| ACCOUNT-14 | *Inferred:* a customer cannot reply to another customer's message. They are not allowed to see it either. | `POST /messages/{messageId}/reply` | High | Ready | |
| ACCOUNT-15 | *Inferred:* a customer cannot change the status of another customer's message. They are not allowed to see it either. | `PUT /messages/{messageId}/status` | High | Partly | Q1 |

## Contradictions

None that block a requirement. Where the behaviour breaks a requirement, it is listed under Known defects.

## Questions

- **Q1** (ACCOUNT-15): who may change a message's status, and what should a refusal look like? The documentation names no role.
- **Q2** (ACCOUNT-13): what should the API answer for someone else's message? It answers 200 with an empty list, while invoices answer 404.
- **Q3** (ACCOUNT-07): should a password change end the user's other sessions? A token issued before the change still worked afterwards.
- **Q4** (ACCOUNT-02): may a customer change their email? The profile page shows it as read-only, but the API lets them, and it accepted `abc` for one account.
- **Q5** (ACCOUNT-12): is an invoice PDF also private? None had been created, so the download gave both customers the same answer. This was not proven either way.

## Known defects

All were found on preprod on 2026-12-28. A and B are two ordinary customers.

- **ACCOUNT-DEFECT-01** (ACCOUNT-14): A can reply to B's message. To reproduce it, send a message as B, then call `POST /messages/{messageId}/reply` as A: the answer is 201.
- **ACCOUNT-DEFECT-02** (ACCOUNT-15): A can set the status of B's message with `PUT /messages/{messageId}/status`. B then sees it as `RESOLVED`.
- **ACCOUNT-DEFECT-03** (ACCOUNT-11): A can read B's favourite with `GET /favorites/{favoriteId}`, including B's user ID.
- **ACCOUNT-DEFECT-04** (ACCOUNT-03): saving the profile page erases the house number, which the page does not show. To reproduce it, register with a house number, change the phone number on the profile page, save, then call `GET /users/me`: the house number is empty.
- **ACCOUNT-DEFECT-05** (ACCOUNT-11): when A deletes B's favourite, the API answers 204 as if it had worked. The favourite is kept, so only the answer is wrong.
- **ACCOUNT-DEFECT-06**: changing the email through the API to one already in use answers 403 with the database error, including table and server names.

## Not covered

- Creating invoices and downloading their PDFs, which belong to checkout.
- Turning TOTP on and off from the profile page. Signing in with it is in the Login requirements.
- Closing an account, or exporting or deleting personal data.
- Long lists: how favourites, invoices and messages are split into pages.
- What the pages show when a request is slow or fails.
