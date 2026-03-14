# 1) Stakeholders

| ID     | Stakeholder name | Description | Role | Main concerns |
|:-------|:-----------------|:------------|:-----|:--------------|
| STK-01 | Cittadino (Registrato)                | Inserisce e visualizza segnalazioni e interagisce con la mappa  | Utente     |  Usabilità, Accessibilità, Anonimato (tutela dell'identità), Trasparenza con gli apparati comunali |
| STK-02 | Personale Uffici Comunali                 |   Gestisce e revisiona le segnalazioni nuove e già accettate         | Utente Operativo    |  Completezza dei dati, Correttezza delle segnalazioni, Efficienza           |
| STK-03 | Amministratore di Sistema               |  Gestisce operazioni di configurazione, di analisi e manutenzione            |  Admin   |  Competenza tecnica e analitica, Sicurezza, Stabilità della piattaforma           |
| STK-04 | Comune di Torino               |  Commissiona e finanzia la piattaforma           | Committente     |   Trasparenza, Privacy, Carico di lavoro, Usabilità   
| STK-05 | Garante Protezione Dati personali   |   Garantisce il rispetto del trattamento dei dati personali e della privacy     |    Ente Esterno | Privacy, Conformità alle normative legislative, Sicurezza|
| STK-06| Pubblica Amministrazione             | Replica il software sviluppato       | (Potenziale)Usufruitore     |  Trasparenza nella documentazione, Disponibilità e Portabilità       |
| STK-07 | Comunità Open-source di Programmatori    |  Usufruiscono e contribuiscono allo sviluppo del codice             |Collaboratore     |  Trasparenza nella documentazione, Adesione alle normative e ai requisiti di progetto            |
| STK-08 | Amministratore Database    |  Gestisce il database e lo storage dei dati           |    Programmatore | Carico di lavoro, Costi, Integrità    |
| STK-09 | Visitatore     | Accede alle statische pubbliche senza autenticarsi           |    Utente | Accessibilità, Usabilità              |
| STK-10 | Associazioni per la tutela delle Disabilità    | Tutelano cittadini con disabilità o specifiche necessità.      |    Ente di Controllo | Accessibilità, Efficacia nella segnalazione       |
| STK-11 | Associazioni Ambientaliste   | Monitorano il rispetto e la tutela dell'ambiente   |    Ente di Controllo | Trasparenza sui dati relativi alle segnalazioni, Tempistiche di risoluzione delle segnalazioni   |


### Giustificazione e Priorità degli Stakeholder

La gerarchia degli stakeholder è stata definita analizzando l'impatto dei loro requisiti sulla riuscita del progetto e il loro potere di influenzare il design complessivo del sistema.

* **Cittadino e Personale Comunale (STK-01, STK-02) — [Priorità: ALTA]**: Attori principali del sistema. La loro esperienza determina il successo del progetto. 
* **Comune di Torino e Garante Privacy (STK-04, STK-05) — [Priorità: ALTA]**: Definiscono i vincoli legali e di progetto. Il mancato rispetto delle norme da essi imposte bloccherebbe il rilascio del software.
* **Associazioni di Tutela (STK-10, STK-11) — [Priorità: ALTA]**: Rendono essenziali i vincoli sull'accessibilità e sono fondamentali per la validazione sociale e l'inclusività del progetto.
* **Amministratori (STK-03, STK-08) — [Priorità: MEDIA/ALTA]**: Sono fondamentali per la continuità operativa e la consistenza dall'applicazione.
* **Community e Altre Pubbliche Amministrazioni (STK-06, STK-07) — [Priorità: MEDIA/BASSA]**: Favoriscono l'evoluzione e riuso del sistema e incentivano ad avere una buona documentazione.
* **Visitatore (STK-09) — [Priorità: BASSA]**: Utente occasionale che giustifica un’interfaccia pubblica semplice ed efficiente.


---

# 2) Context Diagram
![Participium](../../data/img/ContextDiagram.svg)

## Descrizione del Flusso e delle interazioni col Sistema
I Cittadini inviano segnalazioni (composte da coordinate geografiche, descrizioni testuali e foto) al sistema e ricevono in cambio aggiornamenti in tempo reale e risposte dirette dagli uffici comunali. I visitatori interagiscono con la piattaforma filtrando i dati della mappa pubblica e consultando le statistiche generali. Gli Uffici Comunali gestiscono il flusso operativo inserendo variazioni di stato e note tecniche sulle segnalazioni. Gli Amministratori eseguono un'analisi sulle statistiche urbane e definiscono la configurazione del portale.
Inoltre, il sistema scambia dati e token di sicurezza con il Servizio di Autenticazione per garantire accessi protetti, acquisisce le mappe e dati spaziali dal Servizio Mappe per la visualizzazione dei problemi segnalati, trasmette i file multimediali al Servizio di Archiviazione Cloud per una conservazione sicura ed efficiente, inoltra i contenuti di messaggi e avvisi verso il Servizio E-mail e il Servizio Notifiche.

---

# 3) Interfaces

| ID    | Interface | Actor       | Physical interface | Logical interface |
|:------|:----------|:------------|:-------------------|:------------------|
| **IF-01** | **Interfaccia Web Cittadino** | Cittadino | Dispositivo Mobile/PC + Internet (HTTPS-TLS) | **REST API / JSON**: Interfaccia Grafica per utente che permette l'invio e la visualizzazioni di segnalazioni(visualizzazione mappa, account, notifiche).
| **IF-02** | **Pannello Operativo Uffici** | Uffici Comunali | PC + Internet (HTTPS-TLS)  | **API**: Strumento di gestione interna per l'aggiornamento degli stati delle segnalazioni (revisione, intervento, gestione) e il coordinamento delle comunicazioni con i cittadini. |
| **IF-03** | **Console di Amministrazione** | Amministratore | PC + Internet (HTTPS-TLS)  | **API**: Pannello di controllo centrale per la configurazione delle logiche del sistema, la gestione dei permessi e la generazione di analisi dettagliate sui dati raccolti. |
| **IF-04** | **Interfaccia Web Visitatori** | Visitatore | Mobile/PC + Internet (HTTPS-TLS)  | **API (solo lettura)**: Sezione che espone mappe e statistiche, senza necessità di autenticazione. |
| **IF-05** | **Servizio Mappe Interattive** | Servizio Mappe (OpenStreetMap) | Rete Internet | **API**: Servizi cartografici per la visualizzazione della mappa cittadina e gestione dei servizi di localizzazione per trasformare le coordinate GPS in indirizzi civici. |
| **IF-06** | **Gateway Autenticazione (SPID/CIE)** | Servizio Autenticazione | Rete Internet | **Standard di Identità Digitale**: Gateway di sicurezza per l'autenticazione certificata degli utenti tramite SPID o Carta d'Identità Elettronica (verifica dell'identità, protezione del profilo). |
| **IF-07** | **Pannello Notifiche** | Servizio Notifiche | Internet (HTTPS) | **API**: Sistema dedicato all'invio di avvisi istantanei all'interno della piattaforma per informare l'utente su ogni aggiornamento rilevante. |
| **IF-08** | **Interfaccia E-mail** | Servizio E-mail | Internet (HTTPS) | **API**: Protocollo per l'invio di comunicazioni formali e messaggi  direttamente alla casella di posta elettronica, assicurando una consegna sicura dei contenuti. |
| **IF-09** | **API Archiviazione Cloud** | Servizio Archiviazione Cloud | Internet (HTTPS) | **REST API**: Servizio di archiviazione per la gestione delle foto (caricamento, visualizzazione). |
---


# 4) Personas

| ID     | Name | Role | Background / Context | Goals | Constraints | Devices / Usage setting | Accessibility / Additional needs |
|:-------|:-----|:-----|:---------------------|:------|:------------|:------------------------|:---------------------------------|
| PER-XX |      |      |                      |       |             |                         |                                  |

---

# 5) User Stories

| ID    | Persona/Role | User story (As a… I want… so that…) |
|:------|:-------------|:------------------------------------|
| US-XX |              |                                     |

---

# 6) Functional Requirements (FR)

| ID    | Requirement statement (The system shall…) | Priority | User story ID | Notes |
|:------|:------------------------------------------|:---------|:--------------|:------|
| FR-XX |                                           |          |               |       |


---

# 7) Non-Functional Requirements (NFR)

| ID     | Category | Requirement statement | Metric / Target | Verification                           | Priority | Notes |
|:-------|:---------|:----------------------|:----------------|:---------------------------------------|:---------|:------|
| NFR-XX |          |                       |                 |                                        |          |       |