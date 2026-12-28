# Contact requirements

Source: the behaviour of the private copy (preprod) and the [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0. Analysed on 2026-12-28.

Covers the contact form for guests and signed-in customers, including attachments. Reading messages and replies is in the Account requirements.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| CONTACT-01 | A guest can send a message with a name, email, subject and text, and sees a thank-you message. | `/contact`, `POST /messages` | High | Ready | |
| CONTACT-02 | A signed-in customer is greeted by name and is not asked for a name or email. | `/contact` | Low | Ready | |
| CONTACT-03 | A message sent while signed in appears in the customer's message list with status `NEW`. | `/contact`, `/account/messages` | Medium | Ready | |
| CONTACT-04 | An empty guest form is not sent, and name, email, subject and message each show that they are required. | `/contact` | Medium | Ready | |
| CONTACT-05 | An email in the wrong format is refused, with a message about the format. | `/contact`, `POST /messages` | Medium | Ready | |
| CONTACT-06 | The shop does not send a message shorter than 50 characters and states that minimum. | `/contact` | Medium | Blocked | Q1 |
| CONTACT-07 | The API accepts a message shorter than 50 characters. | API documentation (no minimum), `POST /messages` | Medium | Blocked | Q1 |
| CONTACT-08 | A message of 250 characters is accepted, and one of 251 is refused with a message naming the limit. | API documentation, `POST /messages`; refusal also seen on `/contact` | Medium | Ready | |
| CONTACT-09 | A message can be sent with an empty `.txt` file attached. | `/contact`, `POST /messages/{messageId}/attach-file` | Medium | Partly | Q2 |
| CONTACT-10 | A file that is not empty is refused, and the shop says so before sending anything. | `/contact`, `POST /messages/{messageId}/attach-file` | Medium | Partly | Q2 |
| CONTACT-11 | A file that is not `.txt` is refused, and the shop says only txt files are accepted. | `/contact`, `POST /messages/{messageId}/attach-file` | High | Ready | |
| CONTACT-12 | *Inferred:* when the attachment is refused, no message is stored. The shop shows only an error, so the user will send it again. | `/contact` | Medium | Partly | Q3 |
| CONTACT-13 | *Inferred:* a visitor cannot attach a file to someone else's message. Only the sender should be able to add to it. | `POST /messages/{messageId}/attach-file` | High | Partly | Q4 |
| CONTACT-14 | *Inferred:* a guest request that leaves out the email is refused with a clear message. The documentation says a guest must give one. | API documentation, `POST /messages` | Medium | Ready | |

## Contradictions

- **CONTACT-06 and CONTACT-07:** the shop requires at least 50 characters. The documentation gives no minimum, and the API accepted a message of 2.

## Questions

- **Q1** (CONTACT-06, CONTACT-07): is there a minimum message length, and should the API apply it too?
- **Q2** (CONTACT-09, CONTACT-10): is "empty files only" the real rule, or a limit of the demo? An empty attachment is of no use to a customer.
- **Q3** (CONTACT-12): when the attachment fails, should the message be kept and the user told so, or not be stored at all?
- **Q4** (CONTACT-13): how should the API tell that a guest sent the message, given that guests have no account?
- **Q5**: should the API accept only the six subjects in the form? It accepted a made-up one, and the documentation does not list them.
- **Q6** (CONTACT-10, CONTACT-11): which status should a refused attachment give? The API answers 400, which is not documented.

## Known defects

All were found on preprod on 2026-12-28.

- **CONTACT-DEFECT-01** (CONTACT-12): a refused attachment still leaves the message stored. To reproduce it, send a valid message with an empty file that the browser reports as `text/plain` but whose name does not end in `.txt`, such as `notes.log`: the shop shows an error, but `POST /messages` has already succeeded. Sending again stores a second copy. A real `.pdf` file does not show the defect, because the shop refuses its type before sending.
- **CONTACT-DEFECT-02** (CONTACT-13): a guest can attach a file to a customer's message. To reproduce it, send a message as a customer, then post an empty `.txt` file to its `attach-file` address without a token: the answer is 200.
- **CONTACT-DEFECT-03**: attaching a file to a message ID that does not exist answers 200 instead of 404.
- **CONTACT-DEFECT-04** (CONTACT-14): `POST /messages` without a token and without the `email` or `name` field answers 500 with internal error details. An empty `email` is refused correctly with 422.

## Not covered

- Whether an email is really sent, and to whom.
- How long messages are kept, and who may read a guest's message besides administrators.
- Protection against automated or repeated messages.
- More than one attachment.
- What the form shows when sending is slow or the API is down.
