# Register requirements

Source: the behaviour of the private copy (preprod) and the [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0. Analysed on 2026-12-28.

Covers the customer registration form and the API call behind it.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| REGISTER-01 | Submitting the form with valid details creates the account and opens the login page. | `/auth/register`, `POST /users/register` | High | Ready | |
| REGISTER-02 | The new account can sign in with the email and password that were registered. | `POST /users/register`, `POST /users/login` | High | Ready | |
| REGISTER-03 | The answer to a registration does not contain the password. | `POST /users/register` | High | Ready | |
| REGISTER-04 | An empty form is not sent, and every field shows that it is required. | `/auth/register` | Medium | Partly | Q4 |
| REGISTER-05 | An email that already has an account is refused with 409, and the shop says a customer with that email exists. | `/auth/register`, `POST /users/register` | High | Ready | |
| REGISTER-06 | Emails that differ only in upper and lower case count as the same email. | `POST /users/register` | High | Ready | |
| REGISTER-07 | The API refuses a password shorter than 8 characters. | API documentation, `POST /users/register` | High | Ready | |
| REGISTER-08 | The API refuses a password that lacks an uppercase letter, a lowercase letter, a number or a symbol. | API documentation, `POST /users/register` | High | Ready | |
| REGISTER-09 | The API refuses a password known from a data leak and asks for another. | `POST /users/register` | High | Partly | Q5 |
| REGISTER-10 | *Inferred:* when the shop refuses a password, its message states the rule that was broken. A wrong rule stops the user from correcting it. | `/auth/register` | Medium | Ready | |
| REGISTER-11 | A customer can register from the day they turn 18. | API documentation (between 18 and 75 years ago) | High | Blocked | Q1 |
| REGISTER-12 | A customer who has passed the upper age limit of 75 is refused. | API documentation and the API's error message | Medium | Blocked | Q2 |
| REGISTER-13 | The API refuses an email that is not a valid address. | API documentation (email format) | High | Blocked | Q3 |
| REGISTER-14 | The shop does not send an email in the wrong format or a phone number containing letters, and names the field to correct. | `/auth/register` | Medium | Ready | |
| REGISTER-15 | A first name over 40 characters or a last name over 20 is refused with a message naming the limit. | API documentation, `POST /users/register` | Low | Ready | |
| REGISTER-16 | *Inferred:* the register page has no serious or critical accessibility problem under WCAG 2.2, levels A and AA. People who use a keyboard or a screen reader must be able to register. | `/auth/register` | High | Ready | |
| REGISTER-17 | *Inferred:* the new account keeps every detail entered in the form, including the house number. The form requires it, so the customer expects it to be saved. | `/auth/register`, `GET /users/me` | High | Ready | |
| REGISTER-18 | *Inferred:* when the server fails during a registration, the form says that it did not work. Otherwise the visitor cannot tell what happened. | `/auth/register`, seen with a simulated 500 | Medium | Partly | Q7 |

## Contradictions

All compare the documentation with the behaviour of the API on 2026-12-28.

- **REGISTER-11:** the documentation allows a birth date 18 years ago. The API refused 2008-12-28, the customer's 18th birthday, and accepted 2008-12-27.
- **REGISTER-12:** the documentation sets 75 years as the limit, and the error message says the customer must be younger than 75. The API accepted 1950-12-27, which makes the customer 76. It refused 1920-01-01.
- **REGISTER-13:** the documentation gives the field an email format. The API created an account with the email `abc`. The shop's own form refuses it.

## Questions

- **Q1** (REGISTER-11): may someone register on their 18th birthday?
- **Q2** (REGISTER-12): what is the exact upper limit, and is a customer aged 75 allowed? Why is there one at all?
- **Q3** (REGISTER-13): should the API check the email format itself, or rely on the form?
- **Q4** (REGISTER-04): which fields are required? The form requires all of them, while the API requires only names, email and password.
- **Q5** (REGISTER-09): what should happen when the leaked-password list cannot be reached? Which list is used is not documented.
- **Q6** (REGISTER-14): should the API refuse a phone number with letters? It accepted `abc`, and the documentation gives only a length.
- **Q7** (REGISTER-18): what should the form say when the server fails?

## Known defects

Found on preprod on 2026-12-28.

- **REGISTER-DEFECT-01** (REGISTER-10): the form says a password needs at least 6 characters, although the limit is 8. To reproduce it, fill the form with valid details and a 6-character password such as `Aa1!ab`: it is refused with that message.
- **REGISTER-DEFECT-02** (REGISTER-10): a password without a symbol, such as `Aa1bcdefg`, is refused as having invalid characters. The message does not say that a symbol is missing.
- **REGISTER-DEFECT-03** (REGISTER-16): the button that shows or hides the password has no accessible name, so a screen reader cannot say what it does. axe rule: `button-name`. To reproduce it, scan `/auth/register` with axe.
- **REGISTER-DEFECT-04** (REGISTER-16): the list of password rules contains another list directly, where only list items are allowed, so a screen reader may announce it wrongly. axe rule: `list`. To reproduce it, scan `/auth/register` with axe.
- **REGISTER-DEFECT-05** (REGISTER-17): the house number is required but lost. To reproduce it, register through the form with house number 1. The request to `POST /users/register` does not contain it, and `GET /users/me` returns an empty one.
- **REGISTER-DEFECT-06** (REGISTER-18): the form shows nothing when the server fails. To reproduce it, answer `POST /users/register` with a simulated 500 and submit valid details: the page stays as it was, without a message, and the browser console shows "fieldErrors.join is not a function".

## Not covered

- Confirming the email address. No such step was seen.
- Consent to terms or to the use of personal data, although the form collects a birth date, an address and a phone number.
- The longest password allowed. 41 characters were accepted.
- Address suggestions from the postcode, including when that lookup is slow or fails.
- Limits on how many accounts one visitor may create.
