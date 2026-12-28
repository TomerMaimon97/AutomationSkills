# Contact test plan

Requirements: [contact.md](../../srs/toolshop/contact.md)

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0178 | `test_guest_can_send_a_message` | CONTACT-01 | Happy path | UI | staging, preprod | no | yes | `POST /messages` gets 200 and returns the name, email, subject and text that were typed. The page says "Thanks for your message! We will contact you shortly." |
| TC-0179 | `test_signed_in_customer_finds_the_sent_message` | CONTACT-02, CONTACT-03 | Happy path | UI | staging, preprod | no | no | The form greets the customer by full name and has no name or email field. After sending, `/account/messages` shows one message, with its subject, the start of its text and the status `NEW` |
| TC-0180 | `test_form_names_the_fields_to_correct` | CONTACT-04, CONTACT-05 | Negative | UI | all | yes | no | Two cases. An empty form shows that first name, last name, email, subject and message are required. A form with the email `abc` shows only "Email format is invalid". Nothing is sent in either case |
| TC-0181 | `test_guest_message_with_a_bad_email_is_refused` | CONTACT-05, CONTACT-14 | Negative | API | staging, preprod | no | no | Two cases, the email `abc` and an empty one: 422 with an error for the email only |
| TC-0182 | `test_guest_message_without_the_email_field_is_refused` | CONTACT-14 | Negative, Security | API | preprod | no | no | 422 with an error that names the email. **Known defect CONTACT-DEFECT-04:** 500 with internal error details |
| TC-0183 | `test_message_length_limit_is_250` | CONTACT-08 | Edge, Negative | API | staging, preprod | no | no | As a signed-in customer, 250 characters get 200 and 251 get 422 with an error that names 250. The customer's list then holds only the first message, with its whole text |
| TC-0184 | `test_message_can_be_sent_with_an_empty_text_file` | CONTACT-09 | Happy path, Edge | UI | staging, preprod | no | no | The message and then the empty `.txt` file are sent, both get 200, and the thank-you message is shown |
| TC-0185 | `test_shop_refuses_a_wrong_file_before_sending` | CONTACT-10, CONTACT-11 | Negative | UI | all | yes | no | Two cases. A `.txt` file of one byte shows "File should be empty.", and an empty `.pdf` file shows "File should have a txt extension.". Nothing is sent, not even the message |
| TC-0186 | `test_api_refuses_a_wrong_file` | CONTACT-10, CONTACT-11 | Negative, Security, Edge | API | staging, preprod | no | no | Two cases on the customer's own message. A `.txt` file of one byte gets 400 and "Currently we only allow empty files.". An empty `.pdf` file declared as `text/plain` gets 400 and says that only txt files are accepted |
| TC-0187 | `test_refused_attachment_leaves_no_message` | CONTACT-12 | State, Failure | UI | preprod | no | no | A signed-in customer sends a message with an empty file `notes.log` of type `text/plain`. The page shows that only txt files are accepted, and no thank-you message. The customer's message list is empty. **Known defect CONTACT-DEFECT-01:** the message is stored |
| TC-0188 | `test_only_the_sender_can_attach_a_file` | CONTACT-13 | Security | API | preprod | no | no | Two cases, a guest and another customer. The sender attaches an empty `.txt` file to their own message and gets 200. The same request from the other person is refused with a 4xx status. **Known defect CONTACT-DEFECT-02:** it gets 200 |

## Test data

- **Guest message:** a made-up name, a unique `example.com` email, the subject `webmaster` and a unique text of 60 characters, which avoids the open question about the minimum (Q1).
- **Customers:** each test registers its own, and TC-0188 registers two. Seeded accounts are never used.
- **Reading back:** only an administrator can read a guest's message. Tests that must see what was stored therefore send it as a signed-in customer and read `GET /messages`.
- **Files:** made in memory with a name, a type and a content of zero or one byte.
- **Type of the refused file** (TC-0187): the shop checks the type that the browser reports, and the API checks the extension. With the real type `application/pdf` the shop refuses the file before sending, as TC-0185 checks. The defect needs a file that the browser calls `text/plain` and whose name does not end in `.txt`.
- **Tests that send nothing** (TC-0180, TC-0185): intercept `POST /messages`, so that a broken form check cannot send a message on a public site.
- **Known defects** were confirmed only on preprod, so their tests run only there.

## Not planned

- CONTACT-06 and CONTACT-07: blocked by Q1.
- CONTACT-08, how the shop shows the refusal: TC-0187 checks that the form shows an error from the API.
- CONTACT-09 and CONTACT-10, whether "empty files only" is the real rule: waits for Q2. The tests check today's rule.
- CONTACT-11, which status a refused file should get: waits for Q6. TC-0186 expects today's 400.
- CONTACT-12, keeping the message and telling the user: waits for Q3. If that is the answer, TC-0187 changes.
- CONTACT-13, how a guest who sent a message may attach a file to it: waits for Q4. Nor can a test see whether a refused file was stored, because the API never shows attachments.
- CONTACT-14, a missing name: the requirement names only the email. CONTACT-DEFECT-04 happens for the name too.
- CONTACT-DEFECT-03, attaching to a message that does not exist: no requirement covers it.
- Subjects other than the six in the form: wait for Q5.
- Security, reading or answering another customer's messages: in the account plan, TC-0175 to TC-0177.
- Security, hostile text in a message: no requirement yet.
- Security, automated or repeated messages: listed as not covered in the requirements.
- State, double submit, the back button and an expired session: no requirement describes them.
- Failure, a slow answer or an API that is down: listed as not covered in the requirements.
- Accessibility, axe and keyboard checks: no requirement yet. A scan on 2026-12-28 found only the language button, HOME-DEFECT-04, which every page shares.
- Compatibility: planned with the other smoke tests on Firefox, WebKit and mobile size.
- Performance: no limit has been agreed, and load would fill the shared copy with messages.
