# Sprint 3 — Automated Test and Coverage Report

**Project:** RescueBite — Neighborhood Surplus Food Market  
**Course / Team:** BM321 / SENG321 Software Engineering — Team 13  
**Prepared by:** Tuğçe Ertem (230201047), QA & Test Automation  
**Report date:** 12 December 2026  
**Status:** Interim QA evidence for the reviewed `develop` snapshot. Final end-to-end acceptance testing remains pending until the remaining MVP services are integrated.

## 1. Objective and scope

This report documents automated test evidence for Sprint 3. The sprint requires a working Minimum Viable Product (MVP), a GitHub Actions CI pipeline, and **at least 50% automated code coverage**. The tests described here exercise the functionality implemented in the reviewed repository snapshot; they do not establish that every planned API or the complete user journey has been delivered.

The reviewed snapshot includes:

- `tests/test_delivery_qr.py` — US-07 delivery QR verification and authorization/replay edge cases.
- `tests/test_mvp_api.py` — listing discovery and order detail/status API tests.
- `src/services/tests/test_metrics_service.py` — food-waste metrics calculation and an endpoint smoke check.
- `.github/workflows/ci-quality-gate.yml` — CI quality/contract and unit-test coverage gates.

## 2. Test execution and outcome

**Execution environment:** Local Linux environment, Python 3.13.5, using installed compatible Python dependencies. GitHub Actions uses Python 3.11; CI results must be reviewed separately.

**Command executed from the repository root:**

```bash
PYTHONPATH=. python -m pytest -q --cov=src --cov-report=term-missing --cov-fail-under=50
```

| Measure | Observed result |
| --- | ---: |
| Executed pytest cases | **32** |
| Passed | **32** |
| Failed | **0** |
| Overall measured coverage | **94.55%** |
| Required coverage gate | **50%** |
| Measured statements | **220** |
| Statements not covered | **12** |
| Local result | **PASS** |

The test run completed with `32 passed`, and the coverage threshold was satisfied. The reported **94.55%** is the measured result for this repository snapshot and this local test environment, not a claim about all planned software features.

### Test suite breakdown

| File | Executed cases | Main coverage |
| --- | ---: | --- |
| `tests/test_delivery_qr.py` | 13 | Successful handover, token replay, invalid token, time windows, courier authorization, invalid requests, not-found orders, concurrent requests. |
| `tests/test_mvp_api.py` | 16 | Listing availability, stock, category/diet/geographic filters, invalid filter inputs, order retrieval, valid/invalid status transitions. |
| `src/services/tests/test_metrics_service.py` | 3 | Delivered-order aggregation service, empty/non-delivered scenario, endpoint smoke check. |
| **Total** | **32** | |

*Note:* `test_mvp_api.py` contains 12 test functions; one parametrized function creates five executed cases, producing 16 executed cases in that file.

## 3. Selected acceptance and negative-path test scenarios

| Scenario | Evidence in tests | Result |
| --- | --- | --- |
| Valid QR completes an assigned courier delivery once | `test_valid_delivery_marks_delivered_once` | PASS |
| Reusing a QR token is rejected with HTTP 409 | `test_replayed_token_rejected_without_changing_delivery_time` | PASS |
| Invalid QR token does not mutate an order | `test_invalid_token_rejected_without_mutating_order` | PASS |
| Expired or not-yet-active delivery window is rejected | `test_expired_delivery_window_rejected`, `test_delivery_before_window_is_rejected` | PASS |
| Unassigned or non-courier actor is denied | `test_unassigned_courier_cannot_verify_delivery`, `test_non_courier_role_cannot_verify_delivery` | PASS |
| Missing authorization is denied | `test_missing_authorization_header_is_rejected` | PASS |
| Missing order and empty QR are rejected | `test_nonexistent_order_returns_404`, `test_empty_qr_token_is_rejected` | PASS |
| Two concurrent QR requests cannot both redeem the order | `test_concurrent_verification_succeeds_only_once` | PASS |
| Listing filters and invalid query inputs behave as implemented | `test_listings_filter_by_category_and_diet`, `test_listings_rejects_invalid_filters` | PASS |
| Invalid order lifecycle transition returns HTTP 409 | `test_order_status_rejects_skipped_transition_without_mutation` | PASS |
| Delivered-order metrics service aggregates sample orders | `test_tc_unit_08_aggregates_only_delivered_orders` | PASS |

**Traceability note:** The original task allocation references `TC-UNIT-01` through `TC-UNIT-08` and `TC-INT-01` through `TC-INT-03`. The source files explicitly name `TC-UNIT-08` for the metrics test; a complete one-to-one mapping against the official test-case definitions has **not yet been verified**. Do not mark those eleven IDs as fully satisfied based solely on the count of automated pytest cases.

## 4. GitHub change and CI evidence

| Evidence | Link / location | Verified observation |
| --- | --- | --- |
| QR verification implementation | [PR #64](https://github.com/azra-428/rescuebite-surplus-food-market/pull/64) | QR endpoint and registration changes were merged to `develop` in the shared project history. |
| Additional US-07 test coverage | [PR #69](https://github.com/azra-428/rescuebite-surplus-food-market/pull/69) | Both Sprint 2 and Sprint 3 checks appeared green on the previously shared PR Checks screen. |
| MVP API integration tests | [PR #70](https://github.com/azra-428/rescuebite-surplus-food-market/pull/70) | Test file is present in this `develop` snapshot; a previous screenshot showed the PR merged. |
| CI workflow definition | [ci-quality-gate.yml](https://github.com/azra-428/rescuebite-surplus-food-market/blob/develop/.github/workflows/ci-quality-gate.yml) | Uses Python 3.11, installs `.[dev]`, runs pytest with `--cov=src --cov-fail-under=50`, and uploads `coverage.xml` / `htmlcov`. |
| CI run history and artifacts | [GitHub Actions](https://github.com/azra-428/rescuebite-surplus-food-market/actions) | Review the newest run after the final integration/release changes; download the `sprint3-coverage-report` artifact for archival evidence. |

**Evidence limitation:** This report's numerical results were reproduced locally from the provided ZIP. A latest CI log showing the exact 32-test count and the final post-integration coverage figure has not been independently captured for this report. Confirm and update these values before final submission if `develop` changes.

## 5. Issues and risks requiring follow-up

1. **Core MVP APIs:** In the reviewed snapshot, some expected creation, approval, and courier-claim endpoints were not implemented. This blocks full customer-to-delivery end-to-end testing.
2. **Metrics endpoint accuracy:** Although the metrics service unit tests pass, the `GET /v1/metrics/food-waste` route currently passes `orders_db` directly to `calculate_food_waste_metrics`. The service tests provide a list of order objects, so the route's calculation against real in-memory order data needs a dedicated regression test and correction.
3. **Authorization:** Order detail and status endpoints need contract/security review; the current API tests do not certify authorization protections.
4. **UI/API smoke test:** Confirm the UI health endpoint matches the backend (`/health`) and then test actual UI flows.
5. **Final integration coverage:** Re-run tests and update this report after API merges, UI integration, UAT, and release changes.

## 6. Remaining QA actions

- [x] Implement QR verification acceptance tests.
- [x] Expand negative-path and concurrency QR tests.
- [x] Add listing/order API integration tests.
- [x] Run local test suite and verify the 50% coverage gate.
- [ ] Link the official `TC-UNIT-01`–`TC-UNIT-08` and `TC-INT-01`–`TC-INT-03` definitions to implemented tests and record remaining gaps.
- [ ] Verify the **latest** `develop` CI run and archive the GitHub Actions coverage artifact.
- [ ] Run full end-to-end tests after order creation, courier claiming, UI integration, and metrics fixes are available.
- [ ] Update the final acceptance outcomes and Sprint 3 contributions record.

## 7. Conclusion

**Current automated test gate: PASS** — 32/32 locally executed test cases passed, and coverage was 94.55%, above the required 50%. This demonstrates coverage of the implemented QR, listing, order-state, and metrics-service behaviors in the reviewed snapshot. **Final MVP acceptance remains pending** until the outstanding integration dependencies are addressed and a fresh CI/acceptance run is captured.
