# RescueBite — Final Sprint QA Test Report

**Course / Team:** SENG321 / BM321 — Team 13  
**Project:** RescueBite — Neighborhood Surplus Food Market  
**Prepared by:** Tuğçe Ertem — QA & Test Automation  
**Report date:** 26 December 2026  
**Status:** Verified CI test evidence; browser/UI acceptance and SonarQube analysis are outside this report's executed scope.

## 1. Purpose and scope

This report records the results of the automated API and workflow tests run in GitHub Actions after the Final Sprint E2E test suite was added. It includes test counts, scenario coverage, code coverage, CI evidence and the limitations of the verification. The goal is to demonstrate integrated API-level behavior, not to claim that the full browser user interface or production deployment was tested.

The workflow tests use FastAPI `TestClient`, a test-only JWT signing secret, synthetic store/listing/order data and isolated in-memory fixtures. They exercise application HTTP routes in sequence; they do not run browser automation or perform a live external payment.

## 2. Execution environment and evidence

| Item | Recorded evidence |
| --- | --- |
| Date of CI report | 26 December 2026 |
| Runner | GitHub Actions / `ubuntu-latest` |
| Python | 3.11 (CI workflow configuration) |
| Pytest result source | `final-e2e-test-reports` artifact from the CI run for PR #95 |
| Coverage result source | `sprint3-coverage-report` artifact from the same CI run |
| CI run | [GitHub Actions run 51983528059](https://github.com/azra-428/rescuebite-surplus-food-market/actions/runs/51983528059) |
| E2E implementation | [PR #93 — Final Sprint E2E workflow tests](https://github.com/azra-428/rescuebite-surplus-food-market/pull/93) (merged into `develop`) |
| CI report configuration | [PR #95 — JUnit and HTML test reports](https://github.com/azra-428/rescuebite-surplus-food-market/pull/95) (report artifacts verified on PR CI run; subsequently approved and merged into `develop`) |
| Test source | `tests/test_e2e_workflow.py`, `tests/test_mvp_api.py`, `tests/test_delivery_qr.py`, `src/services/tests/test_metrics_service.py` |

**CI command (from the report-generating workflow):**

```bash
PYTHONPATH=. pytest --cov=src --cov-fail-under=50 --cov-report=term-missing --cov-report=xml:coverage.xml --cov-report=html:htmlcov --junitxml=test-report.xml --html=test-report.html --self-contained-html
```

## 3. Final automated test results

The uploaded JUnit XML file (`test-report.xml`) reports:

| Measure | Result |
| --- | ---: |
| Total executed tests | **43** |
| Passed | **43** |
| Failed | **0** |
| Errors | **0** |
| Skipped | **0** |
| Reported pytest suite duration | **1.031 seconds** |

### Breakdown by test module

| Module | Executed tests | Outcome |
| --- | ---: | --- |
| `tests/test_e2e_workflow.py` | 7 | 7 PASS |
| `tests/test_mvp_api.py` | 20 | 20 PASS |
| `tests/test_delivery_qr.py` | 13 | 13 PASS |
| `src/services/tests/test_metrics_service.py` | 3 | 3 PASS |
| **Total** | **43** | **43 PASS** |

These counts come from the CI-generated JUnit XML, not from an estimated or unexecuted scenario plan.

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

## 5. Automated code coverage

The CI-generated `coverage.xml` reports:

| Measure | Result |
| --- | ---: |
| Measured lines | 329 |
| Covered lines | 306 |
| Uncovered lines | 23 |
| **Line coverage** | **93.01%** |
| Configured CI minimum | **50%** |
| Coverage gate | **PASS** |

The 93.01% value applies to the code included in that CI run's `--cov=src` measurement. It does not establish that every user requirement or UI screen has test coverage. The XML reports no branch-coverage measurements, so no branch-coverage percentage is claimed.

## 6. CI report artifacts and visual evidence

The following two artifact packages were visible on the successful CI run:

| Artifact | Verified content |
| --- | --- |
| `final-e2e-test-reports` | `test-report.xml` (JUnit) and `test-report.html` (self-contained HTML pytest results) |
| `sprint3-coverage-report` | `coverage.xml` and `htmlcov/` (HTML source-code coverage report) |

**Figure 1 — GitHub Actions successful checks and both artifact packages:**

![GitHub Actions CI run with the final test and coverage artifacts](evidence/CI_ARTIFACTS.webp)

**Figure 2 — PR #93 approved and merged after two checks passed:**

![PR 93 merged into develop with approvals and successful checks](evidence/E2E_PR93_MERGED.webp)

The two images are repository evidence files. Keep them at the relative paths shown above when committing this report so the images render correctly on GitHub.

## 7. Findings, constraints and follow-up

- **Observed outcome:** All 43 tests in the supplied CI JUnit report passed, including all seven new API-level E2E tests. The line coverage threshold was exceeded.
- **Not covered by this execution:** Browser/UI interactions, Docker deployment smoke tests, external integrations, real payment processing, production-database concurrency across multiple instances and manual usability evaluation.
- **Environment constraints:** E2E fixtures use synthetic records and a test-only JWT secret. They do not validate production identity or secret management.
- **CI warnings:** The screenshot of the CI run displayed two non-failing warnings about deprecated Node.js 20 runtimes in upstream GitHub Actions. The jobs themselves passed; the team should upgrade affected actions when practical.
- **Additional exploratory concerns:** Previously discussed delivery-status and demo-seed concerns require verification against the latest integrated application; they are **not** represented as failing automated cases in this CI result.
- **SonarQube:** Static-analysis results and technical-debt findings will be recorded separately in `docs/final/SONARQUBE_REPORT.md` with DevOps.

## 8. QA conclusion

**Automated API-level Final Sprint QA: PASS for the reported CI run.** The E2E test suite was merged through PR #93, JUnit/HTML test artifacts were produced on the PR #95 CI run, and code coverage was 93.01% against a 50% gate. This report does not assert that browser-level UI testing, production deployment checks, or the shared SonarQube task have been completed.

**Before final release:** PR #95 has been approved and merged into `develop` (as shown on the PR page). Check that a subsequent `develop` CI run still produces both artifact packages, and update this report if the team's final code or tests change.
