
# 1) Use Case Diagram

Attach your use case diagram as an image under `../data/img/` and link it here:

![UCD Visitatore](../../data/img/UseCaseDiagram_Visitatori.svg)

Also, make sure to include the JSON source file downloaded from the UML Modeler used to draw the diagram in the `../data/` folder.

# 2) Use Case Narratives


| Use Case | Configurare l'Applicazione |
|:---|:---|
| ID | UC-23 |
| Scope | Piattaforma Participium |
| Level | Summary |
| Intention in Context | Permettere all'Amministratore di adattare la piattaforma alle specifiche esigenze operative e organizzative del Comune. |
| Primary actor | Amministratore|
| Supporting actors | - |
| Stakeholders' interests | Comune: interesse nell'adattare la piattaforma a specifiche necessità |
| Precondition | - |
| Minimum guarantees | Il sistema mantiene intatta la configurazione già esistente senza interruzioni del servizio, anche in caso di errore |
| Success guarantees | Le modifiche della configurazione (ruoli, categorie) vengono salvate e applicate. |
| Trigger | - |
| Main success scenario | 1. L'Amministratore chiede di configurare la piattaforma.<br>2. Il sistema risponde chiedendo l'area da gestire.<br>3. L'Amministratore seleziona l'area, applica le modifiche desiderate e le salva.<br>4. Il sistema aggiorna i parametri nel database e ne dà conferma visiva. |
| Extensions | 1a. L'Amministratore annulla.<br> &nbsp;&nbsp;&nbsp;&nbsp;1a.1 Il sistema segnala i campi obbligatori non compilati e &nbsp;&nbsp;&nbsp;&nbsp;impedisce il salvataggio.<br><br>3a. L'Amministratore inserisce dati errati o mancanti.<br> &nbsp;&nbsp;&nbsp;&nbsp;3a.1 Il sistema interrompe la procedura e il caso d'uso fallisce |

---
<br>
<br>

| Use Case | Gestione dei permessi |
|:---|:---|
| ID | UC-24 |
| Scope | Piattaforma Participium |
| Level | User Goal |
| Intention in Context | Gestire i permessi degli utenti per garantire che ognuno di essi acceda solo alle proprie funzioni di competenza. |
| Primary actor | Amministratore |
| Supporting actors | - |
| Stakeholders' interests | Operatore Comunale, Cittadino, Amministratore Database |
| Precondition | Aver eseguito l'accesso alla pagina di configurazione |
| Minimum guarantees | Viene mantenuta l'integrità dell'account utente |
| Success guarantees | Il ruolo dell'utente viene aggiornato correttamente e i relativi permessi cambiano in tempo reale. |
| Trigger | - |
| Main success scenario | 1. L'Amministratore ricerca l'utente tramite email o username nel pannello gestione utenti.<br>2. Il sistema visualizza i dettagli dell'utente selezionato.<br>3. L'Amministratore seleziona o deseleziona i permessi specifici e conferma la configurazione.<br>4. Il sistema aggiorna il profilo utente e invia un messaggio di conferma.  | 
| Extensions | 1a. L'Amministratore cerca un utente non presente <br>&nbsp;&nbsp;&nbsp;&nbsp;1a.1 Il sistema mostra un messaggio di errore e chiede di &nbsp;&nbsp;&nbsp;&nbsp;verificare i dati inseriti. <br><br>3a. L'Amministratore inserisce un ruolo già assegnato all'utente <br>&nbsp;&nbsp;&nbsp;&nbsp;3a.1 Il sistema non conferma l'operazione e avvisa di inserire &nbsp;&nbsp;&nbsp;&nbsp;un ruolo diverso|

---

<br>
<br>

| Use Case |  Gestire le Categorie di Segnalazione |
|:---|:---|
| ID | UC-25 |
| Scope | Piattaforma Participium|
| Level | User Goal |
| Intention in Context | Definire e aggiornare le tipologie di segnalazione per coprire più tipi di problemi |
| Primary actor | Amministratore |
| Supporting actors | - |
| Stakeholders' interests | Cittadini, Uffici Tecnici, Enti per Ambiente e per tutela delle Disabilità, Amministratore Database |
| Precondition | Aver eseguito l'accesso alla pagina di configurazione <br>Il Comune decide di monitorare una nuova tipologia di criticità urbana. |
| Minimum guarantees | Le categorie esistenti mantengono la loro integrità anche in caso di modifica. |
| Success guarantees | La nuova categoria (o la modifica) diventa immediatamente disponibile nel form di segnalazione pubblico. |
| Trigger | - |
| Main success scenario | 1. L'Amministratore accede alla lista delle categorie di segnalazione. <br>2. Il sistema mostra l'elenco delle categorie esistenti <br>3. L'Amministratore inserisce o modifica i dati della categoria e salva la configurazione .<br>4. Il sistema pubblica la categoria rendendola visibile agli utenti. |
| Extensions | 3a. L'Amministratore inserisce una categoria duplicata <br>&nbsp;&nbsp;&nbsp;&nbsp;3a.1 Il sistema impedisce il salvataggio  e avverte con un &nbsp;&nbsp;&nbsp;&nbsp;messaggio <br><br> 3b. L'Amministratore annulla l'operazione <br>&nbsp;&nbsp;&nbsp;&nbsp;3b.1 Il sistema non applica le modifiche e il caso d'uso &nbsp;&nbsp;&nbsp;&nbsp;termina con fallimento  |

---
<br>

| Use Case |  Visualizzare Statistiche Private |
|:---|:---|
| ID | UC-26 |
| Scope | Piattaforma Participium |
| Level | User Goal |
| Intention in Context | Accedere ad analisi avanzate sull'utilizzo della piattaforma e sull'efficienza degli interventi comunali. |
| Primary actor | Amministratore |
| Supporting actors | - |
| Stakeholders' interests |  Amministratore, Comune |
| Precondition | - |
| Minimum guarantees | I dati sono visualizzati in modalità sola lettura per garantire l'integrità del database. |
| Success guarantees | L'Amministratore visualizza grafici e tabelle sulle statistiche |
| Trigger | - |
| Main success scenario | 1. L'Amministratore accede alla dashboard delle statistiche private.<br>2. Il sistema aggrega i dati e genera le visualizzazioni grafiche (grafici, tabelle).<br>3. L'Amministratore applica filtri specifici (stato, tipologia, utente segnalante). <br>4. Il sistema mostra le statistiche in base al filtro e permette di approfondire singole metriche. |
| Extensions | 1a. L'Amministratore annulla l'operazione <br>&nbsp;&nbsp;&nbsp;&nbsp;1a.1 Il sistema non mostra le statistiche e il caso d'uso &nbsp;&nbsp;&nbsp;&nbsp;termina con un fallimento <br><br>3.a Nessun filtro selezionato <br>&nbsp;&nbsp;&nbsp;&nbsp;3a.1 Il caso d'uso termina |
---

<br>
<br>

| Use Case |  Registrare Operatore |
|:---|:---|
| ID | UC-27 |
| Scope | Piattaforma Participium |
| Level | User Goal |
| Intention in Context | Registrare nel sistema un nuovo Operatore Comunale |
| Primary actor | Amministratore |
| Supporting actors | - |
| Stakeholders' interests |  Uffici Comunali, Comune |
| Precondition | - |
| Minimum guarantees | Nessun nuovo operatore viene autorizzato e registrato|
| Success guarantees | Viene creato un nuovo account con i permessi specifici del ruolo di Operatore Comunale|
| Trigger | - |
| Main success scenario | 1. L'Amministratore accede alla pagina di creazione account.<br>2. Il sistema mostra la pagina di registrazione operatore <br>3. L'Amministratore inserisce le credenziali del nuovo Operatore e i permessi ad esso associati <br>4. Il sistema chiede conferma sui dati <br>5. L'Amministratore conferma i dati registrati<br>6. Il sistema salva le informazioni sul profilo e mostra un messaggio di conferma|
| Extensions | 3a. L'Amministratore annulla l'operazione <br>&nbsp;&nbsp;&nbsp;&nbsp;3a.1  Il caso d'uso termina con un fallimento <br><br>5.a L'Amministratore non conferma i dati inseriti <br>&nbsp;&nbsp;&nbsp;&nbsp;5a.1 Ilsistema mostra un messaggio di errore e il caso d'uso &nbsp;&nbsp;&nbsp;&nbsp;termina con fallimento |
---


# 3) Traceability Table

| UC ID | REQ ID |
| :---- | :----- |
| UC-23 | FR-21|
| UC-23 | FR-23|
| UC-24 | FR-21|
| UC-25 | FR-23 |
| UC-26 | FR-22  |
| UC-27 | FR-21|



