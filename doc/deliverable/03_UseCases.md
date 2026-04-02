
# 1) Use Case Diagram

Attach your use case diagram as an image under `../data/img/` and link it here:

![UCD Visitatore](../../data/img/UseCaseDiagram_Visitatori.svg)

Also, make sure to include the JSON source file downloaded from the UML Modeler used to draw the diagram in the `../data/` folder.

# 2) Use Case Narratives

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



# 3) Traceability Table

| UC ID | REQ ID |
| :---- | :----- |
| UC-01 | FR-04  |
| UC-01 | FR-05  |
| UC-02 | FR-05  |
| UC-02 | FR-06  |
| UC-02 | FR-07  |
| UC-03 | FR-12  |
| UC-04 | FR-01  |
| UC-05 | FR-XX  |
