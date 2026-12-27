# Neighborhood Surplus Food Market (RescueBite)
> SENG 321 - Software Engineering Project | RescueBite (Neighborhood Surplus Food Market)

## 👥 Team Information
- **Project Name:** Neighborhood Surplus Food Market (*RescueBite*)
- **Core Business Model:** Local bakeries, grocery stores, and cafes list their unsold, fresh end-of-day surplus food items with completely transparent, itemized contents, declared quantities, allergen information, and discounted prices. Customers know exactly what items and amounts they are buying before placing an order (strictly **no surprise packages**, mystery boxes, or random selections). Orders are delivered directly to the customer's doorstep by local couriers, and handover is cryptographically verified via a dynamic single-use QR code.
- **Team Number:** Team 13
- **Academic Term:** 2025-2026 Academic Year
- **Course:** SENG 321 - Software Engineering Project
- **GitHub Repository:** `https://github.com/azra-428/rescuebite-surplus-food-market`
- **Latest Release Tag:** `v0.3.1-sprint3`

| Student ID | Full Name | Official Role Title (BM321 Rubric) | Primary Responsibility | Required Outputs & Tasks |
|---|---|---|---|---|
| 230203005 | Zeynep Bozdemir | **Product Owner and Requirements Engineer** | Requirements engineering and product vision | User stories, acceptance criteria, product backlog, prioritization, and stakeholder validation. |
| 220201035 | Mehmet Kocagöz | **Lead Software Architect and Technical Lead** | System and software architecture | C4 model, UML diagrams, architecture strategy, API-first or microservices decisions, and code review leadership. |
| 220205003 | Anıl Güngör | **Scrum Master and Agile Process Coach** | Agile process management and communication | Stand-up and retrospective records, RACI matrix, impediment tracking, and GitHub Projects or Jira board administration. |
| 230201047 | Tuğçe Ertem | **Quality Assurance and Test Automation Engineer** | Quality assurance and test automation | Unit, integration, and end-to-end tests, test plans, defect tracking, and at least 50 percent unit-test coverage monitoring. |
| 230204031 | Azra Dostbil | **DevOps and CI CD Infrastructure Engineer** | Infrastructure, configuration, and deployment | GitHub Actions continuous integration and continuous delivery pipeline, Docker configuration, and docker-compose deployment. |
| 230201009 | Muhammed Fatih Ağaç | **Implementation and Integration Engineer** | Feature implementation, cross-component integration | Feature implementation, cross-component integration, API and UI coordination, integration defect resolution, and technical documentation support. |

---

## 📌 Project Deliverables & Document Index (v0.3.1-sprint3)
- 📄 **Comprehensive Sprint 1 Report:** [`docs/sprint1/SPRINT1_REPORT.md`](docs/sprint1/SPRINT1_REPORT.md)
  - 1. Project Proposal (Problem evidence, stakeholders, transparent listing solution, feasibility, risks, Apache 2.0 license)
  - 2. System Vision & System Boundary (Mermaid context diagram & external dependencies)
  - 3. OpenAPI 3.1.0 Contract Summary, Store Order Preparation & Concurrency Handling (HTTP 409 Conflict)
  - 4. Team Roles & RACI Matrix
  - 5. Git-Flow Workflow, Branch Protection Rules & Repository Operating Model
  - 6. Prioritized Initial Product Backlog (Epic > Feature > Story > Task, DoR, DoD, Acceptance Criteria)
  - 7. Sprint 1 Submission Checklist
- 📜 **OpenAPI 3.1.0 Specification (YAML):** [`api/openapi.yaml`](api/openapi.yaml)
- 📋 **GitHub Pull Request Template:** [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md)
- 🎫 **GitHub User Story Issue Template:** [`.github/ISSUE_TEMPLATE/user-story.md`](.github/ISSUE_TEMPLATE/user-story.md)
- ⚖️ **Open-Source License:** [`LICENSE`](LICENSE) (Apache License 2.0)
- 🧑‍💻 **Individual Contributions & GitHub Tracking:** [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md)
- 🧪 **Sprint 3 Acceptance Report:** [`docs/sprint3/SPRINT3_ACCEPTANCE_REPORT.md`](docs/sprint3/SPRINT3_ACCEPTANCE_REPORT.md)
- 🏗️ **Architecture Diagrams Index:** [`docs/sprint2/architecture/README.md`](docs/sprint2/architecture/README.md)
- 🔄 **UML Sequence Diagram:** [`docs/sprint2/architecture/uml-sequence.png`](docs/sprint2/architecture/uml-sequence.png)
- 🔁 **UML State Machine Diagram:** [`docs/sprint2/architecture/uml-state-machine.png`](docs/sprint2/architecture/uml-state-machine.png)
- 🏷️ **Latest Release:** `v0.3.1-sprint3`
---
## 📦 Sprint 2 Deliverables & Release
- **Release Tag:** [v0.2.0-sprint2](https://github.com/azra-428/rescuebite-surplus-food-market/releases/tag/v0.2.0-sprint2)
- **Software Requirements Specification (SRS):** [`docs/sprint2/SRS.md`](docs/sprint2/SRS.md)
- **Product Backlog:** [`docs/sprint2/Backlog.md`](docs/sprint2/Backlog.md)
- **Non-Functional Requirements (NFR):** [`docs/sprint2/NFR.md`](docs/sprint2/NFR.md)
- **Quality Audit & Test Plan:** [`docs/sprint2/quality.md`](docs/sprint2/quality.md)
- **Agile & RACI Governance:** [`docs/sprint2/AGILE_AND_RACI_GOVERNANCE.md`](docs/sprint2/AGILE_AND_RACI_GOVERNANCE.md)

## 🚀 Run, Demo & Test Instructions

### 1. Environment Setup
Copy `.env.example` to `.env` (optional for local demo; `docker-compose.yml` includes a fallback secret):
```bash
cp .env.example .env
```

### 2. Run with Docker (One-Command Startup)
```bash
docker compose up --build
```
- **Web UI / Demo:** `http://localhost:8000`
- **Interactive API Docs (Swagger):** `http://localhost:8000/docs`

### 3. Run Locally (Python 3.11+)
```bash
pip install -e ".[dev]"
uvicorn src.main:app --reload --port 8000
```

### 4. Run Automated Unit Tests & Coverage Report
```bash
PYTHONPATH=. pytest --cov=src --cov-fail-under=50 --cov-report=term-missing
```

---
## 🔍 Code Quality & Static Analysis (SonarQube Cloud)

This project uses **SonarQube Cloud** integrated with **GitHub Actions** (`.github/workflows/ci-quality-gate.yml`) to continuously monitor code quality, security, reliability, maintainability, and Python test coverage.

### Configuration
- **Organization:** `azra-428`
- **Project Key:** `azra-428_rescuebite-surplus-food-market`
- **Config File:** `sonar-project.properties` (analyzes `src/` and `api/`, imports test coverage from `coverage.xml`)
- **CI Authentication:** Configured via the `SONAR_TOKEN` GitHub Actions repository secret (Automatic Analysis is disabled in favor of CI-based analysis).

### How Analysis Runs
1. Every pull request and push to `develop` or `main` triggers `.github/workflows/ci-quality-gate.yml`.
2. `pytest` runs the unit test suite with a minimum **50% coverage gate** and generates `coverage.xml`.
3. `SonarSource/sonarqube-scan-action` uploads the source code and `coverage.xml` to SonarQube Cloud and evaluates the Quality Gate.

### Viewing Results
- **Dashboard:** [SonarQube Cloud – RescueBite (`develop`)](https://sonarcloud.io/summary/overall?id=azra-428_rescuebite-surplus-food-market&branch=develop)

---

## 🎨 Sprint 2 UI/UX Design & User-Flow Deliverables (Task B-4)
- **Assignee:** Muhammed Fatih Ağaç (*Implementation and Integration Engineer*)
- **Figma Project:** [RescueBite UI on Figma](https://www.figma.com/design/YqnIJn9K1PqsI2ZgTn2QHu/RescueBite-UI?node-id=0-1&t=RQDhqyHRI2qhTiVm-1) *(View-Only Link)*
- **Design Specification & Documentation:** [`docs/sprint2/design/README.md`](docs/sprint2/design/README.md)
- **High-Resolution Prototype Exports:**
  - 🏠 **Home / Dashboard:** [`docs/sprint2/design/Home.png`](docs/sprint2/design/Home.png)
  - 📋 **Offer List (Catalog & Proximity Map):** [`docs/sprint2/design/OfferList.png`](docs/sprint2/design/OfferList.png)
  - 📝 **Create Offer Form (Itemized Surplus Breakdown):** [`docs/sprint2/design/CreateOffer.png`](docs/sprint2/design/CreateOffer.png)
  - 🤝 **Claim Offer Workflow (Dynamic QR Handover):** [`docs/sprint2/design/ClaimOffer.png`](docs/sprint2/design/ClaimOffer.png)
  - 🛡️ **Admin Governance & Compliance Panel:** [`docs/sprint2/design/AdminPanel.png`](docs/sprint2/design/AdminPanel.png)
  - 🔄 **End-to-End User Flow Diagram:** [`docs/sprint2/design/Flow.png`](docs/sprint2/design/Flow.png)

---

## 🚀 Sprint 1 Project Scope & Setup Instructions

### Sprint 1 Scope Notice
Sprint 1 focuses strictly on **project foundation, system vision, boundary context modeling, API-first OpenAPI contract design, team operating rules (RACI), Git-Flow policies, and initial product backlog engineering**. Application source code (backend services, frontend client apps, and database migrations) is scheduled for implementation in Sprint 2 and Sprint 3 in accordance with the course roadmap.

### Validating the OpenAPI Contract
You can inspect and validate the OpenAPI 3.1.0 specification locally:
```bash
# View the raw specification file
cat api/openapi.yaml

# Open in Swagger Editor or use Redocly / Spectral CLI if installed:
# npx @stoplight/spectral-cli lint api/openapi.yaml
# npx @redocly/cli lint api/openapi.yaml
```
The contract validates against OpenAPI 3.1.0 standards and includes complete request/response schemas, RFC 7807/9457 Problem Details, and HTTP 409 Conflict error scenarios.

---

## 🏗️ Sprint 2 Architecture Documentation (C4 & UML)
All architecture diagrams are stored in `docs/sprint2/architecture/` and aligned with `api/openapi.yaml`:

- **C4 Context Diagram (`c4-context.png`):** Shows interactions between RescueBite, primary actors (Customer, Approved Store, Courier, Admin), and external services (Identity Provider, Payment Gateway, Notification Service).
- **C4 Container Diagram (`c4-container.png`):** Details the high-level technical building blocks (Web/Mobile UI, REST API Service, Auth Service, Primary Database).
- **C4 Component Diagram (`c4-component.png`):** Breaks down internal API Service components (Listing, Order, Delivery & QR, Store Approval, Food Waste Metrics, and Notification Handler).
- **UML Class Diagram (`uml-class.png`):** Models the core domain entities (`StoreSummary`, `SurplusFoodListing`, `ListingItem`, `Order`, `FoodWasteMetrics`), their attributes, and relationships.


## Guided end-to-end demo

Run `docker compose up --build` and open http://localhost:8000. Select **Launch end-to-end demo**, or open http://localhost:8000/ui/Home.html?demo=1.

The screen walks through store approval, listing creation, category filtering, order creation, PREPARING and READY_FOR_COURIER status updates, courier claim, QR handover verification and food waste metrics. Each step shows the API response and enables the next step after success.

The existing admin endpoint requires an admin context supplied by the deployment. The default local demo can use **Use existing approved demo store** when an available listing confirms the store is approved. QR verification requires an existing authorized courier bearer token for the assigned courier. Without the required context, the API returns an error and the demo stops at that step. The demo does not create credentials.

Data is held in memory and resets when the API container restarts. The QR field accepts the scanned handover value returned on order creation.
