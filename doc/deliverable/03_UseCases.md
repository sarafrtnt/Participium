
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
| Use Case                |   Creazione Account                                                  |
|:------------------------|:----------------------------|
| ID                      |   UC-01                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un visitatore vuole creare un account cittadino per poter inviare segnalazioni e interagire con il comune.                          |
| Primary actor           |   Visitatore                       |
| Supporting actors       |   Servizio E-mail            |
| Stakeholders' interests |   Comune: avere cittadini registrati che possano segnalare problemi in città.                    |
| Precondition            |   -                          |
| Minimum guarantees      |   L'utente può continuare ad interagire con la piattaforma in qualità di visitatore.                         |
| Success guarantees      |   Viene creato un account cittadino per il visitatore.                          |
| Trigger                 |   -                          |
| Main success scenario | 1. Il visitatore naviga nella pagina di registrazione.<br>2. Il sistema mostra il modulo di registrazione richiedendo username, nome, cognome e indirizzo email.<br>3. Il visitatore compila tutti i campi richiesti e invia il modulo.<br>4. Il sistema convalida i dati (univocità di username ed email, completezza dei campi), crea un account e invia un'email di verifica.<br>5. Il visitatore apre l'email di verifica e clicca sul link di conferma.<br>6. Il sistema attiva l'account e notifica all'utente che la registrazione è completa. <br><br> Il caso d'uso termina con successo. |
| Extensions | 4a. Username già occupato:<br>&nbsp;&nbsp;&nbsp;&nbsp;4a.1. Il sistema informa il visitatore che lo username scelto non è disponibile.<br>&nbsp;&nbsp;&nbsp;&nbsp;4a.2. Il caso d'uso riprende dal punto 3.<br>4b. Indirizzo email già registrato:<br>&nbsp;&nbsp;&nbsp;&nbsp;4b.1. Il sistema informa il visitatore che l'indirizzo email è già associato a un account esistente.<br>&nbsp;&nbsp;&nbsp;&nbsp;4b.2. Il caso d'uso riprende dal punto 3.<br>4c. Campo obbligatorio lasciato vuoto:<br>&nbsp;&nbsp;&nbsp;&nbsp;4c.1. Il sistema evidenzia i campi mancanti e chiede al visitatore di completarli.<br>&nbsp;&nbsp;&nbsp;&nbsp;4c.2. Il caso d'uso riprende dal punto 3.<br>6a. Link di verifica non cliccato entro la finestra temporale consentita:<br>&nbsp;&nbsp;&nbsp;&nbsp;6a.1. Il sistema disattiva l'account in sospeso.<br>&nbsp;&nbsp;&nbsp;&nbsp;6a.2. Il caso d'uso termina con un fallimento. |

---
| Use Case                |    Login                                                  |
|:------------------------|:----------------------------|
| ID                      |   UC-02                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un utente registrato vuole autenticarsi per accedere alle funzioni del proprio profilo.                       |
| Primary actor           |   Visitatore  (utente non autenticato)                     |
| Supporting actors       |   -            |
| Stakeholders' interests |   Utente: accedere ai propri dati in sicurezza.<br>Comune: garantire che solo gli utenti autorizzati compiano azioni protette.Comune: avere cittadini registrati che possano segnalare problemi in città.                    |
| Precondition            |   L'utente possiede un account creato tramite UC-01 o creato dall'Amministratore.                          |
| Minimum guarantees      |   L'accesso viene negato se le credenziali sono errate; i dati restano protetti.     |
| Success guarantees      |   L'utente viene autenticato e reindirizzato alla dashboard corrispondente al suo ruolo.                        |
| Trigger                 |   -                          |
| Main success scenario | 1. L'utente chiede di loggarsi a Participium.<br>2. Il sistema mostra la pagina di login.<br>3. L'utente inserisce le proprie credenziali (username/email e password).<br>4. Il sistema convalida le credenziali consultando il database interno.<br>5. Il sistema controlla che l'account sia stato precedentemente verificato (tramite email).<br>6. Il sistema autorizza l'utente e carica il profilo corrispondente al suo ruolo.<br><br>Il caso d'uso termina con successo.|
| Extensions | 2a. L'utente annulla l'operazione:<br>&nbsp;&nbsp;&nbsp;&nbsp;2a.1. Il sistema interrompe la procedura di login e reindirizza alla home pubblica.<br>&nbsp;&nbsp;&nbsp;&nbsp;2a.2. Il caso d'uso termina con un fallimento.<br>4a. Credenziali errate o mancanti:<br>&nbsp;&nbsp;&nbsp;&nbsp;4a.1. Il sistema mostra un messaggio di errore (es. "Credenziali non valide").<br>&nbsp;&nbsp;&nbsp;&nbsp;4a.2. Il caso d'uso riprende dal punto 3.<br>5a. Account non ancora verificato:<br>&nbsp;&nbsp;&nbsp;&nbsp;5a.1. Il sistema informa l'utente che deve prima confermare l'email inviata in fase di registrazione.<br>&nbsp;&nbsp;&nbsp;&nbsp;5a.2. Il caso d'uso termina con un fallimento.|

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
| Use Case                |   Gestione Preferenze                                                  |
|:------------------------|:----------------------------|
| ID                      |   UC-03                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un cittadino vuole cambiare le proprie preferenze di notifica e la propria immagine del profilo. |
| Primary actor           |   Cittadino Registrato                       |
| Supporting actors       |   Servizio Archiviazione Cloud           |
| Stakeholders' interests |   -                    |
| Precondition            |   Il cittadino ha un account ed è autenticato nel sistema.                         |
| Minimum guarantees      |   Le informazioni personali del cittadino non vengono modificate.                         |
| Success guarantees      |   Le preferenze di notifica vengono modificate e l'immagine del profilo viene aggiornata.      |
| Trigger                 |   -                          |
| Main Success Scenario | 1. Il cittadino naviga alla propria pagina personale.<br>2. Il sistema mostra le informazioni del cittadino.<br>3. Il cittadino cambia le preferenze di notifica (attiva/disattiva email).<br>4. Il sistema salva le preferenze e chiede se aggiornare l'immagine del profilo.<br>5. Il cittadino carica una nuova immagine.<br>6. Il sistema invia l'immagine al Cloud Storage, convalida il caricamento e aggiorna il profilo.<br><br>Il caso d'uso termina con successo. |
| Extensions | 5a. Immagine del profilo non caricata:<br>&nbsp;&nbsp;&nbsp;&nbsp;5a.1. Il cittadino sceglie di non caricare una nuova immagine del profilo.<br>&nbsp;&nbsp;&nbsp;&nbsp;5a.2. Il caso d'uso termina con successo.<br>6a. Formato immagine errato:<br>&nbsp;&nbsp;&nbsp;&nbsp;6a.1. Il sistema informa il cittadino che l'immagine caricata è in un formato non valido.<br>&nbsp;&nbsp;&nbsp;&nbsp;6a.2. Il caso d'uso riprende dal punto 5.<br>6b. Errore di comunicazione con il Cloud Storage:<br>&nbsp;&nbsp;&nbsp;&nbsp;6b.1. Il sistema informa l'utente che non è stato possibile salvare l'immagine per un errore tecnico del fornitore di archiviazione.<br>&nbsp;&nbsp;&nbsp;&nbsp;6b.2. Il caso d'uso termina con un fallimento. |

---

| Use Case                |   Creazione Segnalazione                                                  |
|:------------------------|:----------------------------|
| ID                      |   UC-04                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un cittadino vuole segnalare un problema urbano geolocalizzato fornendo tutte le informazioni rilevanti. |
| Primary actor           |   Cittadino Registrato                       |
| Supporting actors       |   OpenStreetMap, Servizio Archiviazione Cloud            |
| Stakeholders' interests |   Comune e Personale Comunale: ricevere segnalazioni corrette per poter intervenire.                   |
| Precondition            |   Il cittadino ha un account ed è autenticato nel sistema.                         |
| Minimum guarantees      |   Le segnalazioni esistenti non vengono modificate.                         |
| Success guarantees      |   Una nuova segnalazione viene aggiunta all'applicazione.      |
| Trigger                 |   -                          |
| Main Success Scenario | 1. Il cittadino naviga alla pagina di invio segnalazione.<br>2. Il sistema invia una richiesta ad OpenStreetMap per la mappa interattiva della città di Torino.<br>3. OpenStreetMap risponde alla richiesta inviando le informazioni della mappa.<br>4. Il sistema mostra la mappa interattiva.<br>5. Il cittadino seleziona la posizione corrispondente alla locazione del problema sulla mappa.<br>6. Il sistema registra le coordinate geografiche (latitudine e longitudine).<br>7. Il cittadino inserisce titolo, descrizione testuale e seleziona una categoria dalla lista predefinita.<br>8. Il sistema convalida le info e chiede al cittadino di allegare almeno una foto.<br>9. Il cittadino allega una o più foto  (fino a tre).<br>10. Il sistema carica le foto sul Cloud Storage ,convalida l'avvenuto salvataggio e chiede al cittadino se vuole contrassegnare la segnalazione come anonima.<br>11. Il cittadino sceglie l'anonimato e invia.<br>12. Il sistema crea una nuova segnalazione in stato "Pending Approval" e mostra la conferma al cittadino.<br><br>Il caso d'uso termina con successo.
| Extensions | 6a. Titolo o descrizione lasciati vuoti:<br>&nbsp;&nbsp;&nbsp;&nbsp;6a.1. Il sistema evidenzia i campi vuoti e chiede al cittadino di completarli.<br>&nbsp;&nbsp;&nbsp;&nbsp;6a.2. Il caso d'uso riprende dal punto 5.<br>8a. Più di tre foto allegate:<br>&nbsp;&nbsp;&nbsp;&nbsp;8a.1. Il sistema informa il cittadino che è consentito un massimo di tre foto.<br>&nbsp;&nbsp;&nbsp;&nbsp;8a.2. Il caso d'uso riprende dal punto 7.<br>8b. Almeno una foto allegata non è valida:<br>&nbsp;&nbsp;&nbsp;&nbsp;8b.1. Il sistema informa il cittadino che almeno una delle foto caricate è in un formato non valido e chiede di caricare file nei formati supportati.<br>&nbsp;&nbsp;&nbsp;&nbsp;8b.2. Il caso d'uso riprende dal punto 7.<br>10a. Errore caricamento Cloud Storage:<br>&nbsp;&nbsp;&nbsp;&nbsp;10a.1. Il sistema informa che il caricamento delle foto è fallito a causa di un errore del servizio esterno.<br>&nbsp;&nbsp;&nbsp;&nbsp;10a.2. Il caso d'uso riprende dal punto 9. |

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
| Use Case                |   Esplora Segnalazioni su Mappa                      |
|:------------------------|:----------------------------|
| ID                      |   UC-05                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un visitatore vuole esplorare visivamente le segnalazioni pubblicate sulla mappa della città. |
| Primary actor           |   Visitatore                       |
| Supporting actors       |   OpenStreetMap           |
| Stakeholders' interests |   Comune: assicurarsi che i cittadini siano informati sui problemi urbani.                   |
| Precondition            |   Esiste almeno una segnalazione nel sistema.    |
| Minimum guarantees      |   Le segnalazioni esistenti non vengono modificate. |
| Success guarantees      |   Le segnalazioni esistenti vengono visualizzate sulla mappa.      |
| Trigger                 |   -                          |
| Main Success Scenario | 1. Il visitatore chiede di vedere le segnalazioni sulla mappa.<br>2. Il sistema richiede la mappa a OpenStreetMap.<br>3. OpenStreetMap invia i dati della mappa.<br>4. Il sistema visualizza la mappa di Torino con i marcatori geolocalizzati delle segnalazioni. |
| Extensions | 3a. OpenStreetMap risponde con un errore:<br>&nbsp;&nbsp;&nbsp;&nbsp;3a.1. Il sistema informa il visitatore che il servizio mappe non è al momento disponibile.<br>&nbsp;&nbsp;&nbsp;&nbsp;3a.2. Il caso d'uso termina con un fallimento. |

---

| Use Case                |   Visualizza Elenco Segnalazioni                     |
|:------------------------|:----------------------------|
| ID                      |   UC-06                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un visitatore vuole trovare specifiche segnalazioni tramite un formato tabellare. |
| Primary actor           |   Visitatore                       |
| Supporting actors       |   -           |
| Stakeholders' interests |   Comune: informare i cittadini sui problemi della città.                  |
| Precondition            |   Esiste almeno una segnalazione nel sistema.    |
| Minimum guarantees      |   Le segnalazioni esistenti non vengono modificate. |
| Success guarantees      |   L'elenco delle segnalazioni viene mostrato al visitatore.   |
| Trigger                 |   -                          |
| Main Success Scenario | 1. Il visitatore chiede di vedere la tabella pubblica delle segnalazioni.<br>2. Il sistema mostra l'elenco ordinato per data decrescente.<br>3. Il visitatore applica uno o più filtri (categoria, stato, e/o periodo di tempo).<br>4. Il sistema aggiorna la lista mostrando solo i risultati corrispondenti ai criteri dri ricerca scelti.
| Extensions | 3a. Il visitatore non seleziona alcuna opzione di filtraggio:<br>&nbsp;&nbsp;&nbsp;&nbsp;3a.1. Il caso d'uso termina con successo.<br>3b. Il visitatore chiede di scaricare l'elenco delle segnalazioni:<br>&nbsp;&nbsp;&nbsp;&nbsp;3b.1. Si avvia il caso d'uso **UC-07** (Esporta CSV).<br>4a. Nessuna segnalazione corrisponde ai filtri selezionati:<br>&nbsp;&nbsp;&nbsp;&nbsp;4a.1. Il sistema visualizza un elenco vuoto e informa il visitatore che nessuna segnalazione corrisponde ai criteri.<br>&nbsp;&nbsp;&nbsp;&nbsp;4a.2. Il caso d'uso riprende dal punto 3.<br>4b. Il visitatore chiede di scaricare l'elenco:<br>&nbsp;&nbsp;&nbsp;&nbsp;4b.1. Si avvia il caso d'uso **UC-07** (Esporta CSV). |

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

| Use Case                |   Esporta CSV                    |
|:------------------------|:----------------------------|
| ID                      |   UC-07                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un visitatore vuole esportare l'elenco delle segnalazioni dopo averle visualizzate in tabella.|
| Primary actor           |   Visitatore                       |
| Supporting actors       |   -           |
| Stakeholders' interests |   Cittadino registrato: interesse nell'analisi offline e condivisione.<br>Comune: trasparenza nei confronti degli utenti.         |
| Precondition            |   Il visitatore ha completato UC-05.   |
| Minimum guarantees      |   Le segnalazioni esistenti non vengono modificate. |
| Success guarantees      |   Un file CSV con le informazioni delle segnalazioni viene scaricato.   |
| Trigger                 |   -                          |
| Main Success Scenario| 1. Il visitatore sceglie di scaricare il file CSV della tabella corrente delle segnalazioni.<br>2. Il sistema genera e scarica il file CSV. |
| Extensions | 2a. Il download del file fallisce:<br>&nbsp;&nbsp;&nbsp;&nbsp;2a.1. Il sistema informa il visitatore che si è verificato un errore durante la generazione o il download del file.<br>&nbsp;&nbsp;&nbsp;&nbsp;2a.2. Il caso d'uso termina con un fallimento. |

---

| Use Case                |   Visualizza Dettagli Segnalazione                 |
|:------------------------|:----------------------------|
| ID                      |   UC-08                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un visitatore vuole vedere i dettagli completi di una specifica segnalazione. |
| Primary actor           |   Visitatore                       |
| Supporting actors       |   -           |
| Stakeholders' interests |   Comune: assicurarsi che i cittadini siano informati sui dettagli dei problemi.        |
| Precondition            |   Il visitatore ha completato UC-05 o UC-06.  |
| Minimum guarantees      |   I dettagli della segnalazione non vengono modificati. |
| Success guarantees      |   I dettagli della segnalazione vengono mostrati al visitatore.   |
| Trigger                 |   -                          |
| Main Success Scenario | 1. Il visitatore seleziona una segnalazione dalla mappa o dalla tabella.<br>2. Il sistema chiede conferma per visualizzare i dettagli.<br>3. Il visitatore conferma.<br>4. Il sistema mostra la pagina di dettaglio completa.<br><br>Il caso d'uso termina con successo.|
| Extensions | 3a. Il visitatore annulla l'operazione:<br>&nbsp;&nbsp;&nbsp;&nbsp;3a.1. Il sistema riporta l'interfaccia alla visualizzazione precedente (mappa o tabella).<br>&nbsp;&nbsp;&nbsp;&nbsp;3a.2. Il caso d'uso termina con un fallimento. |

---

| Use Case                |   Segui Aggiornamenti Segnalazione                 |
|:------------------------|:----------------------------|
| ID                      |   UC-09                        |
| Scope                   |   Piattaforma Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un cittadino vuole ricevere aggiornamenti su un problema che non ha segnalato personalmente. |
| Primary actor           |   Cittadino Registrato                       |
| Supporting actors       |  Servizio E-mail            |
| Stakeholders' interests |   Comune: informare i cittadini sullo stato delle segnalazioni altrui.       |
| Precondition            |   Il cittadino è autenticato e sta visualizzando i dettagli di una segnalazione (UC-08).|
| Minimum guarantees      |   Lo stato della segnalazione e i dati del segnalatore originale non vengono alterati.|
| Success guarantees      |   Il sistema aggiunge il cittadino alla lista dei follower per quella specifica segnalazione. |
| Trigger                 |   -                          |
| Main Success Scenario | <br>1. Il cittadino chiede di seguire gli aggiornamenti della segnalazione attualmente visualizzata.<br>2. Il sistema mostra un messaggio di conferma e attiva le notifiche in piattaforma per l'utente.<br><br>Il caso d'uso termina con successo.
| Extensions |1a. Il visitatore annulla l'operazione:<br>&nbsp;&nbsp;&nbsp;&nbsp;1a.1. Il sistema chiude la finestra di conferma senza apportare modifiche.<br>&nbsp;&nbsp;&nbsp;&nbsp;1a.2. Il caso d'uso termina con un fallimento.<br>2a. Invio email opzionale fallito:<br>&nbsp;&nbsp;&nbsp;&nbsp;2a.1. Il sistema garantisce comunque la notifica in piattaforma ma segnala un errore nell'invio della mail di cortesia.<br>&nbsp;&nbsp;&nbsp;&nbsp;2a.2. Il caso d'uso termina con successo.

---

| Use Case                |   Visualizza Aggiornamenti Segnalazione                 |
|:------------------------|:----------------------------|
| ID                      |   UC-10                       |
| Scope                   |   Applicazione Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un cittadino vuole vedere i cambiamenti in una segnalazione che ha inviato o che sta seguendo. |
| Primary actor           |   Cittadino Registrato                       |
| Supporting actors       |   Servizio E-mail           |
| Stakeholders' interests |   Comune: informare i cittadini sui cambiamenti dei problemi urbani.      |
| Precondition            |   Il cittadino ha inviato la segnalazione o ha scelto di seguirlaIl cittadino ha inviato la segnalazione o ha scelto di seguirla (UC-04 o UC-09).  |
| Minimum guarantees      |   - |
| Success guarantees      | Il cittadino visualizza lo stato aggiornato della segnalazione. |
| Trigger                 | Una notifica viene generata dal sistema a seguito di un aggiornamento di stato (UC-num ???).   |
| Main Success Scenario | 1. Il sistema richiede al servizio email di inviare un avviso automatico al cittadino.<br>2. Il servizio email conferma l'invio.<br>3. Il sistema crea una notifica sulla piattaforma relativa all'aggiornamento dello stato.<br>4. Il cittadino apre la notifica/e-mail.<br>5. Il sistema reindirizza il cittadino alla pagina della segnalazione aggiornata.<br><br>Il caso d'uso termina con successo.
| Extensions | 1a. le notifiche e-mail non sono abilitate:<br>&nbsp;&nbsp;&nbsp;&nbsp;1a.1. Il sistema non interagisce con il servizio e-mail.<br>&nbsp;&nbsp;&nbsp;&nbsp;1a.2. Il caso d'uso salta direttamente allo step 3.<br>2a. Il servizio email non risponde (timeout o errore):<br>&nbsp;&nbsp;&nbsp;&nbsp;2a.1. Il sistema registra l'errore internamente.<br>&nbsp;&nbsp;&nbsp;&nbsp;2a.2. Il caso d'uso riprende dal punto 3.

---


| Use Case                |   Rispondi a Operatore Comunale              | 
|:------------------------|:----------------------------|
| ID                      |   UC-11                       |
| Scope                   |   Applicazione Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un cittadino vuole rispondere a un operatore comunale in merito a una sua segnalazione. |
| Primary actor           |   Cittadino Registrato                       |
| Supporting actors       |   -           |
| Stakeholders' interests |   Operatore: ricevere chiarimenti<br></br> Comune: risolvere i problemi segnalati.   |
| Precondition            |   L'operatore ha completato UC-num???? inviando un messaggio.  |
| Minimum guarantees      |   La segnalazione non viene modificata. |
| Success guarantees      |   La risposta del cittadino viene registrata e inviata all'operatore.  |
| Trigger                 |   Notifica di messaggio ricevuto da un operatore.                        |
| Main Success Scenario | 1. Il sistema crea una notifica in piattaforma con il messaggio inviato dall'operatore comunale.<br>2. Il cittadino apre la notifica.<br>3. Il sistema mostra l'interfaccia di chat.<br>4. Il cittadino inserisce la risposta e invia.<br>5. Il sistema registra la risposta e notifica l'operatore.
| Extensions | 5a. Risposta vuota:<br>&nbsp;&nbsp;&nbsp;&nbsp;5a.1. Il sistema mostra un messaggio di errore e chiede al cittadino di inserire il contenuto.<br>&nbsp;&nbsp;&nbsp;&nbsp;5a.2. Il caso d'uso riprende dal punto 4.
  
---

| Use Case                |   Visualizza Statistiche Pubbliche            | 
|:------------------------|:----------------------------|
| ID                      |   UC-12                       |
| Scope                   |   Applicazione Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un visitatore vuole vedere le statistiche pubbliche sulle segnalazioni. |
| Primary actor           |   Visitatore                       |
| Supporting actors       |   -           |
| Stakeholders' interests |   Comune: informare i cittadini sull'andamento generale dei problemi urbani.   |
| Precondition            |   -  |
| Minimum guarantees      |   Le segnalazioni esistenti non vengono modificate. |
| Success guarantees      |   Le statistiche vengono mostrate al visitatore.  |
| Trigger                 |   -     |
| Main Success Scenario | 1. Il visitatore chiede di vedere le statistiche pubbliche.<br>2. Il sistema recupera i dati e mostra opzioni di filtro/aggregazione.<br>3. Il visitatore filtra per categoria o aggrega per periodo temporale.<br>4. Il sistema mostra le statistiche filtrate e aggregate.
| Extensions |3a. Nessuna opzione di filtraggio o aggregazione selezionata:<br>&nbsp;&nbsp;&nbsp;&nbsp;3a.1. Il caso d'uso termina con successo.<br>4a. Nessuna statistica disponibile per l'opzione di filtraggio selezionata:<br>&nbsp;&nbsp;&nbsp;&nbsp;4a.1. Il sistema visualizza un messaggio indicando che non sono disponibili statistiche e chiede al visitatore di scegliere un'altra opzione.<br>&nbsp;&nbsp;&nbsp;&nbsp;4a.2. Il caso d'uso riprende dal punto 3. |

---

| Use Case                | Ricezione notifiche |
|:------------------------|:----------------------------|
| ID                      |UC-13                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |Ricevere le notifiche per ogni cambiamento di stato su una segnalazione effettuata o scelta di seguire|
| Primary actor           |Cittadino          |
| Supporting actors       |Operatore Comunale                |
| Stakeholders' interests |Cittadini: Conoscenza aggiornamenti sulle segnalazioni |
| Precondition            |Sono presenti delle segnalazioni con aggiornamenti |
| Minimum guarantees      |Nessuna segnalazione viene modificata     |
| Success guarantees      |Il cittadino riceve le notifiche      |
| Trigger                 |L'operatore comunale cambia di stato a una segnalazione |
| Main success scenario   |<ol> <li> Il sistema identifica i cittadini interessati (segnalante e follower) e invia le notifiche in-app e/o email </li> <li> Il cittadino riceve la notifica e la apre </li> <li> Il sistema reindirizza il cittadino sulla pagina di dettaglio della segnalazione </li> </ol>                             |
| Extensions              | 1a. Preferenze notifiche disattivate <br> 1a.1 Il sistema invia la notifica solo sui canali attivi <br> 1a.2 Il caso d’uso continua   |


Requisiti:

FR-10
FR-13

<br>


| Use Case                | Visualizzare nuove segnalazioni|
|:------------------------|:----------------------------|
| ID                      |UC-14                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |Consultare le segnalazioni inviate dai cittadini|
| Primary actor           |Operatore comunale           |
| Supporting actors       |-                            |
| Stakeholders' interests |Comune: visualizzazione pagina di dettaglio per ogni segnalazione che mostri foto, posizione, stato corrente e storico degli aggiornamenti [FR-07], <br> Cittadini: segnalazioni visibili agli operatori                       |
| Precondition            |Sono presenti delle nuove segnalazioni |
| Minimum guarantees      |Nessuna segnalazione viene modificata                             |
| Success guarantees      |L’operatore visualizza l’elenco delle segnalazioni                             |
| Trigger                 |- |
| Main success scenario   |<ol><li>L'operatore accede alla sezione "Nuove segnalazioni" </li> <li> Il sistema genera l’elenco delle nuove segnalazioni </li><li> L’operatore accede alla lista e seleziona una segnalazione</li><li>Il sistema mostra il dettaglio</li></ol>                             |
| Extensions              | 2a. Errore nel caricamento dati <br>  2a.1 il sistema mostra un messaggio di errore e consente di riprovare <br> <br> 3a. Nessuna segnalazione disponibile <br>  3a.1 l'operatore visualizza la lista vuota <br> 3a.2 l'opeazione termina   |

Assolve:
FR-05 (visualizzazione segnalazioni)
FR-07 (pagina di dettaglio)

N.B. D'ora in avanti (sostituire con gli ID dei casi) si assume sempre la precondition: l'operatore è autenticato.

| Use Case                |Aggiornamento Stato          |
|:------------------------|:----------------------------|
| ID                      |UC-15                        |
| Scope                   |Participium                  |
| Level                   |Summary                      |
| Intention in Context    |Cambio stato di una segnalazione e conseguente invio ai cittadini interessati. |
| Primary actor           |Operatore comunale           |
| Supporting actors       |Sistema di invio E-mail                            |
| Stakeholders' interests |Comune: Corretta gestione delle segnalazioni <br> Cittadino: Ricezione notifica aggiornamento stato|
| Precondition            |L'operatore ha selezionato una segnalazione esistente |
| Minimum guarantees      |La segnalazione rimane nel sistema    |
| Success guarantees      |La segnalazione passa allo stato designato         |
| Trigger                 | - |
| Main success scenario   | <ol><li> L’operatore apre la segnalazione da aggiornare </li><li> Il sistema mostra dettagli e allegati </li><li> L’operatore seleziona il nuovo stato da assegnare </li> <li> Il sistema imposta il nuovo stato e notifica il cittadino e i follower </li>    |
| Extensions              |3a. Stato uguale a quello corrente <br> 3a.1 il sistema notifica errore e annulla l'operazione senza apportare modifiche <br> <br> 4a. Errore aggiornamento stato <br> 4a.1 operazione fallisce, stato non cambia|

FR-09 (gestione stati)
FR-10 (notifiche)

| Use Case                |Assegnazione segnalazione ad ufficio di competenza                              |
|:------------------------|:----------------------------|
| ID                      |UC-16                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |Cambio stato di una segnalazione in "Assigned"                 |
| Primary actor           |Operatore comunale           |
| Supporting actors       |Uffici Tecnici          |
| Stakeholders' interests |Comune: Comunicazione agli uffici tecnici comunali competenti per l'intervento[FR-17] e coda di moderazione per approvare  segnalazioni [FR-15]     |
| Precondition            |Presenza di una segnalazione in Pending Approval/Suspended tra la lista di segnalazioni       |
| Minimum guarantees      |La segnalazione rimane nel sistema    |
| Success guarantees      |La segnalazione passa allo stato Assigned         |
| Trigger                 |  -                           |
| Main success scenario   | <ol><li> L’operatore apre la segnalazione </li><li> Il sistema mostra dettagli e allegati </li><li> L’operatore analizza il contenuto e decide l’uffico a cui assegnare la segnalazione </li> <li> Il sistema imposta il nuovo stato in "Assigned" e rende pubblica la segnalazione </li>    |
| Extensions              | 3a. Informazioni insufficienti <br> 3a.1 l’operatore annulla l’operazione <br> <br> 3b. Ufficio non selezionato <br> 3b.1 il sistema mostra errore e richiede una selezione valida <br>  <br> 4a. Assegnazione stato errato <br> 4a.1 il sistema notifica il fallimento e mantiene lo stato precedente|

<br>

FR-09 (stati)
FR-17 (assegnazione uffici)
FR-10 (notifiche)
FR-15 (coda moderazione)


<br>

| Use Case                |Rifiutare segnalazione       |
|:------------------------|:----------------------------|
| ID                      |UC-17                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |Impostare una segnalazione come "Rejected"   |
| Primary actor           |Operatore comunale           |
| Supporting actors       |-                             |
| Stakeholders' interests |Comune: rifiuto di segnalazioni false o con presenza di immagini non conformi alla privacy, coda di moderazione per respingere segnalazioni [FR-15]                           |
| Precondition            |Presenza di una segnalazione in Pending Approval o Suspended tra la lista di segnalazioni.                             |
| Minimum guarantees      |Motivazione obbligatoria             |
| Success guarantees      |Segnalazione respinta con motivazione   |
| Trigger                 | -                            |
| Main success scenario   | <ol><li> L’operatore apre la segnalazione </li><li> Il sistema mostra dettagli e allegati </li><li> L’operatore seleziona "Rejected" e inserisce motivazione </li><li> Il sistema aggiorna stato </li>                           |
| Extensions              | 3a. Motivazione mancante <br> 3a.1 il sistema segnala l'errore, notifica l'operatore e richiede di annullare l'operazione o inserire la motivazione. <br> <br> 4a. Assegnazione stato errato <br> 4a.1 il sistema notifica il fallimento e mantiene lo stato precedente |

FR-09 (stato)
FR-16 (motivazione obbligatoria)
FR-10 (notifiche)
FR-15 (moderazione)

<br>

| Use Case                | Concludere segnalazione     |
|:------------------------|:----------------------------|
| ID                      |UC-18                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |Concludere una segnalazione risolta correttamente |
| Primary actor           |Operatore comunale           |
| Supporting actors       |Uffici Tecnici        |
| Stakeholders' interests |Cittadini: notifica che il problema è risolto   |
| Precondition            |Comunicazione dagli uffici che la risoluzione del problema è terminata |
| Minimum guarantees      |La segnalazione rimane nel sistema         |
| Success guarantees      |Segnalazione passa a stato "Resolved" |
| Trigger                 | -                           |
| Main success scenario   | <ol><li> L’operatore apre la segnalazione </li><li> Il sistema mostra dettagli e allegati </li><li> L’operatore seleziona "Resolved" e conferma l'operazione </li><li> Il sistema aggiorna stato. </li>        |
| Extensions              | 3a. Segnalazione non ancora in lavorazione <br> 3a.1 il sistema impedisce la chiusura <br> <br> 4a. Assegnazione stato errato <br> 4a.1 il sistema notifica il fallimento e mantiene lo stato precedente  |



FR-09 (stato Resolved)
FR-10 (notifiche)

<br>

| Use Case                |Sospedere segnalazione  |
|:------------------------|:----------------------------|
| ID                      |UC-19                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |La segnalazione passa allo stato Sospesa fino a ulteriori sviluppi |
| Primary actor           |Operatore comunale           |
| Supporting actors       | -                           |
| Stakeholders' interests |Comune: Rapporto sulle segnalazioni completo, una coda di moderazione per richiedere modifiche alle segnalazioni [FR-15]  |
| Precondition            |Segnalazione non chiara o sospesa internamente |
| Minimum guarantees      |Segnalazione non eliminata                     |
| Success guarantees      |Cambiamento stato            |
| Trigger                 |-                            |
| Main success scenario   |<ol><li> L’operatore apre la segnalazione </li><li> Il sistema mostra dettagli e allegati </li><li> L’operatore seleziona "Suspended" </li><li> Il sistema aggiorna lo stato      |
| Extensions              |4a. Assegnazione stato errato <br> 4a.1 il sistema notifica il fallimento e mantiene lo stato precedente|


FR-09 (stato Suspended)
FR-10 (notifiche)
FR-15 (moderazione / revisione)
<br>


| Use Case                |Messaggiare con il cittadino |
|:------------------------|:----------------------------|
| ID                      |UC-20                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |Comunicare con il cittadino per chiarimenti o aggiornamenti |
| Primary actor           |Operatore comunale           |
| Supporting actors       | -                           |
| Stakeholders' interests |Comune: Comunicazione tracciata, <br> Cittadino: trasparenza.                            |
| Precondition            |Segnalazione esistente       |
| Minimum guarantees      |La segnalazione non viene modificata            |
| Success guarantees      |Messaggio inviato |
| Trigger                 | -                           |
| Main success scenario   |<ol><li> L'operatore richiede di visualizzare una segnalazione. </li><li> Il sistema mostra le informazioni relative alla segnalazione </li><li> L'operatore richiede di contattare il cittadino che ha effettuato la segnalazione </li><li> Il sistema apre la chat con il cittadino</li><li>L'operatore inserisce il contenuto del messaggio e ne richiede l'invio</li><li>Il sistema convalida il contenuto del messaggio e invia una notifica al cittadino. </li>     |
| Extensions              |6a. Contenuto del messaggio vuoto <br> 6a.1. Il sistema visualizza un messaggio di errore e chiede all'operatore di inserire il contenuto. <br> 6a.2. Il caso d'uso riprende dal punto 5 |



UC-07 - FR-11
UC-07 - FR-10
<br>

| Use Case                | Visualizzare storico segnalazioni|
|:------------------------|:----------------------------|
| ID                      |UC-21                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |Consultare i vari dettagli e aggiornamenti (storico) di segnalazioni |
| Primary actor           |Operatore comunale           |
| Supporting actors       |                             |
| Stakeholders' interests |Comune: visualizzazione pagina di dettaglio per ogni segnalazione che mostri foto, posizione, stato corrente e storico degli aggiornamenti [FR-07]                   |
| Precondition            |                             |
| Minimum guarantees      |Nessuna segnalazione viene modificata    |
| Success guarantees      |L’operatore visualizza l’elenco degli aggiornamenti delle segnalazioni.     |
| Trigger                 |- |
| Main success scenario   |<ol><li> Il sistema carica gli aggiornamenti della segnalazione </li></ol>                             |
| Extensions              |1a. Nessuno storico disponibile <br> 1a.1 il sistema mostra errore <br> <br> 1b. Errore caricamento storico <br> 1b.1 il sistema mostra errore |

FR-07 (pagina storico)

<br>

| Use Case                | Ricerca segnalazioni|
|:------------------------|:----------------------------|
| ID                      |UC-22                        |
| Scope                   |Participium                  |
| Level                   |User goal                    |
| Intention in Context    |Possibilità di ricercare una segnalazione in base a vari filtri|
| Primary actor           |Operatore comunale           |
| Supporting actors       |-              |
| Stakeholders' interests |Comune: visualizzazione di segnalazioni su mappa e per filtri.         |
| Precondition            |-                             |
| Minimum guarantees      |L’operatore visualizza una lista |
| Success guarantees      |L’operatore visualizza l’elenco delle segnalazioni di interesse|
| Trigger                 |- |
| Main success scenario   |<ol><li>L'operatore clicca sulla barra di ricerca.</li> <li> Il sistema carica la lista di segnalazioni disponibili </li> <li> L'operatore inserisce i campi di ricerca e eventuali filtri</li> <li>il sistema mostra le segnalazioni corrispondenti</li> </ol>  |
| Extensions              | 2a. Campo ricerca vuoto <br> 2a.1 il sistema mostra tutte le segnalazioni <br> <br> 3a. Nessuna segnalazione disponibile per i filtri selezionato <br> 3a.1 l'operatore visualizza la mappa/lista vuota.   |

FR-06 (filtri)
FR-05 (visualizzazione)
FR-04 (mappa OpenStreetMap)


# 3) Traceability Table

Requistit operatore comunale
| UC ID | REQ ID |
| :---- | :----- |
| UC-23 | FR-21|
| UC-23 | FR-23|
| UC-24 | FR-21|
| UC-25 | FR-23 |
| UC-26 | FR-22  |
| UC-27 | FR-21|



| UC-13 | FR-10  |
| UC-13 | FR-13  |
| UC-14 | FR-05  |
| UC-14 | FR-07  |
| UC-15 | FR-09  |
| UC-15 | FR-10  |
| UC-16 | FR-09  |
| UC-16 | FR-17  |
| UC-16 | FR-10  |
| UC-16 | FR-15  |
| UC-17 | FR-09  |
| UC-17 | FR-16  |
| UC-17 | FR-10  |
| UC-17 | FR-15  |
| UC-18 | FR-09  |
| UC-18 | FR-10  |
| UC-19 | FR-09  |
| UC-19 | FR-10  |
| UC-19 | FR-15  |
| UC-20 | FR-11  |
| UC-20 | FR-10  |
| UC-21 | FR-07  |
| UC-22 | FR-06  |
| UC-22 | FR-05  |
| UC-22 | FR-04  |
