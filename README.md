
<div align="center">

# Industrial OT Security Lab

**A reproducible Industrial Cybersecurity laboratory for IT/OT security monitoring, detection engineering, and SOC operations.**

Simulate industrial security events, correlate telemetry, detect suspicious behavior, investigate alerts, and manage persistent incident cases through a lightweight, local-first SIEM architecture.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub-Actions-2088FF?logo=githubactions&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-Linting-D7FF64?logo=ruff&logoColor=black)
![SIEM](https://img.shields.io/badge/SIEM-Lightweight-8B0000)
![Security](https://img.shields.io/badge/Security-Defensive-2EA44F)
![Architecture](https://img.shields.io/badge/Architecture-Local%20First-475569)
![Environment](https://img.shields.io/badge/Environment-Synthetic%20IT%2FOT-660099)
![Hardware](https://img.shields.io/badge/Physical%20Hardware-Not%20Required-2EA44F)

[Runbooks](docs/runbooks.md) ·
[Incident Report](docs/incident-example.md) ·
[Validation Evidence](docs/validation.md) ·
[CI Workflow](.github/workflows/ci.yml)

</div>

---

## Overview

Industrial OT Security Lab is an educational engineering project designed to demonstrate the architecture, detection mechanisms, operational context, and investigation workflows behind modern industrial cybersecurity monitoring systems.

The platform implements a lightweight Security Information and Event Management (SIEM) laboratory capable of receiving synthetic IT and OT security events through an HTTP ingestion pipeline.

Incoming events are validated, normalized, correlated, and persisted. Detection rules generate alerts associated with supporting evidence, asset criticality, logical security zones, and operational context.

A browser-based Security Operations Center (SOC) dashboard enables analysts to investigate events, monitor source availability, review alerts, and inspect persistent incident cases.

The laboratory operates locally without requiring physical industrial equipment, enterprise SIEM infrastructure, or cloud subscriptions.

### Problem Statement

Modern industrial environments increasingly integrate Information Technology (IT) and Operational Technology (OT).

This convergence introduces security monitoring challenges involving:

- Visibility across heterogeneous assets.
- Security event correlation.
- Industrial asset criticality.
- Authorized maintenance activities.
- Unexpected communication relationships.
- Monitoring availability.
- Incident investigation.
- Operational continuity.

Access to real industrial environments is often restricted by cost, safety requirements, infrastructure availability, and security policies.

This project provides a reproducible laboratory for studying these challenges without interacting with actual industrial equipment.

### Project Scope

The platform is intended for:

- Industrial cybersecurity education.
- Defensive security experimentation.
- SOC operations training.
- Detection engineering.
- Security monitoring architecture.
- IT/OT security contextualization.
- Incident investigation.
- Engineering portfolio development.

> [!IMPORTANT]
> All represented assets, network observations, and security events are fictional.
>
> The laboratory does not connect to the industrial assets it represents, execute exploitation techniques, modify industrial equipment, or perform automated containment.
>
> No production deployment, industrial cybersecurity certification, or regulatory compliance is claimed.

---

## Table of Contents

- [Key Features](#key-features)
- [Engineering Objectives](#engineering-objectives)
- [Screenshots](#screenshots)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Technical Specifications](#technical-specifications)
- [Asset Inventory](#asset-inventory)
- [Quick Start](#quick-start)
- [Event Processing](#event-processing)
- [Detection Engineering](#detection-engineering)
- [Demonstration Scenarios](#demonstration-scenarios)
- [Incident Management](#incident-management)
- [API Reference](#api-reference)
- [Repository Structure](#repository-structure)
- [Security](#security)
- [Reliability and Persistence](#reliability-and-persistence)
- [Observability](#observability)
- [Development and Testing](#development-and-testing)
- [Continuous Integration](#continuous-integration)
- [Performance and Validation](#performance-and-validation)
- [Engineering Decisions](#engineering-decisions)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Engineering Competencies](#engineering-competencies)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Responsible Use](#responsible-use)

---

## Key Features

| Feature | Description |
| --- | --- |
| Synthetic IT/OT environment | Four fictional industrial and corporate assets. |
| Logical security zones | Corporate IT, OT supervision, and industrial cell representation. |
| HTTP event ingestion | Real ingestion pipeline for structured security events. |
| Event validation | Synthetic event and source-to-asset validation. |
| Temporal normalization | Timezone-aware timestamp normalization to UTC. |
| Event correlation | Detection logic based on event occurrence time. |
| Out-of-order processing | Authentication correlation across different arrival orders. |
| Event deduplication | Idempotent handling of identical retransmissions. |
| Identity conflict detection | Rejection of conflicting event identifier reuse. |
| Detection engineering | Four documented defensive detection scenarios. |
| Maintenance awareness | Contextual evaluation of authorized industrial changes. |
| Asset criticality | Operational context associated with represented assets. |
| Logical zone monitoring | Detection of unexpected synthetic communication relationships. |
| Heartbeat monitoring | Independent source availability watchdog. |
| Evidence traceability | Alerts linked to supporting event identifiers. |
| SOC dashboard | Browser-based security monitoring and investigation. |
| Event search | Query-based investigation of events, alerts, and cases. |
| Incident management | Persistent investigation cases. |
| Incident reporting | Markdown-based investigation reports. |
| Persistent storage | SQLite database backed by a Docker volume. |
| Negative controls | Authorized and non-alerting detection variations. |
| Automated verification | Deterministic unit and HTTP integration tests. |
| Reproducible infrastructure | Containerized execution with a digest-pinned runtime. |
| Local-first architecture | No mandatory cloud services or physical hardware. |

---

## Engineering Objectives

The project explores practical engineering challenges associated with industrial cybersecurity and distributed security monitoring systems.

Its primary objectives are to:

- Design a modular security monitoring architecture.
- Model logical IT and OT security zones.
- Represent industrial assets and operational criticality.
- Implement structured security event ingestion.
- Preserve original security event evidence.
- Normalize timestamps consistently.
- Distinguish event time, ingestion time, and detection time.
- Implement deterministic event correlation.
- Handle out-of-order event arrival.
- Prevent duplicate event persistence.
- Detect suspicious synthetic authentication behavior.
- Evaluate configuration changes against maintenance windows.
- Identify unexpected logical communication relationships.
- Detect telemetry availability failures.
- Support evidence-based incident investigations.
- Maintain persistent investigation records.
- Validate detection rules through positive and negative controls.
- Establish reproducible development environments.
- Apply defensive security engineering principles.
- Document architectural decisions and technical limitations.

---

## Screenshots

The following screenshot was captured from a running laboratory execution using synthetic security events.

### SOC Dashboard

Provides operational visibility into monitored sources, security alerts, supporting evidence, and investigation timelines.

![Industrial OT Security Lab dashboard showing sources, alerts, and event timeline](docs/painel.png)

The screenshot represents the actual local laboratory interface.

It is not a mockup or evidence of monitoring a real industrial installation.

---

## System Architecture

The platform follows a layered architecture separating synthetic asset representation, event generation, communication, detection, persistence, and analyst interaction.

```mermaid
flowchart LR
    subgraph IT["Corporate IT - Logical Zone"]
        CORP["corp-01<br/>Corporate Server"]
    end

    subgraph OT["OT Supervision - Logical Zone"]
        ENG["eng-01<br/>Engineering Workstation"]
        HMI["hmi-01<br/>Supervisory System"]
    end

    subgraph CELL["Industrial Cell - Logical Zone"]
        PLC["plc-01<br/>Virtual PLC Representation"]
    end

    subgraph HOST["Host Environment"]
        GEN["Python Event Generator"]
        USER["SOC Analyst<br/>Web Browser"]
    end

    subgraph INFRA["Docker Compose - Actual Bridge Network"]
        SOC["SOC Service<br/>HTTP Collector<br/>Detection and Correlation<br/>Search and Dashboard"]
        DB[("SQLite<br/>Persistent Volume")]
    end

    CORP --> GEN
    ENG --> GEN
    HMI --> GEN
    PLC --> GEN

    GEN -->|"Synthetic JSON<br/>HTTP Loopback"| SOC

    SOC <--> DB

    SOC -->|"HTTP Loopback"| USER
```

### Architectural Layers

| Layer | Component | Responsibility |
| --- | --- | --- |
| Asset representation | Synthetic inventory | Represent fictional industrial and corporate assets. |
| Simulation | Python event generator | Generate reproducible security scenarios. |
| Communication | HTTP / JSON | Transport synthetic security events. |
| Ingestion | Python collector | Validate and normalize incoming events. |
| Processing | Detection engine | Evaluate rules and correlate related events. |
| Contextualization | Asset inventory | Associate zone, criticality, and maintenance context. |
| Persistence | SQLite | Store events, alerts, and incident cases. |
| Visualization | SOC dashboard | Provide operational security visibility. |
| Investigation | Search API | Support evidence review and case investigation. |
| Reporting | Markdown | Export investigation artifacts. |
| Infrastructure | Docker Compose | Provide reproducible local execution. |

### Separation of Responsibilities

The event generator produces synthetic security observations.

The SOC service owns event validation, correlation, detection, and source availability monitoring.

SQLite provides persistent storage for investigation data.

The dashboard and API expose monitoring information without interacting with the represented industrial assets.

### Logical Zones and Network Boundaries

The corporate IT, OT supervision, and industrial cell zones are logical inventory attributes.

They are not separate Docker networks.

The actual Docker Compose bridge is dedicated to the SOC service and does not represent a physical industrial network, firewall-enforced segmentation, or an industrial DMZ.

Only the following endpoint is published:

```text
127.0.0.1:8765
```

The laboratory does not establish a Purdue Model deployment or production industrial network architecture.

---

## Technology Stack

| Category | Technology | Purpose |
| --- | --- | --- |
| Programming language | Python 3.13 | Security monitoring and event generation. |
| Container runtime | Python 3.13.11 | Reproducible runtime environment. |
| Application dependencies | Python standard library | Dependency-light implementation. |
| Communication | HTTP | Event ingestion and investigation API. |
| Data format | JSON | Structured security events. |
| Database | SQLite | Persistent security data storage. |
| Visualization | Web dashboard | Security monitoring and investigation. |
| Infrastructure | Docker | Containerized execution. |
| Orchestration | Docker Compose | Local service lifecycle management. |
| Static analysis | Ruff 0.15.7 | Source code linting. |
| Unit testing | unittest | Deterministic automated verification. |
| Integration testing | Python HTTP tests | Integrated application verification. |
| Continuous integration | GitHub Actions | Automated quality checks. |
| Reporting | Markdown | Incident investigation artifacts. |
| Architecture documentation | Mermaid | System and process diagrams. |
| Version control | Git | Source code versioning. |

---

## Technical Specifications

The following values describe the documented laboratory configuration. They are not measured production performance guarantees.

| Parameter | Configuration |
| --- | --- |
| Fictional monitored assets | 4 |
| Logical security zones | 3 |
| Synthetic event sources | 4 |
| Documented detection scenarios | 4 |
| Authentication failure threshold | 3 |
| Authentication correlation window | 5 minutes, inclusive |
| Source watchdog timeout | 10 seconds |
| Timestamp normalization | UTC |
| Event format | JSON |
| Communication protocol | HTTP |
| Persistent database | SQLite |
| Storage mechanism | Docker volume |
| Host Python version | 3.13 |
| Container Python version | 3.13.11 |
| Container image | Digest-pinned, multiarchitecture |
| Published interface | Localhost |
| Published port | 8765 |
| Physical hardware | Not required |
| Mandatory cloud services | None |
| Deployment scope | Local educational laboratory |

---

## Asset Inventory

The laboratory represents four fictional assets distributed across three logical security zones.

| Asset | Logical Zone | Role | Criticality | Source |
| --- | --- | --- | --- | --- |
| `corp-01` | Corporate IT | Corporate server | Medium | `auth` |
| `eng-01` | OT Supervision | Engineering workstation | High | `engineering` |
| `hmi-01` | OT Supervision | Supervisory system | High | `supervision` |
| `plc-01` | Industrial Cell | Virtual PLC representation | Critical | `cell` |

### Event Sources

| Source | Event Categories |
| --- | --- |
| `auth` | Authentication, system activity, and flow observations. |
| `engineering` | Configuration changes and maintenance activity. |
| `supervision` | Supervisory activity, flow observations, and heartbeats. |
| `cell` | Industrial cell heartbeats. |

### Real and Simulated Components

| Component | Implementation |
| --- | --- |
| Corporate server | Simulated asset. |
| Engineering workstation | Simulated asset. |
| Supervisory system | Simulated asset. |
| PLC | Fictional asset representation. |
| Network flow observations | Synthetic events. |
| Event generator | Real software. |
| HTTP collector | Real software. |
| Detection engine | Real software. |
| Database | Real persistence. |
| SOC dashboard | Real software. |
| Incident cases | Persistent synthetic investigations. |
| Incident reports | Generated investigation artifacts. |

Asset criticality provides contextual information for investigations.

It does not represent a certified industrial risk assessment or safety classification.

---

## Quick Start

### Prerequisites

The documented local development environment is macOS.

Install the following tools:

- Docker Desktop.
- Docker Compose v2 or later.
- Python 3.13.

The event emitter and automated tests use only the Python standard library.

The application container executes Python 3.13.11 using a digest-pinned multiarchitecture image.

No physical industrial equipment, external SIEM, or cloud subscription is required.

### 1. Start the Laboratory

From the repository root:

```bash
docker compose up -d --build --wait
```

Verify service status:

```bash
docker compose ps
```

### 2. Generate Synthetic Security Events

```bash
python3 lab.py demo
```

The demonstration command prints an execution identifier.

Use this identifier to isolate events, alerts, and incident cases belonging to the current execution.

Each execution uses new identifiers by default without overwriting previously persisted cases.

### 3. Access the SOC Dashboard

On macOS:

```bash
open http://127.0.0.1:8765/
```

Alternatively, open:

**<http://127.0.0.1:8765/>**

Filter the dashboard using the execution identifier printed by the demonstration command.

### 4. Review the Incident Report

The generated incident report is available at:

```text
artifacts/incident.md
```

Preserve a separate copy when retaining reports from multiple executions.

### 5. Inspect Service Logs

```bash
docker compose logs --tail=100
```

Follow service logs:

```bash
docker compose logs -f
```

### 6. Stop the Laboratory

Stop the services while preserving persistent data:

```bash
docker compose down
```

### Reset the Laboratory

> [!CAUTION]
> The following command permanently deletes all events, alerts, and incident cases stored in the laboratory volume.
>
> Preserve any required investigation evidence before executing it.

```bash
docker compose down -v
```

The incident report exported to the host filesystem is not removed by this command.

---

## Event Processing

The platform implements a structured security event processing pipeline.

```mermaid
flowchart TD
    A["Generate synthetic event"]
    B["HTTP ingestion"]
    C["Validate event and asset context"]
    D{"Valid event?"}
    E["Reject invalid input"]
    F["Normalize timestamp to UTC"]
    G{"Existing event identifier?"}
    H{"Identical content?"}
    I["Deduplicate retransmission"]
    J["Reject conflicting identifier"]
    K["Persist original event"]
    L["Evaluate detection rules"]
    M{"Detection condition satisfied?"}
    N["Retain event for investigation"]
    O["Generate alert with evidence"]
    P["Dashboard and search API"]
    Q["Incident investigation"]

    A --> B --> C --> D
    D -->|No| E
    D -->|Yes| F --> G
    G -->|Yes| H
    H -->|Yes| I
    H -->|No| J
    G -->|No| K
    K --> L --> M
    M -->|No| N
    M -->|Yes| O
    N --> P
    O --> P
    P --> Q
```

### Event Validation

The collector requires:

- An explicit `synthetic: true` marker.
- A valid source-to-asset relationship.
- Timezone-aware timestamps.
- Consistent event identity.

The original event is retained for evidence review.

The synthetic marker defines the expected laboratory event format. It is not an authentication or cryptographic trust mechanism.

### Temporal Semantics

The platform distinguishes three independent timestamps.

| Field | Meaning |
| --- | --- |
| `timestamp` | Time at which the represented event occurred. |
| `ingested` | Time at which the collector received the event. |
| `created` | Time at which the detection was generated. |

Event timestamps are normalized to UTC.

Authentication correlation evaluates event occurrence time.

Source availability monitoring evaluates heartbeat arrival time rather than historical event timestamps.

### Out-of-Order Event Handling

Related security events may arrive in a different order from their original occurrence.

The authentication correlation rule reevaluates event-time relationships even when the successful authentication event arrives before the corresponding failure events.

This behavior demonstrates the distinction between event ordering and ingestion ordering.

### Event Deduplication

Identical retransmissions are deduplicated using the event key.

Reusing an existing key with different content returns an error.

This mechanism preserves event identity consistency but does not establish exactly-once processing across arbitrary distributed infrastructure.

---

## Detection Engineering

Detection engineering translates security hypotheses into explicit, testable detection logic.

The laboratory implements four documented defensive detection scenarios supported by synthetic evidence and operational context.

### Detection Catalog

| Rule ID | Category | Detection Objective |
| --- | --- | --- |
| `AUTH_CHAIN` | Authentication correlation | Detect suspicious synthetic authentication sequences. |
| `OT_CONFIG` | Configuration monitoring | Detect changes outside authorized maintenance windows. |
| `ZONE_FLOW` | Logical zone monitoring | Detect unexpected synthetic communication relationships. |
| `SOURCE_GAP` | Monitoring availability | Detect missing telemetry from previously observed sources. |

### Detection Design Principles

The detection architecture demonstrates:

- Explicit security hypotheses.
- Deterministic rule evaluation.
- Temporal correlation.
- Operational context.
- Asset criticality.
- Evidence traceability.
- Positive test scenarios.
- Negative control scenarios.
- False-positive analysis.

### Evidence Traceability

Generated alerts preserve supporting event identifiers, logical zones, asset criticality, and relevant registered time windows.

Analysts can review the original events rather than treating alert titles as definitive proof of compromise.

> [!NOTE]
> A security alert represents a condition requiring investigation.
>
> It does not independently establish malicious intent, successful compromise, or actual impact on an industrial process.

---

## Demonstration Scenarios

### Scenario Matrix

| Detection | Positive Scenario | Negative or Authorized Control |
| --- | --- | --- |
| `AUTH_CHAIN` | Three failures followed by success within an inclusive five-minute interval. | First failure occurs five minutes and one second before success, leaving two qualifying failures. |
| `OT_CONFIG` | Synthetic parameter change at 11:00 UTC. | Equivalent change at 12:00 UTC, beginning of maintenance window `LAB-42`. |
| `ZONE_FLOW` | Fictional observation of `corp-01 → plc-01`. | Fictional observation of `hmi-01 → plc-01`. |
| `SOURCE_GAP` | Previously observed `cell` source stops publishing heartbeats for ten seconds. | `supervision` renews its heartbeat and explicitly completes the exercise. |

### Authentication Correlation

The `AUTH_CHAIN` rule demonstrates the correlation of repeated authentication failures followed by a successful authentication.

The rule evaluates the inclusive five-minute boundary using event timestamps.

Potential benign explanations include user errors, credential changes, application failures, and authorized troubleshooting.

The alert does not establish credential compromise.

### Industrial Configuration Monitoring

The `OT_CONFIG` rule demonstrates the importance of maintenance context in industrial cybersecurity.

A synthetic configuration change outside the authorized maintenance window generates an alert.

The corresponding authorized control demonstrates why configuration changes must be interpreted within their operational context.

No actual PLC parameter is modified.

### Logical Zone Monitoring

The `ZONE_FLOW` rule evaluates fictional communication observations between represented assets.

It demonstrates contextual security monitoring across logical IT/OT boundaries.

The rule does not capture network packets, enforce firewall policies, or validate physical network segmentation.

### Source Availability Monitoring

The `SOURCE_GAP` rule demonstrates independent monitoring of telemetry availability.

The watchdog:

- Operates independently of dashboard requests.
- Evaluates heartbeat arrival time.
- Requires a previously observed source.
- Distinguishes missing sources from never-observed sources.
- Preserves historical alerts after recovery.

A telemetry gap may indicate maintenance, connectivity problems, collector failure, or monitoring misconfiguration.

It must not be interpreted as proof of malicious PLC activity.

See the [Detection Runbooks](docs/runbooks.md) for detailed assumptions, limitations, and false-positive considerations.

---

## Incident Management

The laboratory supports persistent incident investigations associated with synthetic security alerts.

### Investigation Workflow

```mermaid
flowchart TD
    A["Security event"]
    B["Detection and correlation"]
    C["Alert generation"]
    D["Analyst triage"]
    E["Supporting evidence review"]
    F["Asset and maintenance context"]
    G["Investigation findings"]
    H["Proposed response actions"]
    I["Persistent incident case"]
    J["Markdown incident report"]

    A --> B --> C --> D
    D --> E --> F --> G
    G --> H --> I --> J
```

This diagram represents the educational investigation workflow, not an automated containment pipeline.

### Investigation Context

The case and report workflow supports review of:

- Execution identifiers.
- Supporting event evidence.
- Related security alerts.
- Asset criticality.
- Logical security zones.
- Maintenance context.
- Investigation history.
- Simulated analyst ownership.
- Investigation gaps.
- Proposed response actions.

No proposed response action is executed by the laboratory.

### Incident Report

Generated report:

```text
artifacts/incident.md
```

Documented example:

[Example Incident Report](docs/incident-example.md)

### Five-Minute Manual Investigation

Perform this exercise after the automated verification procedures.

1. Start the laboratory and execute `python3 lab.py demo`.
2. Open the dashboard and filter by the execution identifier.
3. Expand the `OT_CONFIG` alert.
4. Locate the supporting event in the investigation timeline.
5. Compare the event at 11:00 UTC with maintenance window `LAB-42`.
6. Inspect event occurrence, ingestion, and detection timestamps separately.
7. Locate the authorized control event at 12:00 UTC.
8. Confirm that the authorized variation does not generate a second equivalent OT configuration alert.
9. Review the generated incident report and documented investigation gaps.
10. Optionally execute the integration scenario to investigate heartbeat monitoring.

```bash
python3 lab.py integration
```

Filter the dashboard using the new execution identifier.

Compare the `cell` source without a recent heartbeat with the `supervision` source whose exercise was explicitly completed.

---

## API Reference

The laboratory provides a local HTTP interface for security monitoring and investigation.

Base URL:

```text
http://127.0.0.1:8765
```

### Investigation Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Access the SOC dashboard. |
| GET | `/events?q=IDENTIFIER` | Search stored security events. |
| GET | `/alerts?q=IDENTIFIER` | Search generated alerts. |
| GET | `/cases?q=IDENTIFIER` | Search persistent incident cases. |

### Search Events

```bash
curl -fsS \
  "http://127.0.0.1:8765/events?q=IDENTIFIER"
```

### Search Alerts

```bash
curl -fsS \
  "http://127.0.0.1:8765/alerts?q=IDENTIFIER"
```

### Search Incident Cases

```bash
curl -fsS \
  "http://127.0.0.1:8765/cases?q=IDENTIFIER"
```

Replace `IDENTIFIER` with the execution identifier generated by the laboratory.

These examples access only the local service.

The documented endpoints are not an exhaustive API specification.

---

## Repository Structure

The following simplified structure contains paths referenced in the project documentation.

It is not an exhaustive filesystem listing.

```text
industrial-ot-security-lab/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── docs/
│   ├── painel.png
│   ├── runbooks.md
│   ├── incident-example.md
│   └── validation.md
│
├── artifacts/
│   └── incident.md
│
├── lab.py
└── README.md
```

The `artifacts/incident.md` file is generated during laboratory execution.

### Directory Responsibilities

| Path | Responsibility |
| --- | --- |
| `.github/workflows/` | Continuous integration and automated verification. |
| `docs/` | Technical documentation and investigation examples. |
| `docs/painel.png` | Dashboard screenshot captured from the running laboratory. |
| `docs/runbooks.md` | Detection hypotheses and investigation procedures. |
| `docs/incident-example.md` | Example incident investigation report. |
| `docs/validation.md` | Executed verification and local measurements. |
| `artifacts/` | Generated investigation artifacts. |
| `lab.py` | Demonstration and integration entry point. |

---

## Security

The laboratory applies security-oriented engineering practices appropriate to its local educational scope.

### Security Controls

| Control | Purpose |
| --- | --- |
| Localhost binding | Reduce unintended external network exposure. |
| Synthetic event validation | Enforce the expected laboratory event format. |
| Source-to-asset validation | Enforce documented inventory relationships. |
| Event identity validation | Reject conflicting event identifiers. |
| Timestamp validation | Require timezone-aware temporal information. |
| Digest-pinned container image | Improve runtime reproducibility. |
| Dependency-light runtime | Reduce external application dependency requirements. |
| Explicit scope boundaries | Separate synthetic observations from actual industrial interactions. |

### Threat Model

| Concern | Current Consideration |
| --- | --- |
| Unintended network exposure | Service binds only to localhost. |
| Invalid event input | Documented event validation. |
| Duplicate event submission | Identical retransmission deduplication. |
| Conflicting event identity | Conflicting content rejection. |
| Temporal ambiguity | UTC normalization and explicit timestamp semantics. |
| Monitoring visibility loss | Independent heartbeat watchdog. |
| Unauthorized local access | Multiuser authentication is not implemented. |
| Transport interception | TLS is not implemented. |
| Evidence modification | Tamper-evident storage is not established. |
| Excessive storage growth | Automatic retention is not implemented. |
| Infrastructure failure | High availability is not implemented. |

### Deployment Restrictions

> [!WARNING]
> Do not publish the SOC endpoint on another network interface.
>
> The current MVP does not provide multiuser authentication, TLS, high availability, or production-grade access controls.
>
> Localhost binding reduces network exposure but does not prevent access by every local process or user.

Do not expose the service to untrusted networks or submit confidential production security telemetry.

### Industrial Security Context

The project explores concepts relevant to industrial cybersecurity:

- IT/OT security boundaries.
- Asset inventory.
- Operational criticality.
- Monitoring visibility.
- Authorized maintenance.
- Security event correlation.
- Incident investigation.
- Operational continuity.

No compliance with IEC 62443, NIST SP 800-82, or other industrial cybersecurity standards is claimed.

---

## Reliability and Persistence

The platform uses SQLite and a persistent Docker volume to retain investigation information across normal service lifecycle operations.

### Persistence Model

| Data | Storage |
| --- | --- |
| Security events | SQLite database. |
| Generated alerts | SQLite database. |
| Incident cases | SQLite database. |
| Investigation report | Host filesystem. |

### Reliability Mechanisms

| Mechanism | Engineering Objective |
| --- | --- |
| Event deduplication | Avoid duplicate persistence of identical retransmissions. |
| Identity conflict detection | Preserve event identity consistency. |
| Event-time correlation | Evaluate related events despite different arrival orders. |
| Independent watchdog | Detect missing telemetry without dashboard interaction. |
| Persistent cases | Preserve investigation history across executions. |
| Historical alert retention | Preserve detection evidence after source recovery. |
| Unique execution identifiers | Separate individual laboratory investigations. |

### Service Lifecycle

| Command | Expected Behavior |
| --- | --- |
| `docker compose up -d --build --wait` | Start the laboratory. |
| `docker compose down` | Stop services and preserve the persistent volume. |
| `docker compose down -v` | Stop services and remove stored laboratory data. |

The current architecture does not establish distributed replication, automatic failover, exactly-once distributed processing, or production disaster recovery guarantees.

---

## Observability

The platform provides operational security visibility through its dashboard, investigation API, event timeline, and source availability monitoring.

### Dashboard Capabilities

| Capability | Responsibility |
| --- | --- |
| Source health | Monitor observed sources and telemetry availability. |
| Security alerts | Inspect generated detection conditions. |
| Event timeline | Review related synthetic security events. |
| Evidence references | Associate alerts with supporting events. |
| Execution filtering | Isolate individual laboratory demonstrations. |
| Incident cases | Review persistent investigation records. |

### Source Health Semantics

Sources that have never emitted a heartbeat are displayed as not observed.

The independent watchdog evaluates arrival time rather than historical event timestamps.

Previously generated alerts remain available after source recovery.

### Operational Inspection

Inspect service status:

```bash
docker compose ps
```

Inspect recent application logs:

```bash
docker compose logs --tail=100
```

Follow application logs:

```bash
docker compose logs -f
```

---

## Development and Testing

The project includes deterministic automated verification for detection logic, event processing, persistence, and integrated application behavior.

### Development Environment

Create an isolated Python environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the documented linting dependency:

```bash
python3 -m pip install ruff==0.15.7
```

### Static Analysis

```bash
ruff check .
```

### Unit Tests

```bash
python3 -m unittest -v
```

### Docker Compose Validation

```bash
docker compose config --quiet
```

### Integration Verification

Start the laboratory:

```bash
docker compose up -d --build --wait
```

Execute the integration scenario:

```bash
python3 lab.py integration
```

The integration verification queries the HTTP API and dashboard HTML, evaluates duplicate handling, and verifies persistent case behavior, including the authorized control variation.

### Verification Strategy

| Verification Category | Objective |
| --- | --- |
| Static analysis | Maintain source code quality. |
| Unit testing | Verify isolated application behavior. |
| Temporal boundary testing | Evaluate correlation window boundaries. |
| Event ordering | Verify out-of-order authentication correlation. |
| Deduplication | Verify identical event retransmission handling. |
| Positive detection scenarios | Verify expected alert generation. |
| Negative control scenarios | Verify authorized and non-alerting variations. |
| Infrastructure validation | Verify Docker Compose configuration. |
| HTTP integration | Evaluate interactions with the running service. |
| Dashboard verification | Inspect generated dashboard HTML. |
| Persistence verification | Verify documented incident case behavior. |

### Acceptance Criteria

The following criteria define important verification objectives.

Completion must be supported by executed validation evidence.

- The documented startup procedure completes successfully.
- Valid synthetic events are accepted.
- Invalid source-to-asset relationships are rejected.
- Timezone-aware timestamps are normalized consistently.
- Identical retransmissions are deduplicated.
- Conflicting event identifiers are rejected.
- Authentication correlation respects the inclusive time boundary.
- Out-of-order authentication events are evaluated correctly.
- Unauthorized-time configuration changes generate alerts.
- Authorized maintenance controls do not generate equivalent false alerts.
- Unexpected synthetic communication relationships are detected.
- The watchdog operates independently of dashboard requests.
- Never-observed sources are distinguished from previously observed missing sources.
- Incident cases remain available across documented persistence operations.
- Investigation information is accessible through the dashboard and API.
- Incident reports are generated for review.

Executed measurements and verification results are documented in [Validation Evidence](docs/validation.md).

---

## Continuous Integration

The repository defines a GitHub Actions workflow for automated quality verification.

[View CI Workflow](.github/workflows/ci.yml)

The workflow covers:

- Ruff linting.
- Deterministic local tests.
- Docker Compose configuration validation.
- Complete HTTP integration verification on Ubuntu.

> [!NOTE]
> A configured workflow is not proof of a successful remote execution.
>
> Actual workflow results must be reviewed through GitHub Actions and the corresponding validation evidence.

---

## Performance and Validation

The project distinguishes configured operating parameters from measured performance.

### Configured Operating Parameters

| Parameter | Value |
| --- | --- |
| Represented assets | 4 |
| Detection scenarios | 4 |
| Authentication correlation window | 5 minutes |
| Heartbeat watchdog timeout | 10 seconds |

These values do not establish maximum throughput, guaranteed detection latency, or production scalability.

### Benchmarking Objectives

The following measurements are proposed for future controlled validation.

| Metric | Measurement Objective |
| --- | --- |
| Event ingestion throughput | Sustained accepted events per second. |
| Ingestion latency | Time required to validate and persist an event. |
| Detection latency | Time between relevant event arrival and alert creation. |
| Correlation latency | Time required to evaluate related events. |
| Search response time | Query performance under controlled data volumes. |
| CPU utilization | Processing resource consumption. |
| Memory utilization | Runtime memory consumption. |
| Database growth | Storage consumption under documented workloads. |
| Duplicate handling | Behavior under repeated event submissions. |
| Watchdog timing | Observed source-gap detection timing. |
| Recovery time | Behavior following controlled service restarts. |

Future benchmark reports should document:

- Host hardware and operating system.
- Runtime and container versions.
- Workload configuration.
- Event volume.
- Test duration.
- Measurement methodology.
- Observed results and variability.
- Experimental limitations.

Existing local measurements are available in [Validation Evidence](docs/validation.md).

No unmeasured benchmark values are presented as established results.

---

## Engineering Decisions

The project prioritizes reproducibility, resource efficiency, explicit security boundaries, and evidence-based validation.

### Design Principles

| Principle | Architectural Application |
| --- | --- |
| Modularity | Separate event generation, ingestion, detection, persistence, and investigation. |
| Local-first operation | Avoid mandatory external infrastructure. |
| Dependency minimization | Use the Python standard library for application execution. |
| Deterministic verification | Use reproducible positive and negative scenarios. |
| Evidence preservation | Retain original events and supporting identifiers. |
| Temporal consistency | Distinguish event, ingestion, and detection timestamps. |
| Operational context | Associate asset criticality and maintenance information. |
| Defensive scope | Avoid real industrial interactions and automated containment. |
| Explicit limitations | Document unsupported production capabilities. |
| Reproducibility | Provide containerized execution with a pinned runtime. |

### SIEM Architecture Selection

A complete Wazuh deployment was considered during the architectural evaluation.

The [official Wazuh Docker documentation](https://documentation.wazuh.com/current/deployment-options/docker/wazuh-container.html) was used as a reference for the resource requirements considered at the time of the project decision.

The evaluated single-node requirements included:

- 4 CPU cores.
- 8 GB of RAM.
- 50 GB of storage.

The available Docker Desktop environment reported:

| Resource | Observed Value |
| --- | --- |
| Architecture | `aarch64` |
| CPU allocation | 10 CPUs |
| Available memory | 8,319,438,848 bytes |
| Approximate available memory | 7.75 GiB |

The full Wazuh service was not installed.

Instead, the project selected a lightweight architecture based on:

- Python standard-library components.
- SQLite persistence.
- Docker Compose.
- Local HTTP communication.

This approach preserves real ingestion, persistence, search, detection, and dashboard functionality while reducing infrastructure requirements.

The objective is a minimal educational SIEM, not feature parity with Wazuh or commercial security platforms.

### Architectural Trade-offs

| Decision | Benefit | Limitation |
| --- | --- | --- |
| Python standard library | Reduced external dependencies. | Fewer framework-provided capabilities. |
| SQLite | Simple local persistence. | No established distributed storage architecture. |
| Synthetic events | Reproducible defensive experimentation. | No direct industrial visibility. |
| Localhost HTTP | Simplified local communication. | No production authentication or TLS. |
| Deterministic rules | Explainable detection behavior. | Limited detection coverage. |
| Logical security zones | Low-cost industrial context modeling. | No actual industrial network segmentation. |

---

## Known Limitations

Industrial OT Security Lab is an educational defensive security laboratory.

Its current limitations include:

- All represented industrial assets are fictional.
- All generated security events are synthetic.
- No actual PLC communication is performed.
- No physical industrial equipment is monitored.
- No actual industrial network segmentation is implemented.
- No production industrial DMZ is implemented.
- Detection coverage is limited to documented laboratory scenarios.
- Multiuser authentication is not implemented.
- TLS is not implemented.
- Automatic data retention is not implemented.
- High availability is not implemented.
- Tamper-evident forensic storage is not established.
- Production-scale throughput is not established.
- Automated containment and remediation are not implemented.
- No industrial cybersecurity certification is claimed.
- No regulatory compliance is claimed.
- No feature parity with enterprise SIEM platforms is claimed.

The laboratory must not be used as a replacement for production industrial security monitoring or professional incident response infrastructure.

---

## Roadmap

Future development prioritizes security engineering, detection quality, reliability, and measurable system behavior.

The following items represent planned or proposed work, not completed functionality.

### Phase 1 — Engineering Validation

- [ ] Validate startup in additional clean environments.
- [ ] Record remote CI execution evidence.
- [ ] Expand automated acceptance verification.
- [ ] Establish controlled benchmarking methodology.
- [ ] Expand temporal boundary testing.
- [ ] Document detection latency and resource consumption.

### Phase 2 — Security Hardening

- [ ] Introduce authenticated API access.
- [ ] Implement role-based access control.
- [ ] Add secure credential management.
- [ ] Implement TLS support.
- [ ] Introduce request size and rate limits.
- [ ] Expand security-oriented input validation tests.
- [ ] Introduce structured audit logging.
- [ ] Establish automated retention policies.

### Phase 3 — Detection Engineering

- [ ] Introduce versioned detection rule definitions.
- [ ] Evaluate declarative detection rule formats.
- [ ] Expand synthetic defensive detection scenarios.
- [ ] Document detection coverage and assumptions.
- [ ] Expand positive and negative test datasets.
- [ ] Introduce rule-specific false-positive analysis.
- [ ] Evaluate MITRE ATT&CK for ICS mappings.
- [ ] Evaluate Sigma-inspired detection interoperability.

### Phase 4 — Incident Management

- [ ] Introduce explicit incident lifecycle states.
- [ ] Expand analyst assignment capabilities.
- [ ] Introduce structured investigation notes.
- [ ] Define severity and prioritization policies.
- [ ] Expand evidence export formats.
- [ ] Evaluate tamper-evident evidence mechanisms.
- [ ] Introduce additional incident report templates.

### Phase 5 — Industrial Security Simulation

- [ ] Expand the fictional industrial asset inventory.
- [ ] Expand synthetic industrial protocol event datasets.
- [ ] Evaluate isolated virtual network segmentation.
- [ ] Model a virtual industrial DMZ.
- [ ] Expand authorized maintenance scenarios.
- [ ] Evaluate defensive monitoring across simulated zones.

All experiments must remain within controlled, authorized, isolated laboratory environments.

### Phase 6 — Reliability and Scalability

- [ ] Measure sustained event ingestion throughput.
- [ ] Evaluate concurrent ingestion behavior.
- [ ] Benchmark search and correlation performance.
- [ ] Measure CPU and memory consumption.
- [ ] Validate database backup and restoration.
- [ ] Evaluate database indexing and query optimization.
- [ ] Expand operational health metrics.

### Phase 7 — Interoperability

- [ ] Evaluate standardized security event schemas.
- [ ] Introduce documented event export interfaces.
- [ ] Evaluate optional external defensive monitoring integrations.
- [ ] Evaluate Wazuh integration in a suitable environment.
- [ ] Evaluate integration with synthetic industrial monitoring laboratories.

External integrations must preserve the project's defensive scope and must not introduce unauthorized industrial interactions.

---

## Engineering Competencies

This project explores practical concepts across multiple engineering and cybersecurity disciplines.

| Discipline | Concepts |
| --- | --- |
| Computer Engineering | System architecture and hardware/software context. |
| Industrial Cybersecurity | IT/OT security and industrial monitoring. |
| Industrial Automation | PLC, HMI, engineering workstation, and maintenance concepts. |
| Security Operations | Alert triage and evidence-based investigations. |
| Detection Engineering | Security hypotheses, correlation, and negative controls. |
| Incident Response | Investigation documentation and proposed response actions. |
| Computer Networks | Logical zones, HTTP communication, and telemetry availability. |
| Distributed Systems | Event ordering, temporal semantics, and deduplication. |
| Security Engineering | Trust boundaries, validation, and deployment restrictions. |
| Data Engineering | Structured event ingestion and persistence. |
| Database Engineering | SQLite and investigation data management. |
| Software Engineering | Modular architecture and automated verification. |
| DevOps | Containerization and continuous integration. |
| Reliability Engineering | Heartbeat monitoring and persistence. |
| Quality Engineering | Deterministic tests and control scenarios. |
| Technical Documentation | Runbooks, incident reports, and validation evidence. |

The project is maintained as an educational engineering portfolio emphasizing technical understanding, reproducibility, and transparent validation.

---

## Documentation

Additional technical documentation is available in the `docs/` directory.

| Document | Description |
| --- | --- |
| [Detection Runbooks](docs/runbooks.md) | Detection hypotheses, investigation procedures, and false-positive considerations. |
| [Example Incident Report](docs/incident-example.md) | Example investigation history and supporting evidence. |
| [Validation Evidence](docs/validation.md) | Executed verification and local measurements. |
| [Dashboard Screenshot](docs/painel.png) | Visual evidence captured from the running laboratory. |
| [CI Workflow](.github/workflows/ci.yml) | Automated verification configuration. |

### External Technical References

- [Python Documentation](https://docs.python.org/3.13/)
- [Python SQLite Documentation](https://docs.python.org/3.13/library/sqlite3.html)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Wazuh Docker Documentation](https://documentation.wazuh.com/current/deployment-options/docker/wazuh-container.html)
- [MITRE ATT&CK for ICS](https://attack.mitre.org/matrices/ics/)
- [NIST SP 800-82 Rev. 3](https://csrc.nist.gov/pubs/sp/800/82/r3/final)

External references provide educational and architectural context.

Their inclusion does not imply formal framework coverage, certification, or compliance.

---

## Contributing

Technical discussions, reproducible issue reports, and defensive engineering improvements are welcome.

Recommended contribution workflow:

1. Review the relevant project documentation.
2. Describe the proposed change and engineering objective.
3. Create a focused development branch.
4. Implement the change.
5. Add or update relevant automated tests.
6. Include positive and negative controls for detection changes.
7. Execute the applicable verification procedures.
8. Update affected documentation.
9. Submit a pull request with a clear technical description.
10. Include reproducible evidence for behavioral or performance claims.

Contributions should preserve the project's architectural boundaries, defensive scope, security constraints, and reproducibility objectives.

---

## Responsible Use

This repository is intended exclusively for educational, defensive, and authorized cybersecurity experimentation.

The laboratory does not authorize interaction with external systems or industrial infrastructure.

Users must not:

- Target unauthorized systems.
- Connect the MVP directly to production industrial networks.
- Submit confidential production security telemetry.
- Expose the unauthenticated service to untrusted networks.
- Interpret synthetic alerts as evidence of real-world compromise.
- Execute proposed response actions against actual industrial equipment without appropriate authorization and operational review.

Industrial environments require particular consideration of safety, availability, operational continuity, and authorized change management.

---

<div align="center">

### Industrial OT Security Lab

**Computer Engineering · Industrial Cybersecurity · Detection Engineering · SOC Operations · Defensive Security**

An educational engineering laboratory focused on reproducibility, explainable detections, operational context, and evidence-based validation.

</div>
