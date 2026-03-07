# Product Breakdown Structure (PBS)

## Software

| ID | Deliverable | Type | Notes |
|:---|:------------|:--------------------------------------------------|:------|
| S1 | Portale per Cittadini | Software | Web app per i cittadini. Include mappa interattiva, form di segnalazione e dashboard utente. |
| S2 | Pagina Admin/Staff  | Software | Interfaccia dedicata agli uffici per la gestione, la moderazione e la visualizzazione statistiche private. |
| S3 | Servizi API | Software | API Gateway + Business Logic che gestisce la comunicazione tra database e interfacce. |
| S4 | Modulo di Accesso e Autenticazione | Software | Gestione autenticazione, permessi e verifica email. |
| S5 | Sistema gestione Mappe | Software | Modulo che gestisce le coordinate e il caricamento delle mappe OpenStreetMap. |
| S6 | Logica di Segnalazione  | Software | Gestione del ciclo di vita della segnalazione  e logica di anonimato pubblico  |
| S7 | Comunicazione e Messaggistica | Software | Sistema di scambio messaggi Comune-Cittadino e motore di notifiche (in app o email). |
| S8 | Raccolta Statistiche e Reportistica | Software | Modulo di calcolo per statistiche aggregate e generazione file CSV. |

## Infrastruttura

| ID | Deliverable | Type | Notes |
|:---|:------------|:-----|:------|
| I1 |Allestimento Server e Spazio Cloud (Staging & Prod) | Infrastruttura | Configurazione degli ambienti di test e produzione  |
| I2 | SetUp del Docker | Infrastruttura | Gestione di Docker (Kubernetes)  |
| I3 |  Database | Infrastruttura | Gestione Informazioni e coordinate geografiche |
| I4 | Archivio Foto e Documenti | Infrastruttura | Storage per le immagini caricate (max 3 per segnalazione). |
| I5 | Pipeline CI/CD  | Infrastruttura | Script di automazione per build, test e deploy (es. GitHub Actions o GitLab CI). |
| I6 | Monitoraggio Guasti | Infrastruttura | Sistema di monitoraggio  e gestione log per la manutenzione. |
| I7 | Sicurezza e Protezione | Infrastruttura | Sistemi di difesa per proteggere i dati e prevenire accessi non autorizzati (Firewall, gestione dei certificati, crittografia) |
| I8 | Backup e Piano di Recupero | Infrastruttura | Procedure automatizzate di backup giornaliero del database e dello storage immagini. |
| I9 | Integrazione dei Servizi Esterni di gestione mappe | Infrastruttura | Configurazione dell'accesso ai tile di OpenStreetMap  | 

## Documentazione

| ID | Deliverable | Type | Notes |
|:---|:------------|:--------------------------------------------------|:------|
| D1 | Pianificazione di progetto  | Document | Piano dei rilasci, Analisi dei rischi e Allocazione delle risorse  |
| D2 | Documento di visione | Document | Visione, obiettivi |
| D3 | Documento dei requisiti e Specifiche UX| Document | User Stories per indicare i ruoli dei diversi utenti , requisiti di accessibilità |
| D4 | Architettura | Document | Descrizione del backend , Database e integrazione mappe. |
| D5 | Documentazione API | Document | Documentazione interattiva Swagger per l'integrazione di servizi terzi. |
| D6 | Pianificazione dei Test | Document | Strategia di testing (Unit, Integration, E2E) |
| D7 | Manuale Ops e DevOps | Document | Istruzioni per il deploy tramite Docker/Kubernetes e configurazione dei backup. |
| D8 | Manuali per User e Admin  | Document | Guide illustrate per il cittadino e per l'operatore comunale (gestione segnalazioni). |
| D9 | Privacy e Note legali | Document | Protezione e Trattamento dei dati privati e Termini di servizio. |
| D10 | Gestione del Modello Open Source | Document | Licenza software  e linee guida per i contributori esterni. |


### Motivazioni e Assunzioni della PBS

La scomposizione dei deliverable (PBS) è stata guidata dalla necessità di creare un sistema modulare, scalabile e conforme agli standard tecnologici e legali della Pubblica Amministrazione italiana.

#### Logica di Decomposizione
* **Separazione delle Interfacce (S1, S2):** È stato scelto di fare una  distinzione tra il portale pubblico (focalizzato su usabilità e accessibilità) e la console di amministrazione per gli operatori comunali. Questa scelta risponde a requisiti di sicurezza e esigenze degli utenti completamente diversi.
* **Disaccoppiamento dei Servizi (S3-S8):** I servizi sono isolati in moduli indipendenti. Ciò garantisce che l'evoluzione del sistema di messaggistica (S7) o del motore statistico (S8) non impatti sulla stabilità dei processi di segnalazioni e la loro gestione geospaziale.



#### Assunzioni e Vincoli Tecnologici
1.  **Controllo Dati GeoSpaziali:** Si è assunta l'integrazione di **OpenStreetMap** tramite librerie open-source. Questa scelta garantisce l'assenza di costi di licenza e l'indipendenza da provider proprietari, in linea con la filosofia open-source di Participium.
2.  **Gestione Dati Geografici:** Il database (I3) è ipotizzato come relazionale (PostgreSQL) con estensione che permetta di manipolare i dati geografici. È un'assunzione critica per gestire in modo performante le query spaziali (es. calcolo delle segnalazioni entro un raggio specifico) fondamentali per la mappa di Torino.
3. **Conformità normativa:** Il progetto include deliverable dedicati alla gestione della privacy (D9) e ai requisiti di accessibilità (D3), assumendo il rispetto delle normative europee sulla protezione dei dati e sull’accessibilità dei servizi digitali pubblici.
4.  **Architettura basata su API:** L'adozione di uno standard **Swagger (D5)** è finalizzata alla futura estensibilità del sistema, permettendo l'integrazione di servizi terzi o lo sviluppo di interfacce alternative (es. chatbot o app mobile native).

---

# Work Breakdown Structure (WBS)

### WBS with traceability to PBS
| WBS ID | Work Package | Traced PBS outputs (IDs) |
|:-------|:-------------|:-------------------------|
| **1.0** | **Gestione Progetto e Definizione Requisiti** | **D1, D2, D3** |
| 1.1 | Avvio progetto, analisi dei rischi e pianificazione  | D1, D2 |
| 1.2 | Elicitazione requisiti e progettazione UX/Accessibilità | D3 |
| **2.0** | **Progettazione Architetturale e Design API** | **D4, D5, S3** |
| 2.1 | Definizione architettura tecnica e schema dati  | D4 |
| 2.2 | Sviluppo logica API Gateway e documentazione Swagger | S3, D5 |
| **3.0** | **Configurazione Infrastruttura e Piattaforma** | **I1, I2, I5, I7, I9** |
| 3.1 | Setup ambienti Cloud, Docker e pipeline CI/CD | I1, I2, I5 |
| 3.2 | Integrazione servizi mappe  e sicurezza | I9, I7 |
| **4.0** | **Sviluppo Backend e Livello Dati** | **S4, S5, S6, S7, S8, I3, I4** |
| 4.1 | Implementazione Database geospaziale e storage informazioni/foto | I3, I4 |
| 4.2 | Sviluppo moduli Accesso, Mappe e Logica Segnalazioni | S4, S5, S6 |
| 4.3 | Sviluppo sistemi di Messaggistica, Notifiche e Statistiche | S7, S8 |
| **5.0** | **Implementazione Frontend** | **S1, S2** |
| 5.1 | Sviluppo Portale per cittadini  | S1 |
| 5.2 | Sviluppo Console gestionale per Operatori e Admin | S2 |
| **6.0** | **Collaudo, Privacy e Regole Open Source** | **D6, D9, D10** |
| 6.1 | Esecuzione piano di test (Unit, Integration, E2E) | D6 |
| 6.2 | Definizione policy Privacy e licenza Open Source | D9, D10 |
| **7.0** | **Rilascio e  Monitoraggio** | **D7, D8, I6, I8** |
| 7.1 | Setup monitoraggio, gestione log e procedure di backup | I6, I8 |
| 7.2 | Finalizzazione manuali operativi e guide utente | D7, D8 |

---

### Rationale e Strategia di Decomposizione

La WBS è organizzata per domini tecnici (Infrastruttura, Backend, Frontend) e fasi del ciclo di vita ben definiti. Questa struttura permette di assegnare pacchetti a figure specializzate (DevOps, Full-stack, UI/UX) e isolare la fase di validazione e collaudo. Tale separazione garantisce un controllo indipendente dal processo di sviluppo.



#### Assunzioni Architetturali e Organizzative
* **Sviluppo Parallelo (API-First):** Si assume che la definizione del contratto delle API preceda la scrittura del codice. Ciò permette lo sviluppo dei frontend (ad esempio tramite mocking dei dati), riducendo la dipendenza tra team backend e frontend.
* **Separazione dei Frontend (S1, S2):** Le interfacce per cittadini e amministratori sono trattate distintamente. Questa scelta  deriva dalla necessità di gestire in modo separato i requisiti di accessibilità per il portale pubblico e le attività di amministrazione della console di gestione.

#### Dipendenze Chiave
1.  **Infrastruttura:** Il setup di Cloud, Docker e delle pipeline CI/CD è indispensabile a ogni attività di sviluppo per garantire test e deploy continui.
2.  **Vincolo Geospaziale:** L'implementazione del database e della logica cartografica è vincolante per la finalizzazione dei frontend, in quanto ne definisce la struttura dati portante.
3.  **Stabilità per il Rilascio:** Il collaudo finale e la redazione della manualistica sono subordinati alla stabilità funzionale dei moduli software (S1-S8) e  rappresentano la chiusura logica del progetto prima della consegna.


---

# Gantt, dependencies, and critical path

## Activity table
| ID | Activity | Duration | Dependencies | Start | End | Critical | Milestone |
|:---|:---------|:---------|:-------------|:------|:----|:------|:---------|
| R# |          |          |              |       |     |       |          |


## Critical path
`X → X → X → ...`



---

# Risk Management

**Scales and thresholds**
- **Probability (P)**: 1 (rare) … 5 (almost certain)
- **Impact (I)**: 1 (minor) … 5 (critical)
- **Exposure**: `P × I` (range 1–25)

Risk level thresholds (by exposure):
- **Low**: 1–5
- **Medium**: 6–10
- **High**: 11–16
- **Very High**: >16



## Risks table
| ID | Risk | Category | P | I | P×I | Level | Mitigation / Response strategy |
|:---|:-----|:---------|--:|--:|----:|:------|:-------------------------------|
|  |      |          |   |   |     |       |                                |


