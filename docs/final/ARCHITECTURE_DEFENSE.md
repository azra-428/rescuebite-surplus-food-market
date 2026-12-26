# RescueBite — Architecture Defense & Traceability Note

**Version:** 1.0.0  
**Role:** Lead Architect (Mehmet Kocagöz)  
**Scope:** C4/UML-to-Code Mapping, Concurrency (`db_lock` & `409 Conflict`), JWT QR Verification, and Business Rules (`BR-01..BR-08`) Traceability for Final Demo.

---

## 1. C4 / UML to Codebase Mapping

The monolithic-modular FastAPI architecture directly mirrors our Sprint 2 C4 Container/Component diagrams and UML Sequence diagrams:

| Architecture Layer (C4 / UML) | Codebase Location | Responsibility |
| :--- | :--- | :--- |
| **API Gateway / Application Entry** | `src/main.py` | Initializes FastAPI app (`v1.0.0`), mounts all domain routers, and exposes `/health` for Docker healthchecks. |
| **Persistence & Concurrency Store** | `src/db.py` | In-memory relational-style data stores (`stores_db`, `listings_db`, `orders_db`), dynamic UTC seed delivery windows, and global `threading.Lock` (`db_lock`). |
| **Admin Component** | `src/routes/admin.py` | Store onboarding & approval (`PATCH /v1/admin/stores/{id}/approve`) with role-based access guard (`403 Forbidden`). |
| **Catalog / Listing Component** | `src/routes/listings.py` | Surplus food listing discovery (`GET /v1/listings`) and creation (`POST /v1/listings`) with itemized content validation (`minItems: 1`, `400 Bad Request`). |
| **Order & Reservation Component** | `src/routes/orders.py` | Atomic stock reservation (`POST /v1/orders`), `SOLD_OUT` state transition, and QR token issuance. |
| **Delivery & Courier Component** | `src/routes/deliveries.py` | Courier job claiming (`POST /v1/deliveries/{id}/claim`) with single-assignee concurrency lock. |
| **QR Verification & Security** | `src/routes/qr_verification.py` | Signed JWT QR validation using `RESCUEBITE_JWT_SECRET`, delivery window expiration check (`409 EXPIRED_DELIVERY_WINDOW`), and order completion. |
| **Impact & Metrics Service** | `src/routes/metrics.py`, `src/services/metrics_service.py` | Calculates rescued food weight (kg), order counts, and sustainability metrics. |

---

## 2. Critical Architectural Mechanisms (Demo Highlights)

### A. Concurrency Control (`db_lock`) & `409 Conflict`
To prevent race conditions (overselling surplus food or double-assigning a courier) without an external distributed lock, critical state mutations execute inside a synchronized `with db_lock:` block (`threading.Lock` in `src/db.py`):
* **Atomic Stock Reservation (`POST /v1/orders`):** Checks `status == "AVAILABLE"` and `availableListingQuantity >= quantity` inside the lock. If insufficient, rejects immediately with **`409 Conflict` (`LISTING_SOLD_OUT`)**. When stock hits `0`, status atomically transitions to `SOLD_OUT`.
* **Atomic Delivery Claim (`POST /v1/deliveries/{id}/claim`):** Checks `courierId is None` and `deliveryStatus == "UNASSIGNED"` inside the lock. Concurrent second requests receive **`409 Conflict`** to guarantee a single courier per order.

### B. JWT QR Verification & Dynamic Delivery Window
* **Stateless Token Integrity:** Pickup/delivery handoff uses signed JWT tokens verified via `RESCUEBITE_JWT_SECRET` (configured via environment variables in `docker-compose.yml` / `.env.example`). Missing configuration fails safely with `503 AUTH_CONFIGURATION_MISSING`.
* **Active Window Enforcement:** Every QR verification checks the listing's `deliveryStart` and `deliveryEnd` timestamps. Expired windows return **`409 EXPIRED_DELIVERY_WINDOW`**.
* **Demo Readiness:** Seed listing `LST-2026-0042` in `src/db.py` computes its window dynamically at startup (`now - 10 min` to `now + 4 hours` UTC) so live demos never fail due to stale dates.

---

## 3. Business Rules Traceability (`BR-01` – `BR-08`)

| Rule ID | Business Rule Summary | Enforced In | Verification / HTTP Behavior |
| :--- | :--- | :--- | :--- |
| **BR-01** | **Store Approval Gate:** Only `ADMIN` role can approve stores before/for trusted operations. | `src/routes/admin.py` | Missing or non-`ADMIN` `X-Role` header returns `403 Forbidden`. |
| **BR-02** | **Dual Quantity & Item Transparency:** Listings must declare itemized food contents (`minItems: 1`) alongside package quantity. | `src/routes/listings.py` | Empty or missing `items` array returns `400 Bad Request`. |
| **BR-03** | **Atomic Stock Reservation:** Inventory cannot drop below zero under concurrent orders. | `src/routes/orders.py`, `src/db.py` | Protected by `db_lock`; oversell attempts return `409 LISTING_SOLD_OUT`. |
| **BR-04** | **Delivery Window Enforcement:** Orders can only be verified/fulfilled within `[deliveryStart, deliveryEnd]`. | `src/routes/qr_verification.py`, `src/db.py` | Out-of-window scans return `409 EXPIRED_DELIVERY_WINDOW`. |
| **BR-05** | **Single Courier Assignment:** An order's delivery can only be claimed once. | `src/routes/deliveries.py`, `src/db.py` | Protected by `db_lock`; duplicate claims return `409 Conflict`. |
| **BR-06** | **Sequential Order Lifecycle:** Orders follow strict state transitions (`CONFIRMED` → `CLAIMED` → `COMPLETED`). | `src/routes/orders.py`, `deliveries.py`, `qr_verification.py` | Invalid or repeated transitions are blocked with `409 Conflict`. |
| **BR-07** | **Authenticated QR Handoff:** Handoff requires a valid, untampered JWT QR token. | `src/routes/qr_verification.py` | Invalid/tampered tokens are rejected (`400`/`401`); missing secret returns `503`. |
| **BR-08** | **Measurable Food Rescue Impact:** Completed surplus orders contribute to rescued weight (kg) metrics. | `src/services/metrics_service.py`, `src/routes/metrics.py` | Exposed via `/v1/metrics` using `estimatedWeightKg`. |

---

## 4. Quick Demo Defense Q&A
* **Why in-memory dict + `threading.Lock` instead of PostgreSQL?** For MVP scope, it delivers zero-latency deterministic tests and clean Docker portability while demonstrating exact ACID-like atomic locking semantics (`db_lock`) that map 1:1 to `SELECT ... FOR UPDATE` in production SQL.
* **How do we prevent two users from buying the last surplus box?** Both requests enter `create_order`, serialize on `db_lock`, the first decrements stock to `0` (`SOLD_OUT`), and the second immediately receives `409 LISTING_SOLD_OUT`.