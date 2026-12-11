# Sprint 3 MVP Acceptance & Verification Report

**Project:** Neighborhood Surplus Food Market (*RescueBite*)  
**Course:** BM321 / SENG 321 – Software Engineering Project  
**Team:** Team 13  
**Prepared By:** Zeynep Bozdemir (230203005) — *Product Owner & Requirements Engineer*  
**Target Release:** `v0.3.0-sprint3`  
**Repository:** `https://github.com/azra-428/rescuebite-surplus-food-market`  

---

## 1. MVP Core Functionality Acceptance Checklist (`US-01` – `US-08`)

| Story ID | Feature / Endpoint | Acceptance Criteria Verified | Result |
|---|---|---|---|
| **US-01** | Store Approval (`PATCH /v1/admin/stores/{id}/approve`) | Unapproved store gets `403 STORE_NOT_APPROVED`; approved store publishes listings (`200`). | ✅ PASS |
| **US-02** | Transparent Listing (`POST /v1/listings`) | Empty `items[]` rejected (`400`); itemized listing created as `AVAILABLE` (`201`). | ✅ PASS |
| **US-03** | Discovery & Filter (`GET /v1/listings`) | Filters by radius, category, and dietary tags; displays itemized contents & allergens (`200`). | ✅ PASS |
| **US-04** | Atomic Order Lock (`POST /v1/orders`) | Decrements stock atomically (`201`, `PLACED`, QR generated); depleted stock returns `409 LISTING_SOLD_OUT`. | ✅ PASS |
| **US-05** | Order Lifecycle (`PATCH /v1/orders/{id}/status`) | Enforces `PLACED -> PREPARING -> READY_FOR_COURIER`; invalid jumps return `409 INVALID_STATUS_TRANSITION`. | ✅ PASS |
| **US-06** | Atomic Courier Claim (`POST /v1/deliveries/{id}/claim`) | First courier claims (`200`, `IN_DELIVERY`); concurrent claim returns `409 DELIVERY_ALREADY_CLAIMED`. | ✅ PASS |
| **US-07** | Dynamic QR Handover (`POST /v1/deliveries/{id}/verify-qr`) | Valid single-use QR transitions to `DELIVERED` (`200`); reused/expired QR returns `409`. | ✅ PASS |
| **US-08** | Food Waste Metrics (`GET /v1/metrics/food-waste`) | Aggregates `totalRescuedWeightKg`, `totalDeliveredOrders`, `co2EmissionsPreventedKg` strictly from `DELIVERED` orders. | ✅ PASS |

---

## 2. Sprint 3 Quality & CI Gate Verification
- **GitHub Actions CI Pipeline:** Automated tests & OpenAPI contract validation pass on `develop` (`RescueBite Quality & OpenAPI Contract CI Gate`).
- **Unit & API Test Coverage:** Achieved `>= 50%` code coverage (verified via CI coverage report and `TC-UNIT-08`).
- **Traceability:** All Sprint 3 commits, Issues, and Pull Requests follow Git-Flow targeting `develop` and `main`.

---

## 3. Acceptance Sign-Off
- **Status:** **ACCEPTED (`v0.3.0-sprint3` MVP)**
- All Sprint 3 MVP user stories (`US-01` through `US-08`) and CI quality gates have been verified on `develop`.
