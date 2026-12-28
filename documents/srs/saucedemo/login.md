# Login requirements

Source: the behaviour of the live practice shop. It has no written specification and shows no version. Analysed on 2026-12-28.

The sign-in page lists the test users and their shared password.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| LOGIN-01 | `standard_user` with the listed password signs in and lands on the product page. | Sign-in page | High | Ready | |
| LOGIN-02 | `locked_out_user` with the listed password stays on the sign-in page and is told that the user has been locked out. | Sign-in page | High | Ready | |
| LOGIN-03 | A wrong password is refused with a message that the username and password do not match any user. | Sign-in page | High | Ready | |
| LOGIN-04 | Signing in with an empty username or password is refused, with a message naming the missing field. | Sign-in page | Medium | Ready | |
| LOGIN-05 | A signed-out visitor who opens a shop page is returned to the sign-in page with a message that they must be logged in. | `/inventory.html`, `/cart.html`, `/checkout-step-one.html`, `/checkout-complete.html` | High | Ready | |
| LOGIN-06 | Logging out returns to the sign-in page, and the product page can no longer be opened. | Menu on the product page | High | Ready | |

## Contradictions

None found.

## Questions

- **Q1**: what should differ for `problem_user`, `performance_glitch_user`, `error_user` and `visual_user`? The page names them without saying. They were not tried.

## Not covered

- How long a sign-in lasts, and what happens after repeated failures.
- Whether case or surrounding spaces matter in the username.
- What the page shows when the site is slow or offline.
