# RescueBite — Sprint 2 Architecture Diagrams

This directory contains the C4 architectural views and UML behavioral/structural diagrams for the **RescueBite (Neighborhood Surplus Food Market)** platform, aligned with `api/openapi.yaml` (OpenAPI 3.1.0).

---

## 1. C4 System Context Diagram
![C4 Context Diagram](./c4-context.png)

* **Actors:** Customer, Approved Store / Merchant, Local Courier, and Platform Admin.
* **Core System:** RescueBite System provides transparent itemized surplus food listings (no mystery boxes), atomic order reservation, and single-use QR-verified doorstep delivery.
* **External Systems:** Identity Provider (`BearerAuth` JWT authentication), Sandbox Payment Gateway (payment token authorization), and Notification Service (order and delivery lifecycle notifications).

---

## 2. C4 Container Diagram
![C4 Container Diagram](./c4-container.png)

* **Web / Mobile UI (React / SPA):** Serves customer browsing, merchant listing/order management, courier delivery pool, and admin approval dashboards over HTTPS.
* **RescueBite API Service (REST API / OpenAPI 3.1):** Enforces business logic for listings, atomic order checkout, courier dispatch, QR verification, and food waste metrics over HTTPS/JSON (with RFC 7807/9457 `application/problem+json` error responses).
* **Auth Service (JWT / RBAC):** Validates `BearerAuth` JWT tokens and enforces role-based access control.
* **Primary Database (PostgreSQL):** Stores store profiles, surplus listings, orders, atomic stock counters, and food waste metrics.

---

## 3. C4 Component Diagram
![C4 Component Diagram](./c4-component.png)

Internal components of the **RescueBite API Service**:
* **Order Service (`/orders`, `/orders/{orderId}/status`):** Handles atomic stock reservation (`409 LISTING_SOLD_OUT`), sandbox payment authorization (`409 PAYMENT_AUTHORIZATION_FAILED`), preparation state transitions (`409 INVALID_STATUS_TRANSITION`), and dynamic single-use QR token generation.
* **Delivery & QR Service (`/deliveries/available`, `/deliveries/{orderId}/claim`, `/deliveries/{orderId}/verify-qr`):** Prevents duplicate courier assignment (`409 DELIVERY_ALREADY_CLAIMED`) and validates single-use QR tokens within the delivery time window (`409 INVALID_QR_VERIFICATION`, `409 EXPIRED_DELIVERY_WINDOW`).
* **Listing Service (`/listings`, `/listings/{listingId}`):** Provides geolocation, radius, category, and dietary preference filtering with itemized food contents and allergen declarations.
* **Store Approval Service (`/admin/stores/{storeId}/approve`):** Manages merchant hygiene verification, approval, and suspension.
* **Food Waste Metrics Service (`/metrics/food-waste`):** Aggregates rescued food weight (`totalRescuedWeightKg`) and prevented CO2 emissions (`co2EmissionsPreventedKg`) exclusively from `DELIVERED` orders.
* **Notification Handler:** Dispatches order and delivery events to the external Notification Service.

---

## 4. UML Class Diagram
![UML Class Diagram](./uml-class.png)

Defines the core domain model and cardinalities:
* **`StoreSummary` (1) → (0..\*) `SurplusFoodListing`:** Approved stores publish itemized surplus food listings.
* **`SurplusFoodListing` (1) ◆→ (1..\*) `ListingItem`:** Each listing transparently itemizes its contents, quantities, units, and allergens.
* **`SurplusFoodListing` (1) → (0..\*) `Order` & `StoreSummary` (1) → (0..\*) `Order`:** Customers place orders against listings fulfilled by stores, tracked with `deliveryQrToken`, `status`, and `deliveredAt`.
* **`Order` (0..\*) ⇢ (1) `FoodWasteMetrics`:** Only orders reaching the `DELIVERED` state aggregate into platform-wide rescued weight and CO2 prevention metrics.

---

## 5. UML Sequence Diagram (`HTTP 409 Conflict` Flows)
![UML Sequence Diagram](./uml-sequence.png)

Illustrates all concurrency and business-rule conflict paths defined in `api/openapi.yaml`:
1. **`POST /orders`:** Row-level locking (`SELECT ... FOR UPDATE`) prevents overselling (`409 LISTING_SOLD_OUT`), and rejected sandbox payment tokens roll back the transaction (`409 PAYMENT_AUTHORIZATION_FAILED`).
2. **`PATCH /orders/{orderId}/status`:** Rejects out-of-order preparation updates such as skipping `PREPARING` (`409 INVALID_STATUS_TRANSITION`).
3. **`POST /deliveries/{orderId}/claim`:** Atomic courier assignment ensures only one courier claims a `READY_FOR_COURIER` order (`409 DELIVERY_ALREADY_CLAIMED`).
4. **`POST /deliveries/{orderId}/verify-qr`:** Rejects mismatched/reused QR tokens (`409 INVALID_QR_VERIFICATION`) or scans past `deliveryEnd` (`409 EXPIRED_DELIVERY_WINDOW`).

---

## 6. UML State Machine Diagram (`Order` Lifecycle)
![UML State Machine Diagram](./uml-state-machine.png)

Models valid `Order.status` transitions defined in the OpenAPI schema:
* `PLACED` → `PREPARING` → `READY_FOR_COURIER` → `IN_DELIVERY` → `DELIVERED`
* Cancellation paths (`CANCELLED`) from pre-delivery states are strictly excluded from `FoodWasteMetrics` calculations.
