<a name="top"></a>

# Participium 🏙️

<div align="center">

**Group 02 · Software Engineering · Politecnico di Torino · A.Y. 2025/2026**

[🇬🇧 Read in English](#english) · [🇮🇹 Leggi in italiano](#italiano)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-FF6C37?style=for-the-badge&logo=postman&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-43B02A?style=for-the-badge&logo=selenium&logoColor=white)
![GitLab CI](https://img.shields.io/badge/GitLab_CI-FC6D26?style=for-the-badge&logo=gitlab&logoColor=white)

</div>

<a name="english"></a>

## 🇬🇧 English

### 📌 Academic context and overview

**Participium** is a citizen-participation web system designed for the Municipality of Turin. It provides a reference scenario for reporting urban issues, following their progress and supporting communication between citizens and municipal offices.

This repository documents the work carried out by **Group 02** during the Software Engineering course at Politecnico di Torino (2025/2026). The course instructors provided the system specifications, original repository, assignment templates and reference application used for the testing activities. Our group completed the assigned deliverables, focusing on project planning, requirements engineering, system modelling, software verification, and local development deployment. The reference application is not presented as software developed entirely by our group.

### ✨ Reference system

The system specification covers:

- Geo-located urban issue reports, with descriptions, categories and up to three photos.
- Public map and table views, filtering, report tracking and CSV export.
- Citizen registration, public anonymity options and role-based access for municipal staff and administrators.
- Report status transitions, notifications, report following and direct messaging.
- Public and administrative statistics.

These are the intended system capabilities; the acceptance testing deliverables also document discrepancies between the specification and the reference implementation.

System descriptions: [English](doc/Participium.md) · [Italiano](doc/Participium_it.md).

### 📐 Project deliverables

| Task | Activity | Group work and evidence |
|---|---|---|
| 01 | Project Management | [PBS, WBS, Gantt, dependencies, critical path and risk management](doc/deliverable/01_ProjectManagement.md) |
| 02 | Requirements Engineering | [Stakeholders, context diagram, interfaces, personas, user stories, functional and non-functional requirements](doc/deliverable/02_RequirementsEngineering.md) |
| 03 | Use Cases | [Use case diagram, narratives and requirements traceability](doc/deliverable/03_UseCases.md) |
| 04 | Architecture and Design | [Glossary/class diagram and deployment diagram](doc/deliverable/04_GlossaryAndDeployment.md) |
| 05 | Black-Box Testing | [Analysis report](doc/deliverable/05_BlackBoxReport.md) and [pytest suite](src/backend/tests/blackbox) |
| 06 | White-Box Testing | [Control-flow and coverage analysis](doc/deliverable/06_WhiteBoxReport.md) and [pytest suite](src/backend/tests/whitebox) |
| 07 | Implementation Coverage Testing | [Unit](src/backend/tests/unit), [integration](src/backend/tests/integration) and [end-to-end tests](src/backend/tests/e2e) |
| 08 | API Acceptance Testing | [Postman collection and environment](src/backend/postman) |
| 09 | UI Acceptance Testing | [Selenium suite](src/frontend/tests/selenium) and [bug report](doc/deliverable/09_Selenium_UI_Bug_Report.md) |
| 10 | Docker Development Deployment | [Backend and frontend Dockerfiles and Docker Compose configuration](docker) |

Selected modelling artifacts from the group deliverables:

| Project planning | Requirements and design |
|---|---|
| [Gantt diagram](data/img/Gantt.png) | [Context diagram](data/img/ContextDiagram.svg) |
| [Risk table](data/img/TabRischi.png) | [Use case diagram](data/img/UseCaseDiagramFinale.svg) |
| | [Glossary/class diagram](data/img/GlossarioParticipium.svg) · [Deployment diagram](data/img/ParticipiumDeployment.svg) |

### 🏗️ Reference architecture and technology stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | React, TypeScript, Vite, Leaflet | Web interface and interactive maps |
| Backend | Python, Flask, SQLAlchemy | REST API, application logic and persistence |
| Database | SQLite (default local setup), MySQL 8 (Docker) | Persistent application data |
| Testing | pytest, coverage.py, Postman/Newman, Selenium | Backend verification, API and browser acceptance testing |
| Development deployment | Docker, Docker Compose | Running frontend, backend and database together |
| CI | GitLab CI | Automated testing and report generation |

### 🧪 Testing and quality assurance

- **Black-box testing:** test design based on documented contracts, requirements, valid and invalid inputs, and boundary conditions.
- **White-box testing:** control-flow graphs, atomic conditions, structural lower bounds, node, edge, condition, loop and path coverage, and minimal test suite design.
- **Implementation coverage:** automated unit, integration and end-to-end tests exercising application behaviour, validation and error paths.
- **API acceptance:** external HTTP requests using Postman, with Newman execution supported by the CI configuration.
- **UI acceptance:** browser-level Selenium tests for public views, authentication, citizens, operators and administrators. The bug report includes reproduction steps, expected and observed behaviour, and supporting evidence.

The repository contains the original GitLab CI configuration. It is not a GitHub Actions workflow. No new coverage percentage or passing-test count is claimed here.

### 🚀 Local development deployment

The Docker configuration is part of Task 10. With Docker and Docker Compose installed, run from the repository root:

```bash
docker compose -f docker/docker-compose.yml up --build
```

| Service | Local address |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:5050/api/v1 |
| Swagger UI | http://localhost:5050/apidocs/ |
| MySQL | localhost:3306 |

To stop the services:

```bash
docker compose -f docker/docker-compose.yml down
```

This is a development configuration with demo data and default development credentials, not a production-ready deployment. Use only in a trusted local environment. For native setup and test commands, see the [backend README](src/backend/README.md) and [frontend README](src/frontend/README.md).

### 📁 Repository structure and documentation

```text
Participium/
├── doc/
│   ├── deliverable/       # Group reports and design artifacts
│   ├── Participium.md
│   ├── Participium_it.md
│   ├── OfficialDocumentation.md
│   └── Participium_Implementation_Spec.md
├── data/                 # Images and reference documentation
├── src/
│   ├── backend/          # Reference backend, tests and Postman suite
│   └── frontend/         # Reference frontend and Selenium tests
├── docker/               # Development deployment
├── task/                 # Course assignment specifications
└── .gitlab-ci.yml        # Original CI configuration
```

Reference documentation provided for the course: [official requirements engineering documentation](doc/OfficialDocumentation.md) · [implementation specification](doc/Participium_Implementation_Spec.md).

### 🙏 Acknowledgements

The original system concept, specifications, teaching material, templates and reference implementation are attributed to the course instructors and their respective authors. The completed deliverables and associated testing and deployment work are the collective work of Group 02. This portfolio README describes that academic work without claiming individual authorship of the entire system.

[↑ Back to top](#top)

---

<a name="italiano"></a>

## 🇮🇹 Italiano

### 📌 Contesto accademico e panoramica

**Participium** è un sistema web di partecipazione civica progettato per il Comune di Torino. Costituisce uno scenario di riferimento per segnalare problemi urbani, seguirne l'evoluzione e supportare la comunicazione tra cittadini e uffici comunali.

Questo repository documenta il lavoro svolto dal **Gruppo 02** durante il corso di Ingegneria del Software del Politecnico di Torino (2025/2026). I docenti hanno fornito le specifiche del sistema, il repository originale, i template delle consegne e l'applicazione di riferimento utilizzata per le attività di testing. Il nostro gruppo ha completato i deliverable assegnati, concentrandosi sulla pianificazione del progetto, sull'ingegneria dei requisiti, sulla modellazione del sistema, sulla verifica del software e sul deployment locale di sviluppo. L'applicazione di riferimento non viene presentata come software interamente sviluppato dal nostro gruppo.

### ✨ Sistema di riferimento

La specifica del sistema comprende:

- Segnalazioni geolocalizzate di problemi urbani, con descrizioni, categorie e fino a tre foto.
- Consultazione pubblica tramite mappa e tabella, filtri, monitoraggio delle segnalazioni ed esportazione CSV.
- Registrazione dei cittadini, opzione di anonimato pubblico e accessi differenziati per operatori comunali e amministratori.
- Transizioni di stato delle segnalazioni, notifiche, follow e messaggistica diretta.
- Statistiche pubbliche e amministrative.

Queste sono le funzionalità previste dal sistema; i deliverable di acceptance testing documentano anche le discrepanze tra specifica e implementazione di riferimento.

Descrizioni del sistema: [English](doc/Participium.md) · [Italiano](doc/Participium_it.md).

### 📐 Deliverable del progetto

| Task | Attività | Lavoro del gruppo e documentazione |
|---|---|---|
| 01 | Project Management | [PBS, WBS, Gantt, dipendenze, percorso critico e gestione dei rischi](doc/deliverable/01_ProjectManagement.md) |
| 02 | Requirements Engineering | [Stakeholder, diagramma di contesto, interfacce, personas, user stories, requisiti funzionali e non funzionali](doc/deliverable/02_RequirementsEngineering.md) |
| 03 | Use Cases | [Diagramma dei casi d'uso, narrative e tracciabilità dei requisiti](doc/deliverable/03_UseCases.md) |
| 04 | Architecture and Design | [Glossario/diagramma delle classi e diagramma di deployment](doc/deliverable/04_GlossaryAndDeployment.md) |
| 05 | Black-Box Testing | [Report di analisi](doc/deliverable/05_BlackBoxReport.md) e [suite pytest](src/backend/tests/blackbox) |
| 06 | White-Box Testing | [Analisi del flusso di controllo e della copertura](doc/deliverable/06_WhiteBoxReport.md) e [suite pytest](src/backend/tests/whitebox) |
| 07 | Implementation Coverage Testing | [Test unitari](src/backend/tests/unit), [di integrazione](src/backend/tests/integration) ed [end-to-end](src/backend/tests/e2e) |
| 08 | API Acceptance Testing | [Collezione e ambiente Postman](src/backend/postman) |
| 09 | UI Acceptance Testing | [Suite Selenium](src/frontend/tests/selenium) e [report dei bug](doc/deliverable/09_Selenium_UI_Bug_Report.md) |
| 10 | Docker Development Deployment | [Dockerfile di backend e frontend e configurazione Docker Compose](docker) |

Alcuni artefatti di modellazione dei deliverable del gruppo:

| Pianificazione | Requisiti e progettazione |
|---|---|
| [Diagramma di Gantt](data/img/Gantt.png) | [Diagramma di contesto](data/img/ContextDiagram.svg) |
| [Tabella dei rischi](data/img/TabRischi.png) | [Diagramma dei casi d'uso](data/img/UseCaseDiagramFinale.svg) |
| | [Glossario/diagramma delle classi](data/img/GlossarioParticipium.svg) · [Diagramma di deployment](data/img/ParticipiumDeployment.svg) |

### 🏗️ Architettura di riferimento e stack tecnologico

| Componente | Tecnologia | Finalità |
|---|---|---|
| Frontend | React, TypeScript, Vite, Leaflet | Interfaccia web e mappe interattive |
| Backend | Python, Flask, SQLAlchemy | REST API, logica applicativa e persistenza |
| Database | SQLite (configurazione locale predefinita), MySQL 8 (Docker) | Persistenza dei dati applicativi |
| Testing | pytest, coverage.py, Postman/Newman, Selenium | Verifica del backend, acceptance testing API e browser |
| Deployment di sviluppo | Docker, Docker Compose | Avvio congiunto di frontend, backend e database |
| CI | GitLab CI | Automazione dei test e generazione dei report |

### 🧪 Testing e Quality Assurance

- **Black-box testing:** progettazione dei test sulla base dei contratti documentati, dei requisiti, degli input validi e non validi e dei valori limite.
- **White-box testing:** grafi del flusso di controllo, condizioni atomiche, structural lower bound, copertura di nodi, archi, condizioni, cicli e percorsi e progettazione di suite minimali.
- **Implementation coverage:** test automatici unitari, di integrazione ed end-to-end per verificare il comportamento applicativo, la validazione e i percorsi di errore.
- **API acceptance:** richieste HTTP esterne mediante Postman, con esecuzione Newman supportata dalla configurazione CI.
- **UI acceptance:** test Selenium a livello di browser per consultazione pubblica, autenticazione, cittadini, operatori e amministratori. Il report dei bug include passi di riproduzione, comportamento atteso e osservato ed evidenze.

Il repository contiene la configurazione GitLab CI originale. Non si tratta di un workflow GitHub Actions. Non vengono dichiarati nuovi valori percentuali di copertura o conteggi dei test superati.

### 🚀 Deployment locale di sviluppo

La configurazione Docker fa parte del Task 10. Con Docker e Docker Compose installati, eseguire dalla root del repository:

```bash
docker compose -f docker/docker-compose.yml up --build
```

| Servizio | Indirizzo locale |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:5050/api/v1 |
| Swagger UI | http://localhost:5050/apidocs/ |
| MySQL | localhost:3306 |

Per arrestare i servizi:

```bash
docker compose -f docker/docker-compose.yml down
```

Si tratta di una configurazione di sviluppo con dati dimostrativi e credenziali predefinite di sviluppo, non di un deployment pronto per la produzione. Utilizzarla soltanto in un ambiente locale fidato. Per l'avvio nativo e i comandi di testing, consultare il [README del backend](src/backend/README.md) e il [README del frontend](src/frontend/README.md).

### 📁 Struttura del repository e documentazione

```text
Participium/
├── doc/
│   ├── deliverable/       # Report e artefatti di progettazione del gruppo
│   ├── Participium.md
│   ├── Participium_it.md
│   ├── OfficialDocumentation.md
│   └── Participium_Implementation_Spec.md
├── data/                 # Immagini e documentazione di riferimento
├── src/
│   ├── backend/          # Backend di riferimento, test e suite Postman
│   └── frontend/         # Frontend di riferimento e test Selenium
├── docker/               # Deployment di sviluppo
├── task/                 # Tracce delle attività del corso
└── .gitlab-ci.yml        # Configurazione CI originale
```

Documentazione di riferimento fornita per il corso: [documentazione ufficiale dei requisiti](doc/OfficialDocumentation.md) · [specifica implementativa](doc/Participium_Implementation_Spec.md).

### 🙏 Riconoscimenti

L'idea originale del sistema, le specifiche, il materiale didattico, i template e l'implementazione di riferimento sono attribuiti ai docenti del corso e ai rispettivi autori. I deliverable completati e le relative attività di testing e deployment sono il lavoro collettivo del Gruppo 02. Questo README da portfolio descrive il lavoro accademico senza attribuire a un singolo studente la paternità dell'intero sistema.

[↑ Torna all'inizio](#top)
