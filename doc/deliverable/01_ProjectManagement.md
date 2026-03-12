# Product Breakdown Structure (PBS)


| ID | Deliverable | Type | Notes |
|:---|:------------|:--------------------------------------------------|:------|
| S1 | Portale per Cittadini | Software | Web app per i cittadini. Include mappa interattiva, form di segnalazione e dashboard utente. |
| S2 | Pagina Admin/Staff  | Software | Interfaccia dedicata agli uffici per la gestione, la moderazione e la visualizzazione statistiche private. |
| S3 | Servizi API | Software | API Gateway + livello applicativo che gestisce la comunicazione e l’elaborazione delle richieste tra interfacce e database. |
| S4 | Modulo di Accesso e Autenticazione | Software | Gestione autenticazione, permessi e verifica email. |
| S5 | Sistema gestione Mappe | Software | Modulo che gestisce le coordinate e il caricamento delle mappe OpenStreetMap. |
| S6 | Logica di Segnalazione  | Software | Gestione del ciclo di vita della segnalazione  e logica di anonimato pubblico.  |
| S7 | Comunicazione e Messaggistica | Software | Sistema di scambio messaggi Comune-Cittadino e motore di notifiche (in app o email). |
| S8 | Raccolta Statistiche e Reportistica | Software | Modulo di calcolo per statistiche aggregate e generazione file CSV. |
| I1 |Configurazione dell’infrastruttura server e dello spazio cloud | Infrastruttura | Configurazione degli ambienti di test e produzione. |
| I2 | SetUp del Docker | Infrastruttura | Gestione di Docker (Kubernetes)  |
| I3 |  Database | Infrastruttura | Gestione Informazioni e coordinate geografiche |
| I4 | Archivio Foto e Documenti | Infrastruttura | Storage per le immagini caricate (max 3 per segnalazione). |
| I5 | Pipeline CI/CD  | Infrastruttura | Implementazione della pipeline automatizzata per build, test e deploy. |
| I6 | Monitoraggio dei Guasti | Infrastruttura | Sistema di monitoraggio  e gestione log per la manutenzione. |
| I7 | Sicurezza e Protezione | Infrastruttura | Sistemi di difesa per proteggere i dati e prevenire accessi non autorizzati (Firewall,  crittografia) |
| I8 | Backup e Piano di Recupero | Infrastruttura | Procedure automatizzate di backup periodico del database e dello storage immagini. |
| I9 | Integrazione dei Servizi Esterni di gestione mappe | Infrastruttura | Configurazione dell'accesso alle mappe di OpenStreetMap  | 
| D1 | Pianificazione di progetto  | Document | Piano dei rilasci, Analisi dei rischi e Allocazione delle risorse. |
| D2 | Documento di visione | Document | Visione, obiettivi |
| D3 | Documento dei requisiti e Specifiche UX| Document | User Stories per indicare i ruoli dei diversi utenti , requisiti di accessibilità. |
| D4 | Architettura | Document | Descrizione del backend , Database e integrazione mappe. |
| D5 | Documentazione API | Document | Documentazione interattiva Swagger per l'integrazione di servizi terzi. |
| D6 | Pianificazione dei Test | Document | Strategia di testing (unitari, di integratione, globali). |
| D7 | Manuale Ops e DevOps | Document | Istruzioni per il deploy tramite Docker/Kubernetes e configurazione dei backup. |
| D8 | Manuali per User e Admin  | Document | Guide illustrate per il cittadino e per l'operatore comunale/admin (gestione segnalazioni). |
| D9 | Privacy e Note legali | Document | Protezione e Trattamento dei dati privati e Termini di servizio. |
| D10 | Gestione del Modello Open Source | Document | Licenza software  e linee guida per i contributori esterni. |


### Motivazioni e Assunzioni della PBS

Il modo in cui sono stati selezionati e suddivisi i prodotti della PBS è derivato dall'idea di  creare un sistema modulare, scalabile e adatto agli standard tecnologici e legali della Pubblica Amministrazione.

#### Logica di Decomposizione
* **Separazione delle Interfacce (S1, S2):** È stato scelto di fare una  distinzione tra il portale per i cittadini (focalizzato su usabilità e accessibilità) e la console di amministrazione per gli operatori comunali/admin. Questa scelta riflette il fatto che le due tipologie di utente hanno esigenze completamente diverse.
* **Disaccoppiamento dei Servizi (S3-S8):** I servizi sono isolati in moduli indipendenti. Ciò garantisce che l'evoluzione del sistema di messaggistica (S7) o del sistema di reportistica (S8) non impattino sui processi di produzione dei moduli di segnalazione e di gestione delle mappe.



#### Assunzioni e Vincoli Tecnologici
1.  **Controllo Coordinate GeoSpaziali:** è stata assunta l'integrazione di OpenStreetMap tramite librerie open-source. Questa scelta garantisce l'assenza di costi di licenza e l'indipendenza da provider proprietari, in linea con il requisito principale secondo cui Participium deve essere un progetto open source.
2.  **Gestione Dati:** Il database (I3) è ipotizzato come relazionale (ad esempio PostgreSQL) con estensione che permetta di manipolare i dati geografici. Questa assunzione serve a gestire in modo performante le query spaziali (es. calcolo delle segnalazioni entro un raggio specifico) e manipolare la mappa in maniera efficiente.
3. **Conformità normativa:** Il progetto include prodotti dedicati alla gestione della privacy (D9) e ai requisiti di accessibilità (D3). Questa scelta deriva dalla volontà di garantire il rispetto delle normative sulla protezione dei dati e sull’accessibilità dei servizi digitali pubblici.
4.  **Architettura basata su API:** L'adozione di uno standard Swagger (D5) è finalizzata alla futura estensibilità del sistema, permettendo l'integrazione di servizi terzi o lo sviluppo di interfacce alternative (es. chatbot o app mobile native).

---

# Work Breakdown Structure (WBS)

### WBS with traceability to PBS
| WBS ID | Work Package | Traced PBS outputs (IDs) |
|:-------|:-------------|:-------------------------|
| **1.0** | **Gestione Progetto e Definizione Requisiti** | **D1, D2, D3** |
| 1.1 | Avvio progetto, analisi dei rischi e pianificazione  | D1, D2 |
| 1.2 | Analisi requisiti | D3 |
| **2.0** | **Progettazione Architetturale e Design API** | **D4, D5, S3** |
| 2.1 | Definizione architettura tecnica, UX eschema dati | D4 |
| 2.2 | Sviluppo logica API Gateway e documentazione Swagger | S3, D5 |
| **3.0** | **Configurazione Infrastruttura e Piattaforma** | **I1, I2, I5, I7, I9** |
| 3.1 | Setup ambienti Cloud, Docker e pipeline CI/CD | I1, I2, I5 |
| 3.2 | Integrazione servizi mappe e sicurezza | I9, I7 |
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

### Decisioni e Motivazioni della Struttura

La WBS è stata organizzata suddividendo il lavoro in base alle principali componenti del sistema (Infrastruttura, Backend e Frontend). Questa scelta non risponde soltanto all’esigenza di distribuire le attività tra le diverse competenze del team, ma mira anche a garantire la separazione tra lo sviluppo delle funzionalità principali e le successive fasi di verifica.

---

### Scelte Architetturali e Organizzative

**Focus sulla progettazione delle API**  
Una decisione progettuale rilevante è stata definire il contratto delle API come attività prioritaria. Questo approccio consente di disaccoppiare frontend e backend: il team frontend può infatti procedere in parallelo utilizzando dati simulati, senza dover attendere l’implementazione completa della logica nel lato backend. Ciò permette di ridurre i tempi complessivi di sviluppo e migliorare la parallelizzazione delle attività.

**Specializzazione delle interfacce**  
Sebbene il sistema sia concepito come un’unica piattaforma integrata, i frontend destinati ai cittadini (S1) e agli amministratori (S2) sono stati trattati come moduli distinti. Questa scelta deriva dalla differenza emersa nei requisiti: da un lato la necessità di garantire elevati livelli di accessibilità e semplicità d’uso per i cittadini, dall’altro la presenza di funzionalità di monitoraggio e gestione più avanzate richieste dal personale comunale.

---

### Dipendenze Chiave 

**1. Infrastruttura come base del sistema**  
La configurazione dell’ambiente cloud e delle pipeline di CI/CD rappresenta il primo passo necessario per lo sviluppo del sistema. Questa infrastruttura permette di automatizzare test e deploy, rendendo possibile un processo di sviluppo basato su integrazione e aggiornamenti frequenti.

**2. Gestione dei dati geospaziali**  
Data la natura del progetto, la gestione dei dati geospaziali rappresenta una componente centrale del sistema. L’applicazione definisce la struttura dei dati geografici nel database (latitudine, longitudine, categorie di segnalazioni) e la logica necessaria per integrarli con il frontend. La visualizzazione cartografica vera e propria è affidata a servizi esterni come OpenStreetMap, mentre il sistema gestisce la logica che permette agli utenti di esplorare e analizzare le segnalazioni.

**3. Condizioni per il rilascio**  
Il collaudo finale e la preparazione della documentazione utente possono essere effettuati solo dopo che tutti i moduli del sistema (S1–S8) hanno raggiunto una sufficiente stabilità. Questa fase serve a verificare il corretto funzionamento complessivo del sistema prima della consegna al Comune.


---

# Gantt, dependencies, and critical path

## Activity table

| ID | Activity | Duration | Dependencies | Start | End | Critical | Milestone |
|:---|:---------|:---------|:-------------|:------|:----|:------|:---------|
| R1 | Avvio progetto, analisi dei rischi e pianificazione | 2 | -- | W1 | W2 | Yes | No |
| R2 | Analisi dei requisiti | 4 | R1 | W3 | W6 | Yes | Yes |
| R3 | Definizione architettura tecnica, UX, schema dati | 4 | R2 | W7 | W10 | Yes | No |
| R4 | Sviluppo logica API Gateway e documentazione Swagger | 3 | R3 | W11 | W13 | Yes | Yes |
| R5 | Setup Cloud, Docker e pipeline CI/CD | 2 | R3 | W11 | W12 | No | No |
| R6 | Integrazione servizi mappe e sicurezza | 2 | R5 | W13 | W14 | No | No |
| R7 | DB Geospaziale e storage | 3 | R3, R5 | W13 | W15 | Yes | No |
| R8 | Backend Mappe e Segnalazioni | 6 | R4, R7 | W16 | W21 | Yes | No |
| R9 | Backend Messaggistica e Statistiche | 4 | R8 | W22 | W25 | No | No |
| R10 | Frontend Portale Cittadini | 6 | R4 | W14 | W19 | Yes | No |
| R11 | Frontend Console Admin/Operatori | 6 | R4 | W14 | W19 | No | No |
| R12 | Esecuzione piano di test | 4 | R9, R10 | W26 | W29 | Yes | Yes |
| R13 | Definizione privacy e Licenze Open Source | 2 | R2 | W26 | W27 | No | No |
| R14 | Monitoraggio, Log e Procedure Backup | 2 | R5, R12 | W30 | W31 | No | No |
| R15 | Finalizzazione manuali e guide utente | 2 | R12 | W30 | W31 | Yes | Yes |

## Critical path
```
R1 → R2 → R3 → R4 → R8 → R9 → R12 → R15
```

---
### Diagramma di Gantt
```
                                          M1   M2   M3   M4   M5   M6   M7   M8
                                           │    │    │    │    │    │    │    │
                                           1···5····10···15···20···25···30···32
                                           ────────────────────────────────────
R1  Pianificazione                         ██
R2  Analisi dei requisiti                    ████
R3  Architettura, UX e Dati                      ████
R4  API Gateway e Swagger                            ███
R5  Setup Cloud e CI/CD                              ██
R6  Servizi mappe e sicurezza                          ░░
R7  DB Geospaziale e storage                         ███
R10 Frontend Portale Cittadini                         ░░░░░░
R11 Frontend Console Operatori                         ░░░░░░
R8  Backend Mappe e Segnalazioni                         ██████
R9  Backend Messaggi e Stat.                                   ████
R12 Esecuzione piano di test                                       ████
R13 Privacy e Open Source                                          ░░
R14 Monitoraggio e Backup                                              ░░
R15 Manuali e Chiusura                                                 ██

                                           █ = percorso critico   ░ = non critica
```
### Immagine diagramma di Gantt
![immagine](../../data/img/gantt_defDef.png)
### Grafo delle dipendenze (percorso critico evidenziato)
```
┌─────── R5 [2w] █ ──────┐
                      │                        │
R1 ━━► R2 ━━► R3 ━━► ━┿━━► R4 ━━► R7 [3w] █ ━━►R8 [6w] █ ━━► R9 [4w] █ ──┐
              │       │                                                  │
              └─ R13 ─┘       ┌─ R6  [2w] ░ ─────────────────────────────┤
                              ├─ R10 [6w] ░ ─────────────────────────────┤
                              └─ R11 [6w] ░ ─────────────────────────────┤
                                                                         │
          R15 ◄━━ R14 ◄━━ R12 [4w] █ ◄━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━───┘
           ┃               ┃
        Finis           Testing
        
━━ percorso critico (slack = 0)    ── non critico (slack > 0)
```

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
| R1 | Gestione della privacy degli utenti (registrati e anonimi) | Sicurezza/Privacy | 3 | 5 | 15 | Alto | Crittografia dei dati e implementazione di permessi di visualizzazione (D9)|
| R2 | Sovraccarico del server | Tecnico | 3 | 5 | 15 | Alto | Stress test e analisi log di carico (I1, I3, I4)|
| R3 | Controllo delle segnalazioni degli utenti | Tecnico | 5 | 3 | 15 | Alto | Filtri automatici delle segnalizioni e possibilità per gli operatori di respingere la richiesta con motivazione (I4) |
| R4 | Segnalazioni in stato di attesa per tempi eccessivi | Tecnico | 4 | 3 | 12 | Alto | Sistema di notifiche automatiche per ogni cambio di stato e monitoraggio dei tempi medi di risoluzione tramite statistiche private (S1,S6, S7) |
| R5 | Vulnerabilità e data breach | Sicurezza/Privacy |  2 | 5 | 10 | Medio | Analisi del codice sorgente, test del software (I7, S4) |
| R6 | Accesso non autorizzato alle statistiche private | Sicurezza | 1 | 4 | 4 | Basso | Controllo degli accessi basato sui ruoli  e logging di ogni accesso alle dashboard amministrative (I7, S4) |
| R7 | Problemi di invio e ricezione notifiche | Tecnico | 3 | 4 | 12 | Alto | Utilizzo di servizi email professionali, monitoraggio dei log di invio delle notifiche e implementazione di notifiche in-app persistenti (S7)|
| R8 |Perdita dati|Tecnico|3|3|9|Medio| Previsti backup per il ripristino (I8)|
|R9|Bugs|Tecnico|4|4|16|Alto|Prevista fase di testing (D6)|
|R10|Requisiti non stabili| Requisiti | 3| 4 |12| Alto| MVP chiaro, roadmap definita (D1, D3)|
|R11|Costi cloud superiori alle attese| Organizzativo Economico| 3|4|12|Alto|Limiti di fatturazione, test (D1, I1)|
|R12| Team non ben assortito| Organizzativo |2|4|8|Medio|Definizione dettagliata dei ruoli (D1)|
|R13|Componenti sviluppati separatamente non sono integrabili| Operativo|3|5|15|Alto|Definizione chiara di infrastruttura e API (D4, S3)|
|R14|Personale non sufficientemente specializzato (Tempi di sviluppo più lunghi)|Organizzativo|2|4|8|Medio|Richiesto nuovo personale/formazione (D1) e proroga rilascio|
|R15|Librerie terze non più supportate | Esterno/Terze parti|1|5|5|Basso|Scelta di API a lunga stabilità, implementazione di meccanismi di caching dei tile. (OpenStreetMap) (D5, S5, I9)
|R16|Utenti con competenze digitali molto variabili | Esterno |4|2|8|Medio| Previsto più tempo per lo sviluppo di interfacce chiare e manuali utente (D8)
|R17|Bassa adozione degli utenti | Esterno |2|2|4|Basso| Manuali utente (D8, D3)
|R18|Comunicazione con lo stakeholder | Organizzativo |4|3|12|Alto| Aggiornamenti periodici con lo stakeholder e presentazione decisioni al team di sviluppo (D2)



### Note
*R3*: in questa sezione abbiamo voluto integrare la gestione del controllo delle segnalazioni degli utenti. La gestione spazia dal controllo dei contenuti condivisi dagli utenti (se essi sono consoni alle regole di utilizzo e rientrino nel numero massimo consentito), al controllo della divulgazione involontaria di dati sensibili nei messaggi, spam e infine all'affidabilità del prodotto al fine di aumentare la fiducia degli utenti nei confronti del Comune di Torino.

*R8*: in questa sezione abbiamo voluto incorporare tutti i rischi legati alla comunicazione. In particolare: all'invio della mail per la verifica dell'indirizzo email, alla gestione delle notifiche di aggiornamento dello stato della segnalazione e notifiche dovute al servizio di messaggistica diretta. 

*R16*: in questa sezione abbiamo incorporato tutti i rischi relativi all'uso delle librerie terze. In particolare prevediamo l'uso di OpenStreetMap, il quale ha librerie a lunga stablità, cioè che mantengono la retrocompatibilità. Inoltre prevediamo l'uso di meccanismi di caching dei tile per ovviare al possibile sovraccarico di richieste alle API con conseguente interruzione del servizio.

## Rischi Critici
I rischi più critici per il progetto sono il sovraccarico del sistema (R2), la gestione dei contenuti (R3), i tempi di risposta burocratici (R4), gravi bugs che potrebbero rendere impossibile l'utilizzo del software per gli utenti (R10) e componenti software impossibilitate a interagire tra loro (R14). Questi sono prioritari poiché colpiscono direttamente i principi di *Comunicazione* e *Supporto operativo* del progetto. Inoltre queste modifiche potrebbero avere un impatto sulla *timeline del progetto* e richiedere una revisione del design dell’applicazione.

## Impatto sul progetto
Le azioni di mitigazione influenzano la pianificazione in tre modi principali:
- per gestire il rischio R3, è necessario anticipare lo sviluppo del modulo destinato agli uffici comunali, effettuando test utente precoci per assicurarsi che il flusso di approvazione sia rapido e intuitivo;
- il rischio R2 impone di inserire nel diagramma di Gantt una fase dedicata di stress testing prima del rilascio pubblico, con un margine di tempo per ottimizzare le performance del database e della visualizzazione su mappa;
- la mitigazione del rischio R7 e R1,R5 richiede un investimento maggiore nella fase di progettazione architettonica iniziale, includendo sistemi di caching e protocolli di crittografia.

## Tabella dei rischi
![immagine](../../data/img/TabRischi.png)

