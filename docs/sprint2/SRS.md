# Software Requirements Specification (SRS)
**Project:** Neighborhood Surplus Food Market (*RescueBite*)  
**Course:** BM321 / SENG 321 – Software Engineering Project  
**Version:** 2.0 (Sprint 2)  
**Team:** Team 13  

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional requirements, non-functional summary, external interfaces, and system assumptions for **RescueBite**, a neighborhood surplus food marketplace. It serves as the authoritative baseline for architecture, UI/UX design, implementation, and quality assurance.

### 1.2 Scope
RescueBite enables verified local bakeries, cafes, and grocery stores to list end-of-day surplus food items with **fully transparent, itemized contents, explicit quantities, allergen declarations, and discounted prices** (strictly avoiding surprise or mystery packages). Customers inspect exact contents before ordering, merchants manage order preparation, local couriers handle doorstep delivery, and handover is verified via a dynamic, single-use QR token. The platform also tracks cumulative food waste diversion and CO2 prevention metrics.

---

## 2. Functional Requirements

| ID | Description | MoSCoW | Acceptance Criteria |
|---|---|---|---|
| **FR-01** | **Store Registration Approval:** Platform Admin can approve or suspend merchant accounts after reviewing hygiene licenses (`PATCH /admin/stores/{storeId}/approve`). | Must | Unapproved stores receive `HTTP 403 STORE_NOT_APPROVED` when attempting to create listings; approved stores can publish listings immediately. |
| **FR-02** | **Transparent Listing Creation:** Approved merchants can create itemized surplus food listings with item names, quantities, units, allergens, prices, weight, and delivery windows (`POST /listings`). | Must | Listing is persisted with status `AVAILABLE` (`HTTP 201`); requests missing itemized `items` array or required fields return `HTTP 400`. |
| **FR-03** | **Geolocation & Dietary Listing Discovery:** Customers can browse and filter active listings by latitude, longitude, radius (km), category, and dietary preferences (`GET /listings`, `GET /listings/{listingId}`). | Must | Returns only active listings matching filters with complete itemized breakdown and allergen alerts (`HTTP 200`). |
| **FR-04** | **Atomic Order Placement:** Customers can reserve a listing with delivery address and sandbox payment token (`POST /orders`). | Must | Stock is decremented atomically, order starts as `PLACED`, and a unique `deliveryQrToken` is generated (`HTTP 201`). Concurrent depletion or payment failure returns `HTTP 409`. |
| **FR-05** | **Order Preparation Lifecycle:** Merchants can transition their own orders sequentially from `PLACED` → `PREPARING` → `READY_FOR_COURIER` (`PATCH /orders/{orderId}/status`). | Must | Invalid transitions return `HTTP 409 INVALID_STATUS_TRANSITION`; non-owner merchants receive `HTTP 403`. |
| **FR-06** | **Atomic Courier Delivery Claim:** Couriers can view `READY_FOR_COURIER` orders near their coordinates (`GET /deliveries/available`) and claim a delivery (`POST /deliveries/{orderId}/claim`). | Must | First courier transitions order to `IN_DELIVERY` (`HTTP 200`); concurrent claims by other couriers return `HTTP 409 DELIVERY_ALREADY_CLAIMED`. |
| **FR-07** | **Dynamic QR Handover Verification:** Assigned couriers scan and submit the customer's single-use QR token at doorstep delivery (`POST /deliveries/{orderId}/verify-qr`). | Must | Valid token within delivery window transitions order to `DELIVERED` and sets `deliveredAt`. Reused/invalid tokens or expired windows return `HTTP 409`. |
| **FR-08** | **Food Waste Rescue Metrics:** Users and stakeholders can query cumulative rescued food weight (kg), delivered orders, and prevented CO2 emissions (`GET /metrics/food-waste`). | Should | Metrics aggregate exclusively from `DELIVERED` orders; cancelled or unfulfilled orders are strictly excluded. |
| **FR-09** | **Order Tracking & Notifications:** Customers and merchants receive status updates throughout the order lifecycle (`GET /orders/{orderId}` + Notification Handler). | Should | Order detail endpoint returns current status, assigned courier, and QR token for authorized users (`HTTP 200`). |

---

## 3. Non-Functional Requirements (Summary)
*(Detailed quality measures and verification methods are specified in `docs/sprint2/NFR.md`.)*

* **Performance:** Standard read endpoints (`GET /listings`) shall respond within 300ms (p95) under normal load.
* **Concurrency & Data Integrity:** Stock reservation and courier claiming must enforce atomic transactions to prevent overselling or double-assignment (`HTTP 409 Conflict`).
* **Security:** All state-changing endpoints require JWT Bearer authentication (`BearerAuth`) with strict Role-Based Access Control (Customer, Merchant, Courier, Admin).
* **Reliability & Error Handling:** All API error responses must conform to RFC 7807 / RFC 9457 (`application/problem+json`).
* **Usability:** Every listing must visibly display itemized contents and allergen warnings prior to checkout.

---

## 4. External Interfaces
* **API Contract Reference:** All RESTful endpoints, request/response schemas, security schemes, and error models are formally defined in [`api/openapi.yaml`](../../api/openapi.yaml) (OpenAPI 3.1.0, base URL: `https://api.rescuebite.local/v1`).
* **Identity Provider:** External JWT Bearer token issuance and verification.
* **Sandbox Payment Gateway:** Simulates payment authorization via `paymentToken` during checkout.
* **Notification Service:** Delivers order preparation and doorstep delivery alerts to users.

---

## 5. Assumptions & Dependencies
* **Assumptions:** Merchants accurately declare food weights, quantities, and allergens; customers and couriers have internet-enabled devices capable of displaying/scanning QR codes.
* **Dependencies:** Availability of geolocation coordinates for radius filtering, sandbox payment gateway uptime for order creation, and adherence to the OpenAPI 3.1.0 specification across frontend and backend teams.
  ---

## 6. Domain Definitions (Glossary)

| Term | Definition |
|---|---|
| **Transparent Surplus Listing** | A food listing that explicitly itemizes every food item (`items[]` with `minItems: 1`), quantity, unit, allergen list, and discounted price. Mystery/surprise boxes are strictly prohibited. |
| **Available Listing** | A listing with `status = AVAILABLE`, `availableListingQuantity >= 1`, and an unexpired `[deliveryStart, deliveryEnd)` window. |
| **Dual Quantity Model** | Separation between `initialListingQuantity` / `availableListingQuantity` (sellable bundle stock) and `items[].quantity` (exact item count inside each bundle). |
| **Dynamic Single-Use QR Token** | An HMAC-signed `deliveryQrToken` generated at order placement (`PLACED`), valid only while `status = IN_DELIVERY` and within `[deliveryStart, deliveryEnd)`. Invalidated immediately upon `DELIVERED`. |
| **Rescued Food Weight** | Cumulative `totalWeightKg` summed exclusively from orders in `DELIVERED` state. |

---

## ## 7. Business Rules (`BR-01` – `BR-08`)

| Rule ID | Business Rule | Enforced At |
|---|---|---|
| **BR-01** | **Zero Mystery Box:** `POST /listings` must contain `items` with at least 1 explicit item (`minItems: 1`). | `api/openapi.yaml`, Listing Service (`TC-UNIT-01`) |
| **BR-02** | **Dual Quantity Modeling:** `initialListingQuantity` / `availableListingQuantity` tracks bundle stock independently from `items[].quantity` (item count per bundle). | Listing Entity (`TC-UNIT-02`) |
| **BR-03** | **Store Approval Gate:** Only stores with `isApproved = true` may publish listings (`403 STORE_NOT_APPROVED`). | Store Guard (`TC-INT-01`) |
| **BR-04** | **Valid Delivery Window:** `deliveryEnd` must be strictly greater than `deliveryStart` and not in the past (`400 INVALID_PICKUP_INTERVAL`). | Request Validation (`TC-UNIT-03`) |
| **BR-05** | **Atomic Stock & Courier Lock:** `POST /orders` decrements stock atomically (`409 LISTING_SOLD_OUT`), and `POST /deliveries/{id}/claim` assigns one courier (`409 DELIVERY_ALREADY_CLAIMED`). | Repository Transactions (`TC-INT-02`, `TC-INT-03`) |
| **BR-06** | **Sequential Order Lifecycle:** Store preparation follows `PLACED -> PREPARING -> READY_FOR_COURIER` (`409 INVALID_STATUS_TRANSITION`). | Order State Machine (`TC-UNIT-04`) |
| **BR-07** | **Single-Use QR & Window Check:** `verify-qr` rejects reused/forged tokens (`409 INVALID_QR_VERIFICATION`) or expired windows (`409 EXPIRED_DELIVERY_WINDOW`). | Delivery & QR Service (`TC-UNIT-05..07`) |
| **BR-08** | **Delivered-Only Impact Metrics:** `GET /metrics/food-waste` aggregates strictly `DELIVERED` orders (`CO2 = weight * 2.5`). | Metrics Service (`TC-UNIT-08`) |
---

## 8. End-to-End Traceability Matrix

| SRS FR | User Story | OpenAPI Operation | Figma Screen | Architecture / UML | Test Case ID |
|---|---|---|---|---|---|
| **FR-01** | `US-01` | `PATCH /admin/stores/{storeId}/approve` | `AdminPanel.png` | `c4-component.png`, `uml-class.png` | `TC-INT-01` |
| **FR-02** | `US-02` | `POST /listings` | `CreateOffer.png` | `c4-component.png`, `uml-class.png` | `TC-UNIT-01..03` |
| **FR-03** | `US-03` | `GET /listings`, `GET /listings/{id}` | `Home.png`, `OfferList.png` | `c4-component.png` | `TC-UI-01` |
| **FR-04** | `US-04` | `POST /orders` | `OfferList.png`, `ClaimOffer.png` | `c4-component.png` (409 Lock) | `TC-INT-02` |
| **FR-05** | `US-05` | `PATCH /orders/{orderId}/status` | `ClaimOffer.png` | `uml-class.png` (Order State) | `TC-UNIT-04` |
| **FR-06** | `US-06` | `GET /deliveries/available`, `POST /deliveries/{id}/claim` | `ClaimOffer.png` | `c4-component.png` (409 Claim) | `TC-INT-03` |
| **FR-07** | `US-07` | `POST /deliveries/{orderId}/verify-qr` | `ClaimOffer.png` | `c4-component.png` (QR Verify) | `TC-UNIT-05..07` |
| **FR-08** | `US-08` | `GET /metrics/food-waste` | `Home.png`, `AdminPanel.png` | `uml-class.png` (`FoodWasteMetrics`) | `TC-UNIT-08` |
| **FR-09** | `US-05` | `GET /orders/{orderId}` | `ClaimOffer.png` | `c4-container.png` (Notification) | `TC-UI-01` |
