# RescueBite — Final Sprint QA Test Report

**Course / Team:** SENG321 / BM321 — Team 13  
**Project:** RescueBite — Neighborhood Surplus Food Market  
**Prepared by:** Tuğçe Ertem — QA & Test Automation  
**Report date:** 26 December 2026  
**Status:** PASS — Automated API and E2E tests verified on develop after FIN-09.

## 1. Purpose and scope

This report records the results of the automated API and workflow tests run in GitHub Actions during the Final Sprint, including the additional FIN-09 panel list endpoint tests.

It includes test counts, scenario coverage, code coverage, CI evidence and verification limitations. The goal is to demonstrate integrated API-level behavior and verify that the new panel endpoints introduce no regressions in the existing automated test suite.

The workflow tests use FastAPI `TestClient`, a test-only JWT signing secret, synthetic store/listing/order data and isolated in-memory fixtures. They exercise application HTTP routes in sequence; they do not run browser automation or perform a live external payment.

## 2. Execution environment and evidence

| Item | Recorded evidence |
| --- | --- |
| Date of CI report | 26 December 2026 |
| Runner | GitHub Actions / `ubuntu-latest` |
| Python | 3.11.18 |
| Pytest result source | GitHub Actions pytest execution log |
| Coverage result source | CI-generated pytest coverage summary |
| Branch | `develop` |
| Merge commit | `11fe131` |
| Final CI run | [GitHub Actions run 52005765090](https://github.com/azra-428/rescuebite-surplus-food-market/actions/runs/52005765090) |
| E2E implementation | [PR #93 — Final Sprint E2E workflow tests](https://github.com/azra-428/rescuebite-surplus-food-market/pull/93) |
| CI report configuration | [PR #95 — JUnit and HTML test reports](https://github.com/azra-428/rescuebite-surplus-food-market/pull/95) |
| FIN-09 implementation | [PR #110 — Panel list endpoint tests](https://github.com/azra-428/rescuebite-surplus-food-market/pull/110) |
| Related issue | [Issue #106 — FIN-09](https://github.com/azra-428/rescuebite-surplus-food-market/issues/106) |
| Test source | `tests/test_e2e_workflow.py`, `tests/test_mvp_api.py`, `tests/test_delivery_qr.py`, `src/services/tests/test_metrics_service.py` |

**CI command:**

```bash
PYTHONPATH=. pytest --cov=src --cov-fail-under=50 --cov-report=term-missing --cov-report=xml:coverage.xml --cov-report=html:htmlcov --junitxml=test-report.xml --html=test-report.html --self-contained-html
```

## 3. Final automated test results

The GitHub Actions execution log following the merge of PR #110 reports:

| Measure | Result |
| --- | ---: |
| Total executed tests | **52** |
| Passed | **52** |
| Failed | **0** |
| Errors | **0** |
| Skipped | **0** |
| Reported pytest suite duration | **1.58 seconds** |

### Breakdown by test module

| Module | Executed tests | Outcome |
| --- | ---: | --- |
| `tests/test_e2e_workflow.py` | 7 | 7 PASS |
| `tests/test_mvp_api.py` | 29 | 29 PASS |
| `tests/test_delivery_qr.py` | 13 | 13 PASS |
| `src/services/tests/test_metrics_service.py` | 3 | 3 PASS |
| **Total** | **52** | **52 PASS** |

The final suite contains nine additional API test cases compared with the previously documented 43-test suite. All existing automated tests continue to pass.

## 4. Final Sprint E2E acceptance scenarios

| ID | Automated pytest case | Verified behavior | CI result |
| --- | --- | --- | --- |
| E2E-01 | `test_e2e_01_admin_listing_order_delivery_and_metrics` | Admin approves a store; listing is created and discovered; order is placed and prepared; courier claims; valid QR delivers the order; rescued-food metrics update; QR cannot be redeemed again. | PASS |
| E2E-02 | `test_e2e_02_final_stock_is_reserved_only_once` | Two concurrent HTTP checkout requests compete for one unit; one succeeds, one receives a stock conflict; stock does not go negative. | PASS |
| E2E-03 | `test_e2e_03_only_one_courier_can_claim_and_confirm` | Two couriers compete to claim a ready order; only one succeeds and only the assigned courier may verify delivery. | PASS |
| E2E-04 | `test_e2e_04_invalid_status_change_keeps_order_unchanged` | Skipping a required order status transition returns HTTP 409 without changing the order. | PASS |
| E2E-05 | `test_e2e_05_invalid_qr_then_valid_qr` | An invalid QR is rejected; a valid QR can still complete the delivery afterward. | PASS |
| E2E-06 | `test_e2e_06_expired_window_blocks_delivery` | A delivery attempted outside its allowed time window is rejected. | PASS |
| E2E-07 | `test_e2e_07_customer_cannot_verify_courier_handover` | A customer role is not authorized to perform courier QR handover verification. | PASS |

**Scope note:** These are HTTP/API-level integration and E2E workflow tests using an in-process FastAPI test client. Concurrent tests use parallel requests against the test application's in-memory state, not a distributed production database stress test.

### 4.1. FIN-09 panel endpoint verification

Additional automated API tests were added to `tests/test_mvp_api.py` for the following endpoints:

| Endpoint | Verification | CI result |
| --- | --- | --- |
| `GET /v1/admin/stores` | Admin store list endpoint behavior | PASS |
| `GET /v1/orders` | Order list endpoint behavior | PASS |
| Existing automated test suite | Regression verification | PASS |

The test changes were submitted through PR #110, approved by a peer reviewer and merged into `develop`. The subsequent develop CI run completed successfully with all 52 tests passing.

## 5. Automated code coverage

The final CI-generated pytest coverage summary reports:

| Measure | Result |
| --- | ---: |
| Measured statements | 347 |
| Covered statements | 324 |
| Uncovered statements | 23 |
| **Line coverage** | **93.37%** |
| Configured CI minimum | 50% |
| FIN-09 acceptance target | 90% |
| Configured coverage gate | **PASS** |
| FIN-09 coverage target | **PASS** |

### Coverage by API module

| Module | Coverage |
| --- | ---: |
| `src/routes/admin.py` | 100% |
| `src/routes/orders.py` | 94% |
| `src/routes/listings.py` | 96% |
| `src/routes/deliveries.py` | 89% |
| `src/routes/metrics.py` | 100% |
| `src/routes/qr_verification.py` | 87% |

The final line coverage of 93.37% exceeds the FIN-09 acceptance target of 90% by 3.37 percentage points.

The coverage value applies to the code included in the CI run's `--cov=src` measurement. It does not establish that every user requirement or UI screen has test coverage. No branch-coverage percentage is claimed.

## 6. CI report artifacts and visual evidence

The final develop CI run completed successfully and displayed two artifact packages. The existing CI report configuration generates the following reports:

| Artifact | Expected content |
| --- | --- |
| `final-e2e-test-reports` | `test-report.xml` (JUnit) and `test-report.html` (self-contained HTML pytest results) |
| `sprint3-coverage-report` | `coverage.xml` and `htmlcov/` (HTML source-code coverage report) |

### Final FIN-09 evidence

- [PR #110 — Approved and merged into develop](https://github.com/azra-428/rescuebite-surplus-food-market/pull/110)
- [Final develop CI run — Success](https://github.com/azra-428/rescuebite-surplus-food-market/actions/runs/52005765090)
- [Final pytest and coverage execution log](https://github.com/azra-428/rescuebite-surplus-food-market/actions/runs/52005765090/job/160796253595)

### Previous Final Sprint evidence

**Figure 1 — GitHub Actions successful checks and both artifact packages:**

![GitHub Actions CI run with the final test and coverage artifacts](evidence/CI_ARTIFACTS.webp)

**Figure 2 — PR #93 approved and merged after two checks passed:**

![PR 93 merged into develop with approvals and successful checks](evidence/E2E_PR93_MERGED.webp)

These figures document the earlier Final Sprint E2E implementation and report configuration. The latest FIN-09 results are available through the CI links above.

## 7. Findings, constraints and follow-up

- **Observed outcome:** All 52 automated tests passed, including all seven API-level E2E tests.
- **Regression verification:** No failures were observed in the existing automated test suite following the FIN-09 changes.
- **Coverage:** The final line coverage of 93.37% satisfies both the configured 50% CI gate and the FIN-09 acceptance target of 90%.
- **Peer review:** PR #110 was approved and merged into `develop`.
- **CI verification:** The post-merge develop CI run completed successfully.
- **Not covered by this execution:** Browser/UI interactions, Docker deployment smoke tests, external integrations, real payment processing, production-database concurrency across multiple instances and manual usability evaluation.
- **Environment constraints:** E2E fixtures use synthetic records and a test-only JWT secret. They do not validate production identity or secret management.
- **CI warnings:** The final CI summary displayed two non-failing warnings. The workflow completed successfully.
- **Additional exploratory concerns:** Previously discussed delivery-status and demo-seed concerns are not represented as failing automated cases in this CI result.
- **SonarQube:** The SonarQube Cloud scan step completed successfully. Detailed static-analysis results and quality gate verification are tracked separately in `docs/final/SONARQUBE_REPORT.md`.

## 8. QA conclusion

**Automated API-level Final Sprint QA: PASS for the reported develop CI run.**

The final automated test suite completed with 52 passed tests, zero failures and 93.37% line coverage. The FIN-09 test changes were peer-reviewed and merged into `develop` through PR #110. The subsequent CI execution completed successfully.

The automated test and coverage acceptance criteria of FIN-09 are satisfied, with no regressions observed in the executed test suite.

This report does not assert that browser-level UI testing, production deployment checks or all static-analysis acceptance activities have been completed.

**Before final release:** Confirm that any subsequent changes to `develop` continue to pass CI, verify the final SonarQube quality gate and retain the latest test and coverage artifacts for the v1.0.0 submission.
