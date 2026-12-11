# Product Backlog (Sprint 1, Sprint 2 & Sprint 3 MVP)
**Project:** Neighborhood Surplus Food Market (*RescueBite*)  
**Repository:** `https://github.com/azra-428/rescuebite-surplus-food-market`  
**Role:** Product Owner & Requirements Engineer (Zeynep Bozdemir)  

---

## Core Product User Stories (`US-01` – `US-08`)

### US-01: Platform Admin Store Approval
- **Description:** As a platform admin, I want to inspect and approve merchant hygiene certificates, so that only verified stores can publish surplus food listings.
- **Definition of Ready (DoR):** Admin role guard, `isApproved` state, and `PATCH /admin/stores/{storeId}/approve` contract defined.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* a registered store with valid hygiene credentials, *when* admin calls `PATCH /admin/stores/{storeId}/approve` with `isApproved=true`, *then* HTTP `200` is returned and `isApproved` becomes `true`.
  - *Given* an unapproved store (`isApproved=false`), *when* the store calls `POST /listings`, *then* HTTP `403` is returned with code `STORE_NOT_APPROVED`.
- **Target Sprint:** Sprint 3 MVP (Must) | **Dependencies:** None | **Effort:** 3 SP | **Owner:** Mehmet Kocagöz

### US-02: Transparent Surplus Food Listing Creation
- **Description:** As an approved store, I want to publish surplus listings with explicit item names, quantities, units, allergens, prices, weight, and delivery window, so that customers know exactly what they are purchasing with zero mystery boxes.
- **Definition of Ready (DoR):** Approved store prerequisite, `items` (`minItems: 1`) schema, and delivery interval rules defined.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* an approved merchant with valid `BearerAuth`, *when* they submit `POST /listings` with at least one itemized food entry, allergens, quantities, and a valid `[deliveryStart, deliveryEnd)` window, *then* HTTP `201` is returned with status `AVAILABLE` and itemized contents saved.
  - *Given* an approved merchant submits `POST /listings` with an empty `items` array or invalid delivery window, *when* the request is processed, *then* HTTP `400` is returned and no listing is created.
- **Target Sprint:** Sprint 3 MVP (Must) | **Dependencies:** US-01 | **Effort:** 3 SP | **Owner:** Mehmet Kocagöz

### US-03: Listing Discovery & Filtering
- **Description:** As a customer, I want to browse and filter active surplus food listings by coordinates/radius, category, and dietary preferences, so that I can find suitable food nearby.
- **Definition of Ready (DoR):** Query parameters (`latitude`, `longitude`, `radiusKm`, `category`, `dietaryPreference`) and response schema defined.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* active listings exist in the area, *when* a customer calls `GET /listings` with valid filter parameters, *then* HTTP `200` is returned with matching active listings showing itemized contents and allergens.
  - *Given* no active listings match the requested filters, *when* a customer calls `GET /listings`, *then* HTTP `200` is returned with an empty list `[]`.
- **Target Sprint:** Sprint 3 MVP (Must) | **Dependencies:** US-02 | **Effort:** 3 SP | **Owner:** Muhammed Fatih Ağaç

### US-04: Atomic Order Placement & Stock Lock (`409`)
- **Description:** As a customer, I want to reserve a surplus food listing with a delivery address and sandbox payment token, so that my order is secured without overselling.
- **Definition of Ready (DoR):** Atomic stock decrement rule, `NewOrder` schema, and `409 LISTING_SOLD_OUT` / `409 PAYMENT_AUTHORIZATION_FAILED` responses defined.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* an `AVAILABLE` listing has `availableListingQuantity >= 1` and a valid `paymentToken`, *when* a customer submits `POST /orders`, *then* HTTP `201` is returned, stock is decremented atomically, order starts in `PLACED`, and `deliveryQrToken` is generated.
  - *Given* listing stock is depleted concurrently or payment authorization fails, *when* a customer submits `POST /orders`, *then* HTTP `409` is returned with `LISTING_SOLD_OUT` or `PAYMENT_AUTHORIZATION_FAILED` and no invalid order is created.
- **Target Sprint:** Sprint 3 MVP (Must) | **Dependencies:** US-03 | **Effort:** 3 SP | **Owner:** Mehmet Kocagöz

### US-05: Order Lifecycle & Dynamic QR Token
- **Description:** As a customer and merchant, I want to track order status and manage sequential preparation states (`PLACED -> PREPARING -> READY_FOR_COURIER`), so that pickup and doorstep handover stay synchronized.
- **Definition of Ready (DoR):** Allowed state transitions and `deliveryQrToken` structure defined.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* an order is in `PLACED`, *when* the owning merchant calls `PATCH /orders/{orderId}/status` with `PREPARING` (and then `READY_FOR_COURIER`), *then* HTTP `200` is returned with the updated status.
  - *Given* a merchant attempts an invalid state jump (such as `PLACED` directly to `READY_FOR_COURIER`), *when* `PATCH /orders/{orderId}/status` is called, *then* HTTP `409` is returned with `INVALID_STATUS_TRANSITION`.
- **Target Sprint:** Sprint 3 MVP (Must) | **Dependencies:** US-04 | **Effort:** 2 SP | **Owner:** Muhammed Fatih Ağaç

### US-06: Courier Pickup Feed & Atomic Claim (`409`)
- **Description:** As a courier, I want to list orders in `READY_FOR_COURIER` state and claim a delivery atomically, so that two couriers never claim the same order.
- **Definition of Ready (DoR):** `GET /deliveries/available` and `POST /deliveries/{orderId}/claim` concurrency rules defined.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* an order is in `READY_FOR_COURIER`, *when* Courier A calls `POST /deliveries/{orderId}/claim`, *then* HTTP `200` is returned, `courierId` is assigned, and status moves to `IN_DELIVERY`.
  - *Given* the order is already claimed by another courier, *when* Courier B calls `POST /deliveries/{orderId}/claim`, *then* HTTP `409` is returned with `DELIVERY_ALREADY_CLAIMED`.
- **Target Sprint:** Sprint 3 MVP (Must) | **Dependencies:** US-05 | **Effort:** 3 SP | **Owner:** Mehmet Kocagöz

### US-07: Doorstep Single-Use QR Verification
- **Description:** As an assigned courier, I want to verify the customer's single-use QR token at the doorstep, so that delivery completion is authentic and replay-safe.
- **Definition of Ready (DoR):** QR single-use check, delivery window check, and `DELIVERED` transition defined.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* an order is in `IN_DELIVERY` within the active delivery window and the assigned courier submits a valid unused `deliveryQrToken`, *when* `POST /deliveries/{orderId}/verify-qr` is called, *then* HTTP `200` is returned, status becomes `DELIVERED`, `deliveredAt` is set, and the token is invalidated.
  - *Given* the delivery window has expired or the QR token is invalid/already used, *when* `POST /deliveries/{orderId}/verify-qr` is called, *then* HTTP `409` is returned with `EXPIRED_DELIVERY_WINDOW` or `INVALID_QR_VERIFICATION`.
- **Target Sprint:** Sprint 3 MVP (Must) | **Dependencies:** US-06 | **Effort:** 3 SP | **Owner:** Tuğçe Ertem

### US-08: Food Waste Rescue Metrics
- **Description:** As a user or admin, I want to query cumulative rescued food weight, delivered order count, and prevented CO2 emissions, so that environmental impact is verifiable.
- **Definition of Ready (DoR):** Aggregation rule including only `DELIVERED` orders defined.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* orders exist across `DELIVERED`, `CANCELLED`, or active states, *when* `GET /metrics/food-waste` is called, *then* HTTP `200` is returned aggregating weight and counts strictly from `DELIVERED` orders.
  - *Given* an order is `CANCELLED` or not yet `DELIVERED`, *when* metrics are calculated, *then* its weight is excluded from `totalRescuedWeightKg`.
- **Target Sprint:** Sprint 3 MVP (Must) | **Dependencies:** US-07 | **Effort:** 2 SP | **Owner:** Zeynep Bozdemir

---

## Sprint 1 Backlog (Completed — Inception, Contract & Governance)

### US-09: Project Proposal, Scope & RACI Governance
- **Description:** As a Product Owner, I want a clear project proposal, system boundary, and RACI governance matrix, so that team roles and transparent listing rules are aligned.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* project scope and stakeholder roles are defined, *when* Sprint 1 docs are reviewed, *then* proposal, boundary, and RACI matrix are committed and approved.
- **Effort:** 3 SP | **Owner:** Zeynep Bozdemir | **Status:** Done

### US-10: OpenAPI 3.1.0 Contract & Schema Definition
- **Description:** As a Lead Architect, I want a complete `api/openapi.yaml` specification with transparent `items` enforcement (`minItems: 1`) and `409` conflict schemas, so that implementation and testing share a single contract.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* domain endpoints and models are designed, *when* `api/openapi.yaml` is validated in CI, *then* OpenAPI 3.1.0 structure, security schemes, and required schemas pass validation.
- **Effort:** 5 SP | **Owner:** Mehmet Kocagöz | **Status:** Done

### US-11: Git-Flow Repository Setup & CI Quality Gate
- **Description:** As a DevOps Engineer, I want protected branches (`main`, `develop`), PR templates, and initial GitHub Actions CI checks, so that repository history and quality rules are enforced.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* repository settings and `.github/workflows/ci-quality-gate.yml` are configured, *when* a PR is opened, *then* automated checks run without bypassing review gates.
- **Effort:** 3 SP | **Owner:** Anıl Güngör & Azra Dostbil | **Status:** Done

---

## Sprint 2 Backlog (Completed — Detailed Specification, Design & Architecture)

### US-12: Detailed SRS (`docs/sprint2/SRS.md`) & Refined Product Backlog
- **Description:** As a Requirements Engineer, I want detailed functional requirements (`FR-01`–`FR-09`) with OpenAPI traceability and a refined backlog with acceptance criteria, so that development has unambiguous specifications.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* `api/openapi.yaml` is baselined, *when* `SRS.md` and `Backlog.md` are reviewed, *then* every `FR` maps to `US-01`–`US-08` and exact OpenAPI endpoints/error codes.
- **Dependencies:** US-09, US-10 | **Effort:** 5 SP | **Owner:** Zeynep Bozdemir | **Status:** Done

### US-13: Measurable NFRs (`docs/sprint2/NFR.md`) & Quality Plan (`docs/sprint2/quality.md`)
- **Description:** As QA and DevOps leads, we want measurable non-functional requirements (`NFR-01`–`NFR-13`) and a Sprint 2/3 test strategy, so that performance, security, and `>= 50%` test coverage targets are verifiable.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* functional requirements are defined, *when* `NFR.md` and `quality.md` are reviewed, *then* numeric thresholds and verification methods are documented.
- **Dependencies:** US-12 | **Effort:** 5 SP | **Owner:** Tuğçe Ertem, Anıl Güngör, Azra Dostbil | **Status:** Done

### US-14: Figma UI/UX Prototypes & User Flows (`docs/sprint2/design/`)
- **Description:** As an Implementation & Integration engineer, I want UI screens and user-flow diagrams covering transparent listings, order checkout/QR, and store approval, so that frontend implementation aligns with business rules.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* SRS flows are defined, *when* prototypes and flow diagrams are reviewed, *then* itemized contents, allergen tags, and QR handover steps are clearly represented.
- **Dependencies:** US-12 | **Effort:** 5 SP | **Owner:** Muhammed Fatih Ağaç | **Status:** Done

### US-15: Software Architecture C4 & UML Diagrams (`docs/sprint2/architecture/`)
- **Description:** As a Lead Architect, I want C4 (Context, Container, Component) and UML diagrams aligned with `api/openapi.yaml`, so that service boundaries and domain entities are clearly documented.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* `api/openapi.yaml` is defined, *when* architecture diagrams are reviewed, *then* boundaries, containers, components, and domain entities match the contract.
- **Dependencies:** US-10 | **Effort:** 5 SP | **Owner:** Mehmet Kocagöz | **Status:** Done

---

## Sprint 3 Backlog (Active — Working MVP, CI Pipeline & >= 50% Unit Test Coverage)

### US-16: Working MVP Implementation (`US-01` – `US-08` End-to-End)
- **Description:** As a team, we implement the first working version of the RescueBite MVP covering store approval, transparent itemized listings, atomic checkout (`409`), preparation lifecycle, courier claim (`409`), single-use QR verification, and `DELIVERED` waste metrics.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* the MVP application is built and running, *when* core flows (`US-01`–`US-08`) are executed, *then* transparent listing rules, state transitions, and `409` conflict guards work according to `api/openapi.yaml`.
- **Dependencies:** US-01 through US-08, US-12, US-14, US-15 | **Effort:** 8 SP | **Owner:** Mehmet Kocagöz, Muhammed Fatih Ağaç, Tuğçe Ertem | **Status:** In Progress

### US-17: Automated CI Pipeline & Unit Test Suite (`>= 50%` Code Coverage)
- **Description:** As QA, DevOps, and Product Owner, we configure GitHub Actions CI to run automated unit tests achieving at least 50% code coverage and verify all Sprint 3 release artifacts before December 14, 2026.
- **Acceptance Criteria (Given / When / Then):**
  - *Given* code is pushed or a PR is opened on `https://github.com/azra-428/rescuebite-surplus-food-market`, *when* GitHub Actions CI runs, *then* automated unit tests pass with `>= 50%` code coverage and OpenAPI/quality checks succeed.
  - *Given* Sprint 3 release tag is created, *when* submitted on Microsoft Teams by December 14, 2026, *then* repo link, tag, member responsibilities, Issue/PR/CI/test/doc links, and system link (where applicable) are provided.
- **Dependencies:** US-13, US-16 | **Effort:** 5 SP | **Owner:** Anıl Güngör, Azra Dostbil, Tuğçe Ertem, Zeynep Bozdemir | **Status:** In Progress

---

## Out-of-Scope / Deferred Beyond MVP
- Live production banking gateway integration (sandbox `paymentToken` is used for MVP).
- Real-time turn-by-turn map navigation animation.
- Multi-store shopping cart consolidation and automated POS/ERP hardware sync.
