# Basket test plan

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-9001 | `test_basket_keeps_its_products` | BASKET-01, BASKET-02 | Happy path | UI | all | yes | yes | The products stay |
| TC-9002 | `test_basket_refuses_markup` | BASKET-03 | Security, Edge | API | staging, preprod | no, `intrusive` | no | 422. **Expected to fail because of BASKET-DEFECT-01:** it gets 200 |

## Test data

- One product.
