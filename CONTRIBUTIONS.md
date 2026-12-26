# 👥 Team 13 - Individual Contributions & GitHub Traceability

This document outlines the individual contributions, GitHub tracking history, Issue/PR traceability, and official **BM321 Software Engineering Rubric** responsibilities of each team member across **Sprint 1 (`v0.1.0-sprint1`)**, **Sprint 2 (`v0.2.0-sprint2`)**, **Sprint 3 (`v0.3.1-sprint3`)**, and the **Final Release (`v1.0.0`)**.

- **GitHub Repository:** `https://github.com/azra-428/rescuebite-surplus-food-market`
- **Agile Kanban Board:** [RescueBite Agile Board](https://github.com/users/azra-428/projects/1)
- **Release Tags:** `v0.1.0-sprint1` (Sprint 1) | `v0.2.0-sprint2` (Sprint 2) | `v0.3.1-sprint3` (Sprint 3 MVP) | `v1.0.0` (Final Release)

---

### 1. Zeynep Bozdemir (230203005)
- **GitHub Username:** `zeynepbozdemirrr`
- **Project Role:** Product Owner and Requirements Engineer
- **Sprint 1 Contributions (`v0.1.0-sprint1` - Completed):**
  - Led requirements engineering, Project Proposal, Product Backlog hierarchy (DoR/DoD), and scope definition for Food Waste Rescued Metrics (`US-08`).
- **Sprint 2 Contributions (`v0.2.0-sprint2` - Completed):**
  - Authored the Software Requirements Specification (`docs/sprint2/SRS.md`) and Refined Product Backlog (`docs/sprint2/Backlog.md`).
- **Sprint 3 Contributions (`v0.3.1-sprint3` - Completed):**
  - Implemented delivered-only Food Waste Rescue Metrics service and endpoint (`GET /v1/metrics/food-waste`, `src/services/metrics_service.py`) along with unit test `TC-UNIT-08` (`src/services/tests/test_metrics_service.py`).
  - Executed MVP User Acceptance Testing (`US-01`–`US-08`) and authored `docs/sprint3/SPRINT3_ACCEPTANCE_REPORT.md` and Sprint 3 contribution traceability updates.
- **Final Release Contributions (`v1.0.0` - Completed):**
  - Aligned quality documentation (`quality.md`) and `SRS.md` business rule traceability (`BR-01`–`BR-08`).
  - Authored final end-to-end acceptance sign-off (`docs/final/FINAL_ACCEPTANCE_REPORT.md`), consolidated Final `CONTRIBUTIONS.md`, and coordinated the Microsoft Teams final submission package.
- **Traceability Links:**
  - **Sprint 1 Issue:** [Issue #4](https://github.com/azra-428/rescuebite-surplus-food-market/issues/4)
  - **Sprint 2 Issue & PRs:** [Issue #18](https://github.com/azra-428/rescuebite-surplus-food-market/issues/18) ([PR #26](https://github.com/azra-428/rescuebite-surplus-food-market/pull/26), [PR #28](https://github.com/azra-428/rescuebite-surplus-food-market/pull/28), [PR #30](https://github.com/azra-428/rescuebite-surplus-food-market/pull/30), [PR #38](https://github.com/azra-428/rescuebite-surplus-food-market/pull/38), [PR #39](https://github.com/azra-428/rescuebite-surplus-food-market/pull/39), [PR #40](https://github.com/azra-428/rescuebite-surplus-food-market/pull/40))
  - **Sprint 3 Issues & PRs:** [Issue #44](https://github.com/azra-428/rescuebite-surplus-food-market/issues/44), [Issue #49](https://github.com/azra-428/rescuebite-surplus-food-market/issues/49) ([PR #62](https://github.com/azra-428/rescuebite-surplus-food-market/pull/62), [PR #65](https://github.com/azra-428/rescuebite-surplus-food-market/pull/65), [PR #66](https://github.com/azra-428/rescuebite-surplus-food-market/pull/66), [PR #72](https://github.com/azra-428/rescuebite-surplus-food-market/pull/72), [PR #74](https://github.com/azra-428/rescuebite-surplus-food-market/pull/74))
  - **Final Issue & PRs:** [Issue #86](https://github.com/azra-428/rescuebite-surplus-food-market/issues/86) ([PR #80](https://github.com/azra-428/rescuebite-surplus-food-market/pull/80) and Final Acceptance & Contributions PRs)

---

### 2. Mehmet Kocagöz (220201035)
- **GitHub Username:** `mehmetkocagozz`
- **Project Role:** Lead Software Architect and Technical Lead
- **Sprint 1 Contributions (`v0.1.0-sprint1` - Completed):**
  - Designed System Context Boundary, authored the OpenAPI 3.1.0 specification (`api/openapi.yaml`), and defined HTTP 409 concurrency conflict handling.
- **Sprint 2 Contributions (`v0.2.0-sprint2` - Completed):**
  - Authored Software Architecture Documentation, C4 Models (Context, Container, Component), and UML Class, Sequence, and State Machine diagrams (`docs/sprint2/architecture/`).
- **Sprint 3 Contributions (`v0.3.1-sprint3` - Completed):**
  - Initialized the FastAPI MVP project architecture (`pyproject.toml`, `src/main.py`, `src/db.py` with thread-safe locking and domain stores) and core transactional backend endpoints (`US-01`, `US-02`, `US-04`, `US-06`).
- **Final Release Contributions (`v1.0.0` - Completed):**
  - Updated seed listing delivery windows dynamically in `src/db.py` and finalized `pyproject.toml` to version `1.0.0`.
  - Authored `docs/final/ARCHITECTURE_DEFENSE.md` mapping C4/UML architecture diagrams, `db_lock` concurrency controls, JWT QR verification, and `BR-01`–`BR-08` business rules for the final jury defense.
- **Traceability Links:**
  - **Sprint 1 Issue & PR:** [Issue #3](https://github.com/azra-428/rescuebite-surplus-food-market/issues/3) ([PR #2](https://github.com/azra-428/rescuebite-surplus-food-market/pull/2))
  - **Sprint 2 Issue & PRs:** [Issue #21](https://github.com/azra-428/rescuebite-surplus-food-market/issues/21) ([PR #33](https://github.com/azra-428/rescuebite-surplus-food-market/pull/33), [PR #34](https://github.com/azra-428/rescuebite-surplus-food-market/pull/34), [PR #54](https://github.com/azra-428/rescuebite-surplus-food-market/pull/54))
  - **Sprint 3 Issues & PRs:** [Issue #41](https://github.com/azra-428/rescuebite-surplus-food-market/issues/41), [Issue #43](https://github.com/azra-428/rescuebite-surplus-food-market/issues/43) ([PR #59](https://github.com/azra-428/rescuebite-surplus-food-market/pull/59), [PR #77](https://github.com/azra-428/rescuebite-surplus-food-market/pull/77))
  - **Final Issue & PRs:** [Issue #81](https://github.com/azra-428/rescuebite-surplus-food-market/issues/81) ([PR #89](https://github.com/azra-428/rescuebite-surplus-food-market/pull/89), [PR #90](https://github.com/azra-428/rescuebite-surplus-food-market/pull/90))

---

### 3. Anıl Güngör (220205003)
- **GitHub Username:** `anlgr`
- **Project Role:** Scrum Master and Agile Process Coach
- **Sprint 1 Contributions (`v0.1.0-sprint1` - Completed):**
  - Managed Agile sprint cadence, RACI Responsibility Matrix, and initial backlog board setup.
- **Sprint 2 Contributions (`v0.2.0-sprint2` - Completed):**
  - Authored `docs/sprint2/AGILE_AND_RACI_GOVERNANCE.md` (RACI matrix, Retrospective, Stand-ups, Impediment Log), audited Sprint 1/2 issue traceability, and co-authored `docs/sprint2/quality.md`.
- **Sprint 3 Contributions (`v0.3.1-sprint3` - Completed):**
  - Defined and assigned all Sprint 3 work-package Issues (`#41`–`#49`), administered the GitHub Projects Kanban board, authored cross-module 4A/4B route integration and concurrency tests ([PR #78](https://github.com/azra-428/rescuebite-surplus-food-market/pull/78)), enforced Git-Flow PR review governance, and coordinated Sprint 3 Teams submission.
- **Final Release Contributions (`v1.0.0` - Completed):**
  - Defined and assigned all Final Sprint work-package Issues (`#81`–`#86`), maintained RescueBite Agile Board (`Todo -> In Progress -> Done`), coordinated PR review/merge governance across Final branches (`develop -> main`), and led Agile/RACI/Risk preparation for the final jury defense.
- **Traceability Links:**
  - **Sprint 1 Issue:** [Issue #9](https://github.com/azra-428/rescuebite-surplus-food-market/issues/9)
  - **Sprint 2 Issues & PRs:** [Issue #20](https://github.com/azra-428/rescuebite-surplus-food-market/issues/20), [Issue #23](https://github.com/azra-428/rescuebite-surplus-food-market/issues/23) ([PR #16](https://github.com/azra-428/rescuebite-surplus-food-market/pull/16), [PR #27](https://github.com/azra-428/rescuebite-surplus-food-market/pull/27), [PR #52](https://github.com/azra-428/rescuebite-surplus-food-market/pull/52))
  - **Sprint 3 Issues & PRs:** [Issue #48](https://github.com/azra-428/rescuebite-surplus-food-market/issues/48), [Issue #49](https://github.com/azra-428/rescuebite-surplus-food-market/issues/49) (Authored [PR #78](https://github.com/azra-428/rescuebite-surplus-food-market/pull/78); reviewed & merged [PR #56](https://github.com/azra-428/rescuebite-surplus-food-market/pull/56), [PR #63](https://github.com/azra-428/rescuebite-surplus-food-market/pull/63), [PR #64](https://github.com/azra-428/rescuebite-surplus-food-market/pull/64), [PR #65](https://github.com/azra-428/rescuebite-surplus-food-market/pull/65), [PR #68](https://github.com/azra-428/rescuebite-surplus-food-market/pull/68), [PR #69](https://github.com/azra-428/rescuebite-surplus-food-market/pull/69), [PR #72](https://github.com/azra-428/rescuebite-surplus-food-market/pull/72), [PR #79](https://github.com/azra-428/rescuebite-surplus-food-market/pull/79))
  - **Final Issue & Board:** [Issue #86](https://github.com/azra-428/rescuebite-surplus-food-market/issues/86), [Issues #81–#86](https://github.com/azra-428/rescuebite-surplus-food-market/issues?q=is%3Aissue), [RescueBite Agile Board](https://github.com/users/azra-428/projects/1)

---

### 4. Tuğçe Ertem (230201047)
- **GitHub Username:** `tugce-951`
- **Project Role:** Quality Assurance and Test Automation Engineer
- **Sprint 1 Contributions (`v0.1.0-sprint1` - Completed):**
  - Formulated Gherkin `Given-When-Then` acceptance criteria across `US-01`–`US-08` and boundary/conflict test scenarios.
- **Sprint 2 Contributions (`v0.2.0-sprint2` - Completed):**
  - Authored ISO/IEC 25010 Non-Functional Requirements (`docs/sprint2/NFR.md`) and co-authored `docs/sprint2/quality.md`.
- **Sprint 3 Contributions (`v0.3.1-sprint3` - Completed):**
  - Implemented doorstep single-use dynamic QR verification (`US-07`, `POST /v1/deliveries/{orderId}/verify-qr`, `src/routes/qr_verification.py`).
  - Built the automated unit and API integration test suite under `tests/` (`test_delivery_qr.py`, `test_mvp_api.py`), exceeding the `>= 50%` code coverage target in GitHub Actions CI.
- **Final Release Contributions (`v1.0.0` - Completed):**
  - Implemented end-to-end automated workflow tests (`tests/test_e2e_workflow.py`) covering `US-01` through `US-08`, and added JUnit XML & HTML test report generation to CI.
  - Authored `docs/final/TEST_REPORT.md`, `docs/final/SONARQUBE_REPORT.md`, and archived CI/SonarQube verification screenshots under `docs/final/evidence/`.
- **Traceability Links:**
  - **Sprint 1 Issue:** [Issue #6](https://github.com/azra-428/rescuebite-surplus-food-market/issues/6)
  - **Sprint 2 Issues & PRs:** [Issue #19](https://github.com/azra-428/rescuebite-surplus-food-market/issues/19), [Issue #23](https://github.com/azra-428/rescuebite-surplus-food-market/issues/23), [Issue #50](https://github.com/azra-428/rescuebite-surplus-food-market/issues/50) ([PR #32](https://github.com/azra-428/rescuebite-surplus-food-market/pull/32), [PR #53](https://github.com/azra-428/rescuebite-surplus-food-market/pull/53), [PR #55](https://github.com/azra-428/rescuebite-surplus-food-market/pull/55), [PR #58](https://github.com/azra-428/rescuebite-surplus-food-market/pull/58))
  - **Sprint 3 Issue & PRs:** [Issue #46](https://github.com/azra-428/rescuebite-surplus-food-market/issues/46) ([PR #64](https://github.com/azra-428/rescuebite-surplus-food-market/pull/64), [PR #69](https://github.com/azra-428/rescuebite-surplus-food-market/pull/69), [PR #70](https://github.com/azra-428/rescuebite-surplus-food-market/pull/70), [PR #88](https://github.com/azra-428/rescuebite-surplus-food-market/pull/88))
  - **Final Issues & PRs:** [Issue #84](https://github.com/azra-428/rescuebite-surplus-food-market/issues/84), [Issue #85](https://github.com/azra-428/rescuebite-surplus-food-market/issues/85) ([PR #93](https://github.com/azra-428/rescuebite-surplus-food-market/pull/93), [PR #95](https://github.com/azra-428/rescuebite-surplus-food-market/pull/95), [PR #97](https://github.com/azra-428/rescuebite-surplus-food-market/pull/97), [PR #98](https://github.com/azra-428/rescuebite-surplus-food-market/pull/98), [PR #99](https://github.com/azra-428/rescuebite-surplus-food-market/pull/99))

---

### 5. Azra Dostbil (230204031)
- **GitHub Username:** `azra-428`
- **Project Role:** DevOps and CI/CD Infrastructure Engineer
- **Sprint 1 Contributions (`v0.1.0-sprint1` - Completed):**
  - Configured Git-Flow branching policies, branch protection rulesets, PR/Issue templates, and `v0.1.0-sprint1` release tag.
- **Sprint 2 Contributions (`v0.2.0-sprint2` - Completed):**
  - Managed branch protection (`protect-main`), CI contract validation workflow, and `v0.2.0-sprint2` GitHub Release packaging.
- **Sprint 3 Contributions (`v0.3.1-sprint3` - Completed):**
  - Upgraded GitHub Actions CI pipeline (`.github/workflows/ci-quality-gate.yml`) with automated `pytest` execution, enforced `>= 50%` coverage gate (`--cov-fail-under=50`), and coverage report artifact uploads.
  - Added `Dockerfile`, `docker-compose.yml`, Sprint 3 `README.md` run instructions, and managed `develop -> main` release packaging (`v0.3.0-sprint3`, `v0.3.1-sprint3`).
- **Final Release Contributions (`v1.0.0` - Completed):**
  - Hardened `docker-compose.yml` with `RESCUEBITE_JWT_SECRET` and container healthcheck, added `sonar-project.properties` for SonarQube static analysis, updated `README.md` final run/SonarQube instructions, and published the official `v1.0.0` GitHub Release.
- **Traceability Links:**
  - **Sprint 1 Issue:** [Issue #5](https://github.com/azra-428/rescuebite-surplus-food-market/issues/5)
  - **Sprint 2 Issue & PRs:** [Issue #24](https://github.com/azra-428/rescuebite-surplus-food-market/issues/24) ([PR #25](https://github.com/azra-428/rescuebite-surplus-food-market/pull/25), [PR #37](https://github.com/azra-428/rescuebite-surplus-food-market/pull/37), [PR #51](https://github.com/azra-428/rescuebite-surplus-food-market/pull/51))
  - **Sprint 3 Issues & PRs:** [Issue #47](https://github.com/azra-428/rescuebite-surplus-food-market/issues/47), [Issue #49](https://github.com/azra-428/rescuebite-surplus-food-market/issues/49) ([PR #63](https://github.com/azra-428/rescuebite-surplus-food-market/pull/63), [PR #67](https://github.com/azra-428/rescuebite-surplus-food-market/pull/67), [PR #71](https://github.com/azra-428/rescuebite-surplus-food-market/pull/71), [PR #73](https://github.com/azra-428/rescuebite-surplus-food-market/pull/73), [PR #75](https://github.com/azra-428/rescuebite-surplus-food-market/pull/75), [PR #76](https://github.com/azra-428/rescuebite-surplus-food-market/pull/76), [PR #79](https://github.com/azra-428/rescuebite-surplus-food-market/pull/79))
  - **Final Issues & PRs:** [Issue #82](https://github.com/azra-428/rescuebite-surplus-food-market/issues/82), [Issue #85](https://github.com/azra-428/rescuebite-surplus-food-market/issues/85), [Issue #86](https://github.com/azra-428/rescuebite-surplus-food-market/issues/86) ([PR #87](https://github.com/azra-428/rescuebite-surplus-food-market/pull/87), [PR #94](https://github.com/azra-428/rescuebite-surplus-food-market/pull/94), [PR #96](https://github.com/azra-428/rescuebite-surplus-food-market/pull/96) and `v1.0.0` Release PR)

---

### 6. Muhammed Fatih Ağaç (230201009)
- **GitHub Username:** `macig102`
- **Project Role:** Implementation and Integration Engineer
- **Sprint 1 Contributions (`v0.1.0-sprint1` - Completed):**
  - Coordinated API-UI contract alignment and discovery/order workflow integration definitions (`US-03`, `US-05`, `US-06`).
- **Sprint 2 Contributions (`v0.2.0-sprint2` - Completed):**
  - Created interactive Figma UI/UX prototypes, HTML templates, and multi-actor User-Flow specifications (`docs/sprint2/design/`).
- **Sprint 3 Contributions (`v0.3.1-sprint3` - Completed):**
  - Implemented listing discovery & geolocation/dietary filtering (`GET /v1/listings`) and sequential order preparation status endpoints (`GET /v1/orders/{id}`, `PATCH /v1/orders/{id}/status` with `409 INVALID_STATUS_TRANSITION`).
  - Integrated interactive MVP Web UI templates served from FastAPI and connected `Home`, `OfferList`, and `ClaimOffer` screens to live backend REST endpoints.
- **Final Release Contributions (`v1.0.0` - Completed):**
  - Completed interactive offer creation, store approval, order checkout, courier claim, and QR verification UI forms and built the guided end-to-end Docker demo workflow in the browser.
- **Traceability Links:**
  - **Sprint 1 Issue:** [Issue #7](https://github.com/azra-428/rescuebite-surplus-food-market/issues/7)
  - **Sprint 2 Issue & PRs:** [Issue #22](https://github.com/azra-428/rescuebite-surplus-food-market/issues/22) ([PR #35](https://github.com/azra-428/rescuebite-surplus-food-market/pull/35), [PR #36](https://github.com/azra-428/rescuebite-surplus-food-market/pull/36), [PR #56](https://github.com/azra-428/rescuebite-surplus-food-market/pull/56))
  - **Sprint 3 Issues & PRs:** [Issue #42](https://github.com/azra-428/rescuebite-surplus-food-market/issues/42), [Issue #45](https://github.com/azra-428/rescuebite-surplus-food-market/issues/45) ([PR #60](https://github.com/azra-428/rescuebite-surplus-food-market/pull/60), [PR #68](https://github.com/azra-428/rescuebite-surplus-food-market/pull/68))
  - **Final Issue & PRs:** [Issue #83](https://github.com/azra-428/rescuebite-surplus-food-market/issues/83) ([PR #91](https://github.com/azra-428/rescuebite-surplus-food-market/pull/91), [PR #92](https://github.com/azra-428/rescuebite-surplus-food-market/pull/92))
