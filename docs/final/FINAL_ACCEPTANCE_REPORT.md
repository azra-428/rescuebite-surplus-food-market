# Final Semester Project Acceptance & Verification Report

**Project:** Neighborhood Surplus Food Market (*RescueBite*)  
**Course:** BM321 / SENG 321 – Software Engineering Project  
**Team:** Team 13  
**Prepared By:** Zeynep Bozdemir (230203005) — *Product Owner & Requirements Engineer*  
**Submission Deadline:** December 27, 2026  
**Final Release Tag:** `v1.0.0`  
**GitHub Repository:** `https://github.com/azra-428/rescuebite-surplus-food-market`  

---

## 1. Functional Requirements & User Story Verification (`US-01` – `US-08`)

| Story / FR | Feature & Endpoint | Acceptance Criteria | Verification | Status |
|---|---|---|---|---|
| **US-01 / FR-01** | Store Approval (`PATCH /v1/admin/stores/{storeId}/approve`) | Admin role guard (`403 FORBIDDEN`); unapproved store cannot publish listings (`403 STORE_NOT_APPROVED`). | API Integration & E2E | ✅ PASS |
| **US-02 / FR-02** | Transparent Listing (`POST /v1/listings`) | Enforces Zero Mystery Box rule (`items[]` `minItems: 1`, `400 VALIDATION_ERROR`). | Unit & Integration | ✅ PASS |
| **US-03 / FR-03** | Discovery & Filtering (`GET /v1/listings`, `GET /v1/listings/{id}`) | Filters by coordinates, radius, category, and dietary preferences; returns active itemized listings. | Integration & UI | ✅ PASS |
| **US-04 / FR-04** | Atomic Order Placement (`POST /v1/orders`) | Thread-safe stock lock (`db_lock`), generates single-use `deliveryQrToken`, prevents overselling (`409 LISTING_SOLD_OUT`). | Concurrency & E2E | ✅ PASS |
| **US-05 / FR-05** | Order Lifecycle (`PATCH /v1/orders/{orderId}/status`) | Enforces sequential `PLACED -> PREPARING -> READY_FOR_COURIER`; rejects skipped jumps (`409 INVALID_STATUS_TRANSITION`). | Integration & UI | ✅ PASS |
| **US-06 / FR-06** | Atomic Courier Claim (`GET /v1/deliveries/available`, `POST /v1/deliveries/{id}/claim`) | First courier claims (`200`, `IN_DELIVERY`); concurrent claims return `409 DELIVERY_ALREADY_CLAIMED`. | Concurrency & E2E | ✅ PASS |
| **US-07 / FR-07** | Dynamic QR Verification (`POST /v1/deliveries/{orderId}/verify-qr`) | Validates JWT Bearer courier role, single-use QR (`hmac.compare_digest`), and delivery window (`409` on replay/expiry). | Unit, Concurrency & E2E | ✅ PASS |
| **US-08 / FR-08** | Food Waste Metrics (`GET /v1/metrics/food-waste`) | Aggregates `totalDeliveredOrders`, `totalRescuedWeightKg`, and `co2EmissionsPreventedKg` strictly from `DELIVERED` orders. | Unit (`TC-UNIT-08`) & Integration | ✅ PASS |

---

## 2. Final Deliverable Compliance Checklist

| Final Requirement | Artifact / Verification Location | Status |
|---|---|---|
| Single-command Docker deployment | `Dockerfile`, `docker-compose.yml` (`docker compose up --build`) | ✅ Verified *(Azra Dostbil)* |
| Automated Unit, Integration & E2E Tests + Reports | `tests/`, `src/services/tests/`, `docs/final/TEST_REPORT.md` & GitHub Actions artifacts | ✅ Verified *(Tuğçe Ertem)* |
| SonarQube Static Code Analysis & Technical Debt Report | `sonar-project.properties`, `docs/final/SONARQUBE_REPORT.md` | ✅ Verified *(Azra Dostbil & Tuğçe Ertem)* |
| System Architecture & Diagrams (C4 + UML) | `docs/sprint2/architecture/` (`c4-context/container/component`, `uml-class/sequence/state-machine`) | ✅ Verified *(Mehmet Kocagöz)* |
| UI/UX Prototypes & Live Web Integration | `docs/sprint2/design/` & FastAPI `/ui` templates (`app.js`) | ✅ Verified *(Muhammed Fatih Ağaç)* |
| Agile Process, RACI, Issues & PR Traceability | `CONTRIBUTIONS.md`, `docs/sprint2/AGILE_AND_RACI_GOVERNANCE.md`, GitHub Issues/PRs | ✅ Verified *(Anıl Güngör)* |
| SRS, Backlog & Requirements Alignment | `docs/sprint2/SRS.md` (`BR-01`–`BR-08` aligned with `quality.md`), `docs/sprint2/Backlog.md` | ✅ Verified *(Zeynep Bozdemir)* |

---

## 3. Product Owner Final Sign-Off
- **Release Decision:** **APPROVED for Final Release (`v1.0.0`)**
- All core functional requirements (`US-01`–`US-08`), concurrency guards (`HTTP 409`), transparent surplus food business rules (`BR-01`–`BR-08`), Docker startup, automated testing, and static analysis artifacts are aligned for the December 27, 2026 final evaluation.
