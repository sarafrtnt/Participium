
# 1) Use Case Diagram

Attach your use case diagram as an image under `../data/img/` and link it here:

![UCD Visitatore](../../data/img/UseCaseDiagram_Visitatori.svg)

Also, make sure to include the JSON source file downloaded from the UML Modeler used to draw the diagram in the `../data/` folder.

# 2) Use Case Narratives

| Use Case                |    Creazione Account                                                  |
|:------------------------|:----------------------------|
| ID                      |     UC-01                        |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |   Un visitatore vuole creare un account cittadino per poter inviare segnalazioni e interagire con il comune.                          |
| Primary actor           |      Visitatore                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests |         Comune: avere cittadini registrati che possano segnalare problemi in città.                    |
| Precondition            |    Nessuna                         |
| Minimum guarantees      |    Nessuna                         |
| Success guarantees      |   Viene creato un account cittadino per il visitatore.                          |
| Trigger                 |   Nessuno                          |
**Main success scenario**
1. Il visitatore naviga nella pagina di registrazione.
2. Il sistema mostra il modulo di registrazione richiedendo username, nome, cognome e indirizzo email.
3. Il visitatore compila tutti i campi richiesti e invia il modulo.
4. Il sistema convalida i dati (univocità di username ed email, completezza dei campi), crea un account e invia un'email di verifica.
5. Il visitatore apre l'email di verifica e clicca sul link di conferma.
6. Il sistema attiva l'account e notifica all'utente che la registrazione è completa. 

Il caso d'uso termina con successo.

**Extensions**             
- 4a. Username già occupato:
  - 4a.1. Il sistema informa il visitatore che lo username scelto non è disponibile.
  - 4a.2. Il caso d'uso riprende dal punto 3.
- 4b. Indirizzo email già registrato:
  - 4b.1. Il sistema informa il visitatore che l'indirizzo email è già associato a un account esistente.
  - 4b.2. Il caso d'uso riprende dal punto 3.
- 4c. Campo obbligatorio lasciato vuoto:
  - 4c.1. Il sistema evidenzia i campi mancanti e chiede al visitatore di completarli.
  - 4c.2. Il caso d'uso riprende dal punto 3.
- 6a. Link di verifica non cliccato entro la finestra temporale consentita:
  - 6a.1. Il sistema disattiva l'account in sospeso.
  - 6a.2. Il caso d'uso termina con un fallimento.                          
---

| Use Case                |     Gestione Preferenze                                                  |
|:------------------------|:----------------------------|
| ID                      |     UC-02                        |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |   Un cittadino vuole cambiare le proprie preferenze di notifica e la propria immagine del profilo. |
| Primary actor           |      Cittadino Registrato                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests |     Nessuno                   |
| Precondition            |    Il cittadino ha un account ed è autenticato nel sistema.                         |
| Minimum guarantees      |    Le informazioni personali del cittadino non vengono modificate.                         |
| Success guarantees      |   Le preferenze di notifica vengono modificate e l'immagine del profilo viene aggiornata.      |
| Trigger                 |   Nessuno                          |

**Main Success Scenario**
1. Il cittadino naviga alla propria pagina personale.
2. Il sistema mostra le informazioni del cittadino.
3. Il cittadino cambia le preferenze di notifica (attiva/disattiva email).
4. Il sistema salva le preferenze e chiede se aggiornare l'immagine del profilo.
5. Il cittadino carica una nuova immagine.
6. Il sistema convalida l'immagine e la aggiorna sul profilo.

**Extensions**
- 5a. Immagine del profilo non caricata::
  - 5a.1. Il cittadino sceglie di non caricare una nuova immagine del profilo.
  - 5a.2. Il caso d'uso termina con successo.
- 6a. Formato immagine errato:
  - 6a.1. Il sistema informa il cittadino che l'immagine caricata è in un formato non valido e chiede di caricare un file in un formato supportato
  - 6a.2. Il caso d'uso riprende dal punto 5.

---

| Use Case                |     Creazione Segnalazione                                                  |
|:------------------------|:----------------------------|
| ID                      |     UC-03                        |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |   Un cittadino vuole segnalare un problema urbano geolocalizzato fornendo tutte le informazioni rilevanti. |
| Primary actor           |      Cittadino Registrato                       |
| Supporting actors       |   OpenStreetMap           |
| Stakeholders' interests |     Comune: ricevere segnalazioni corrette per poter intervenire.                   |
| Precondition            |    Il cittadino ha un account ed è autenticato nel sistema.                         |
| Minimum guarantees      |    Le segnalazioni esistenti non vengono modificate.                         |
| Success guarantees      |   Una nuova segnalazione viene aggiunta all'applicazione.      |
| Trigger                 |   Nessuno                          |


**Main Success Scenario**
1. Il cittadino naviga alla pagina di invio segnalazione.
2. Il sistema invia una richiesta ad OpenStreetMap per la mappa interattiva della città di Torino .
3. OpenStreetMap risponde alla richiesta inviando le informazioni della mappa.
4. Il sistema mostra la mappa interattiva.
5. Il cittadino seleziona la posizione corrispondente alla locazione del problema sulla mappa.
6. Il sistema registra latitudine e longitudine.
7. Il cittadino inserisce titolo, descrizione testuale e seleziona una categoria dalla lista predefinita.
8. Il sistema convalida le info e chiede al cittadino di allegare almeno una foto.
9. Il cittadino allega una o più foto  (fino a tre).
10. Il sistema convalida le foto allegate e chiede al cittadino se vuole contrassegnare la segnalazione come anonima.
11. Il cittadino sceglie l'anonimato e invia.
12. Il sistema crea una nuova segnalazione in stato "Pending Approval" e mostra la conferma al cittadino.

Il caso d'uso termina con successo.

**Extensions**

- 6a. Titolo o descrizione lasciati vuoti:
  - 6a.1. Il sistema evidenzia i campi vuoti e chiede al cittadino di completarli.
  - 6a.2. Il caso d'uso riprende dal punto 5.
- 8a. Più di tre foto allegate:
  - 8a.1. Il sistema informa il cittadino che è consentito un massimo di tre foto.
  - 8a.2. Il caso d'uso riprende dal punto 7.
- 8b. Almeno una foto allegata non è valida:
  - 8b.1 TIl sistema informa il cittadino che almeno una delle foto caricate è in un formato non valido e chiede di caricare file nei formati supportati.
  - 8b.2 Il caso d'uso riprende dal punto 7.

---

| Use Case                |     Esplora Segnalazioni su Mappa                      |
|:------------------------|:----------------------------|
| ID                      |     UC-04                        |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |   Un visitatore vuole esplorare visivamente le segnalazioni pubblicate sulla mappa della città. |
| Primary actor           |      Visitatore                       |
| Supporting actors       |   OpenStreetMap           |
| Stakeholders' interests |     Comune: assicurarsi che i cittadini siano informati sui problemi urbani.                   |
| Precondition            |    Esiste almeno una segnalazione nel sistema.    |
| Minimum guarantees      |    Le segnalazioni esistenti non vengono modificate. |
| Success guarantees      |   Le segnalazioni esistenti vengono visualizzate sulla mappa.      |
| Trigger                 |   Nessuno                          |
**Main Success Scenario**
1. Il visitatore chiede di vedere le segnalazioni sulla mappa.
2. Il sistema richiede la mappa a OpenStreetMap.
3. OpenStreetMap invia i dati della mappa.
4. Il sistema visualizza la mappa di Torino con i marcatori geolocalizzati delle segnalazioni.

| Extensions | Nessuna |

---

| Use Case                |     Visualizza Elenco Segnalazioni                     |
|:------------------------|:----------------------------|
| ID                      |     UC-05                        |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |   Un visitatore vuole trovare specifiche segnalazioni tramite un formato tabellare. |
| Primary actor           |      Visitatore                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests |     Comune: informare i cittadini sui problemi della città.                  |
| Precondition            |    Esiste almeno una segnalazione nel sistema.    |
| Minimum guarantees      |    Le segnalazioni esistenti non vengono modificate. |
| Success guarantees      |   L'elenco delle segnalazioni viene mostrato al visitatore.   |
| Trigger                 |   Nessuno                          |

**Main Success Scenario**
1. Il visitatore chiede di vedere la tabella pubblica delle segnalazioni.
2. Il sistema mostra l'elenco ordinato per data decrescente.
3. Il visitatore applica uno o più filtri (categoria, stato, e/o periodo di tempo).
4. Il sistema aggiorna la lista mostrando solo i risultati corrispondenti ai criteri dri ricerca scelti.

Il caso d'uso termina con successo.

**Extensions**

- 3a. Il visitatore non seleziona alcuna opzione di filtraggio.
  - 3a.1 Il caso d'uso termina con successo.
- 3b. Il visitatore chiede di scaricare l'elenco delle segnalazioni.
  - 3b.1 Si avvia il caso d'uso **UC-06** (Esporta CSV). 
- 4a. Nessuna segnalazione corrisponde ai filtri selezionati:
  - 4a.1. Il sistema visualizza un elenco vuoto e informa il visitatore che nessuna segnalazione corrisponde ai criteri.
  - 4a.2. Il caso d'uso riprende dal punto 3.
- 4b. Il visitatore chiede di scaricare l'elenco:
  - 4b.1 Si avvia il caso d'uso **UC-06** (Esporta CSV). 

---

| Use Case                |     Esporta CSV                    |
|:------------------------|:----------------------------|
| ID                      |     UC-06                        |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |   Un visitatore vuole esportare l'elenco delle segnalazioni dopo averle visualizzate in tabella.|
| Primary actor           |      Visitatore                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests |     Nessuno        |
| Precondition            |    Il visitatore ha completato UC-05.   |
| Minimum guarantees      |    Le segnalazioni esistenti non vengono modificate. |
| Success guarantees      |   Un file CSV con le informazioni delle segnalazioni viene scaricato.   |
| Trigger                 |   Nessuno                          |

**Main Success Scenario**
1. Il visitatore sceglie di scaricare il file CSV della tabella corrente delle segnalazioni.
2. Il sistema genera e scarica il file CSV.

Il caso d'uso termina con successo.

| Extensions | Nessuna |

| Use Case                |     Visualizza Dettagli Segnalazione                 |
|:------------------------|:----------------------------|
| ID                      |     UC-07                        |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |   Un visitatore vuole vedere i dettagli completi di una specifica segnalazione. |
| Primary actor           |      Visitatore                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests |     Comune: assicurarsi che i cittadini siano informati sui dettagli dei problemi.        |
| Precondition            |    Il visitatore ha completato UC-04 o UC-05.  |
| Minimum guarantees      |    I dettagli della segnalazione non vengono modificati. |
| Success guarantees      |   I dettagli della segnalazione vengono mostrati al visitatore.   |
| Trigger                 |   Nessuno                          |

**Main Success Scenario**
1. Il visitatore seleziona una segnalazione dalla mappa o dalla tabella.
2. Il sistema chiede conferma per visualizzare i dettagli.
3. Il visitatore conferma.
4. Il sistema mostra la pagina di dettaglio completa.

Il caso d'uso termina con successo.

| Extensions | Nessuna |

---

| Use Case                |     Segui Aggiornamenti Segnalazione                 |
|:------------------------|:----------------------------|
| ID                      |     UC-08                        |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |  Un cittadino vuole ricevere aggiornamenti su un problema che non ha segnalato personalmente. |
| Primary actor           |      Cittadino Registrato                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests |     Comune: informare i cittadini sullo stato delle segnalazioni altrui.       |
| Precondition            |   Il cittadino ha completato UC-07 su una segnalazione esistente.  |
| Minimum guarantees      |   Le informazioni della segnalazione non vengono modificate.|
| Success guarantees      |   Il cittadino viene registrato come "follower" della segnalazione.  |
| Trigger                 |   Nessuno                          |

**Main Success Scenario**
1. Il cittadino chiede di seguire gli aggiornamenti della segnalazione attualmente visualizzata.
2. Il sistema registra la richiesta e mostra un messaggio di conferma.

| Extensions | Nessuna |

---

| Use Case                |     Visualizza Aggiornamenti Segnalazione                 |
|:------------------------|:----------------------------|
| ID                      |  UC-09                       |
| Scope                   |  Applicazione Participium                           |
| Level                   |  User Goal                           |
| Intention in Context    |  Un cittadino vuole vedere i cambiamenti in una segnalazione che ha inviato o che sta seguendo. |
| Primary actor           |      Cittadino Registrato                       |
| Supporting actors       |   Servizio Email           |
| Stakeholders' interests |     Comune: informare i cittadini sui cambiamenti dei problemi urbani.      |
| Precondition            |   Il cittadino ha inviato la segnalazione o ha scelto di seguirla.  |
| Minimum guarantees      |   Nessuna |
| Success guarantees      |   Il cittadino visualizza lo stato aggiornato della segnalazione.  |
| Trigger                 |     Una notifica viene inviata dal sistema per un aggiornamento di stato.                        |

**Main Success Scenario**
1. Il sistema richiede al servizio email di inviare un avviso automatico al cittadino.
2. Il servizio email conferma l'invio.
3. Il sistema crea una notifica sulla piattaforma relativa all'aggiornamento dello stato.
4. Il cittadino apre la notifica/e-mail.
5. Il sistema reindirizza il cittadino alla pagina della segnalazione aggiornata.

Il caso d'uso termina con successo.

**Extensions**

- 1a. le notifiche e-mail non sono abilitate:
  - 1a.1. Il sistema non interagisce con il servizio e-mail.
  - 1a.2. Il caso d'uso salta direttamente allo step 3.

---

| Use Case                |    Contatta Cittadino                 |
|:------------------------|:----------------------------|
| ID                      |   UC-10                       |
| Scope                   |   Applicazione Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un operatore comunale vuole contattare un cittadino per chiedere dettagli su una segnalazione. |
| Primary actor           |   Operatore Comunale                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests |   Cittadino: produrre segnalazioni affidabili<br></br>Comune: chiarire i dettagli dei problemi.     |
| Precondition            |   Il cittadino ha inviato una segnalazione.  |
| Minimum guarantees      |   La segnalazione non viene modificata. |
| Success guarantees      |   L'operatore ha inviato un messaggio al cittadino.  |
| Trigger                 |   Nessuno                        |

**Main Success Scenario**

1. L'operatore richiede di visualizzare una segnalazione.
2. Il sistema mostra le informazioni relative alla segnalazione.
3. L'operatore richiede di contattare il cittadino che ha effettuato la segnalazione.
4. Il sistema richiede il contenuto del messaggio da inviare al cittadino.
5. L'operatore inserisce il contenuto del messaggio e ne richiede l'invio.
6. Il sistema convalida il contenuto del messaggio e invia una notifica al cittadino.

Il caso d'uso termina con successo.

**Extensions**

- 6a. Contenuto del messaggio vuoto:
  - 6a.1. Il sistema visualizza un messaggio di errore e chiede all'operatore di inserire il contenuto.
  - 6a.2. Il caso d'uso riprende dal punto 5.
  
---

| Use Case                |       Rispondi a Operatore Comunale              | 
Add one narrative for each use case shown in the diagram.
  
| Use Case                | Visualizzazione Mappa       |
|:------------------------|:----------------------------|
| ID                      | UC01                        |
| Scope                   | Applicazione Participium    |
| Level                   | User Goal                   |
| Intention in Context    | Eseguire ricerche sui problemi urbani |
| Primary actor           | Utente non registrato                            |
| Supporting actors       | OpenStreetMap               |
| Stakeholders' interests | STK-04/STK06: offrire un canale strutturato e trasparente attraverso cui i cittadini possono segnalare problemi urbani                            |
| Precondition            | L'applicazione è raggiungibile e il dispositivo ha accesso a Internet |
| Minimum guarantees      | -                           |
| Success guarantees      | L'utente ottiene una mappa per la visualizzazione dei problemi urbani                            |
| Trigger                 | L'utente accede all'applicazione |
| Main success scenario   | 1. L'utente accede all'applicazione <br> 2. Il sistema richiede le tiles a OpenStreetMap via API <br> 3. OpenStreetMap restituisce i dati geografici richiesti <br> 4. Il sistema renderizza la mappa <br> 5. Il visitatore intergisce con la mappa <br> Il caso d'uso termina con un successo |
| Extensions              | 1a. L'utente non è connesso a Internet <br> <br> 2a. Il server OpenStreetMap non risponde <br> <br> In entrambi i casi il caso d'uso termina con un fallimento                           |

| Use Case                | Consultazione statistiche pubbliche                            |
|:------------------------|:----------------------------|
| ID                      | UC02                        |
| Scope                   | Applicazione Participium                            |
| Level                   | User Goal                            |
| Intention in Context    | Consultazione delle segnalazione in una lista strutturata                            |
| Primary actor           | Utente non registrato                            |
| Supporting actors       | -                            |
| Stakeholders' interests | STK-01/STK-09: consultazione delle statistiche pubbliche in una lista strutturata che supporta l'applicazione di filtri e l'ordinamento                            |
| Precondition            | L'applicazione è raggiungibile e il dispositivo ha accesso a Internet                  |
| Minimum guarantees      | Solo le statistiche pubbliche vengono visualizzate                            |
| Success guarantees      | L'utente è in grado di visualizzare le statistiche pubbliche e applicare dei filtri per la loro analisi                            |
| Trigger                 | -                            |
| Main success scenario   | 1. L'utente accede all'applicazione <br> 2. L'utente accede alla Visualizzazione Tabellare  <br> 3. Il sistema ritorna tutte le statistiche pubbliche <br> 4. L'utente applica dei filtri <br> 5. L'utente esporta i dati                  |
| Extensions              | 3a.  Non sono presenti statistiche pubbliche per la ricerca <br> 3a.1 Il sistema mostra statistiche vuote <br> Il caso d'uso termina con un fallimento                           |

| Use Case                | Esportazioni Dati           |
|:------------------------|:----------------------------|
| ID                      | UC03                        |
| Scope                   | Applicazione Participium    |
| Level                   | User Goal                   |
| Intention in Context    | Esportazione risultati della visualizzazione tabellare                            |
| Primary actor           | Utente non registrato                            |
| Supporting actors       | -                           |
| Stakeholders' interests | STK-01/STK-09: analisi offline e condivisione dei risultati                            |
| Precondition            | L'applicazione è raggiungibile e il dispositivo ha accesso a Internet. L'utente ha eseguito una ricerca tramite Visualizzazione Tabellare                  |
| Minimum guarantees      | Solo le statistiche pubbliche vengono esportate                        |
| Success guarantees      | L'utente ha la possibilità di analizzare i dati offline e condividerli                |
| Trigger                 | -                            |
| Main success scenario   | 1. L'utente esegue una ricerca tramite Visualizzazione Tabellare <br> 2. Il sistema ritorna i risultati <br> 3. L'utente esporta i risultati <br> Il caso d'uso termina con successo                            |
| Extensions              | 1a. Non sono presenti statistiche pubbliche per la ricerca <br> 1a.1 Il sistema mostra statistiche vuote <br> <br> Il caso d'uso termina con un fallimento                         |

| Use Case                | Registrazione               |
|:------------------------|:----------------------------|
| ID                      |  UC04                       |
| Scope                   | Applicazione Participium    |
| Level                   | User Goal                   |
| Intention in Context    | Creare un nuovo acoount     |
| Primary actor           | Utente non registrato       |
| Supporting actors       | Servizio Email esterno      |
| Stakeholders' interests | STK-04/STK-06: avere utenti univoci e dati coerenti                            |
| Precondition            | -                            |
| Minimum guarantees      | -                            |
| Success guarantees      | L'account dell'utente è creato e i dati vengono salvati correttamente                  |
| Trigger                 | -                           |
| Main success scenario   | 1. L'utente chiede di registrarsi a Participium <br> 2. Il sistema mostra la pagina di registrazione <br> 3. L'utente inserisce i dati richiesti <br> 4. Il servizio email invia un email di verifica all'utente <br> 5. L'utente completa la verifica dell'acocunt <br> 6. Il sistema valida i dati, crea l'account e salva le informazioni del profilo <br> 7. L'utente conferma l'operazione <br> 8. Il sistema conferma la creazione dell'account <br> <br> Il caso d'uso termina con successo                             |
| Extensions              | 3a. L'utente annulla la registrazione <br> 3a.1 Il sistema non crea l'account, il caso d'uso termina con un fallimento <br> <br> 4a. Il servizio email esterno non invia l'email. Il caso d'uso temrina con un fallimento <br> <br> 6a. I dati inseriti non sono validi o sono incompleti <br> 6a.1 Il sistema mostra gli errori e il caso d'uso riprende dal punto 2 |

| Use Case                | Login                       |
|:------------------------|:----------------------------|
| ID                      |   UC-11                       |
| Scope                   |   Applicazione Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un cittadino vuole rispondere a un operatore comunale in merito a una sua segnalazione. |
| Primary actor           |   Cittadino Registrato                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests | Operatore: ricevere chiarimenti<br></br> Comune: risolvere i problemi segnalati.   |
| Precondition            |   L'operatore ha completato UC-10 inviando un messaggio.  |
| Minimum guarantees      |   La segnalazione non viene modificata. |
| Success guarantees      |   La risposta del cittadino viene registrata e inviata all'operatore.  |
| Trigger                 |   Notifica di messaggio ricevuto da un operatore.                        |

**Main Success Scenario**
1. Il sistema crea una notifica in piattaforma con il messaggio inviato dall'operatore comunale.
2. Il cittadino apre la notifica.
3. Il sistema mostra l'interfaccia di chat.
4. Il cittadino inserisce la risposta e invia.
5. Il sistema registra la risposta e notifica l'operatore.

**Extensions**

- 5a. Risposta vuota:
  - 5a.1. Il sistema mostra un messaggiodi errore e chiede al cittadino di inserire il contenuto.
  - 5a.2 Il caso d'uso riprende dal punto 4.
  
---

| Use Case                |   Visualizza Statistiche Pubbliche            | 
|:------------------------|:----------------------------|
| ID                      |   UC-12                       |
| Scope                   |   Applicazione Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un visitatore vuole vedere le statistiche pubbliche sulle segnalazioni. |
| Primary actor           |   Visitatore                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests | Comune: informare i cittadini sull'andamento generale dei problemi urbani.   |
| Precondition            |   Nessuna  |
| Minimum guarantees      |   Le segnalazioni esistenti non vengono modificate. |
| Success guarantees      |   Le statistiche vengono mostrate al visitatore.  |
| Trigger                 |   Nessuno     |

**Main Success Scenario**
1. Il visitatore chiede di vedere le statistiche pubbliche.
2. Il sistema recupera i dati e mostra opzioni di filtro/aggregazione.
3. Il visitatore filtra per categoria o aggrega per periodo temporale.
4. Il sistema mostra le statistiche filtrate e aggregate.

Il caso d'uso termina con successo.

**Extensions**

- 3a. Nessuna opzione di filtraggio o aggregazione selezionata:
  - 3a.1. Il caso d'uso termina con successo.
- 4a. Nessuna statistica disponibile per l'opzione di filtraggio selezionata:
  - 4a.1. Il sistema visualizza un messaggio indicando che non sono disponibili statistiche e chiede al visitatore di scegliere un'altra opzione.
  - 4a.2. Il caso d'uso riprende dal punto 3.

---

| Use Case                |   Visualizza Statistiche Private            | 
|:------------------------|:----------------------------|
| ID                      |   UC-13                       |
| Scope                   |   Applicazione Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un amministratore vuole consultare analisi dettagliate sulle segnalazioni (analytics). |
| Primary actor           |   Amministratore di Sistema                       |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests | Comune: monitoraggio statistico dei problemi urbani.  |
| Precondition            |   L'amministratore è autenticato.  |
| Minimum guarantees      |   Le segnalazioni esistenti non vengono modificate.|
| Success guarantees      |   Le statistiche private vengono mostrate all'amministratore.  |
| Trigger                 |   Nessuno     |


**Main Success Scenario**

1. L'amministratore chiede di visualizzare la sezione delle statistiche private.
2. Il sistema mostra sia le statistiche pubbliche sia quelle private, con i filtri avanzati disponibili.
3. L'amministratore seleziona una o più opzioni di filtraggio.
4. Il sistema aggiorna la visualizzazione filtrata delle statistiche.

**Extensions**

- 3a. Nessuna opzione di filtraggio selezionata:
  - 3a.1. Il caso d'uso termina con successo.
- 4a. Nessuna statistica disponibile per l'opzione di filtraggio selezionata:
  - 4a.1. Il sistema visualizza un messaggio indicando che non sono disponibili statistiche e chiede all'amministratore di scegliere un'altra opzione.
  - 4a.2. Il caso d'uso riprende dal punto 3.

---

| Use Case                |   Cambio Stato Segnalazione            | 
|:------------------------|:----------------------------|
| ID                      |   UC-14                       |
| Scope                   |   Applicazione Participium                           |
| Level                   |   User Goal                           |
| Intention in Context    |   Un operatore comunale vuole cambiare lo stato di una segnalazione a seguito di operazioni di revisione o risoluzione. |
| Primary actor           |   Operatore Comunale                      |
| Supporting actors       |   Nessuno           |
| Stakeholders' interests | Comune: assicurarsi che i problemi urbani siano tracciati correttamente<br></br>Cittadino: essere informato sui cambiamenti delle segnalazioni inviate. |
| Precondition            |   L'operatore è autenticato e ha selezionato una segnalazione esistente.  |
| Minimum guarantees      |   La segnalazione non viene eliminata dal sistema.|
| Success guarantees      |   Lo stato della segnalazione viene aggiornato con successo.  |
| Trigger                 |   Nessuno     |

**Main Success Scenario**
1. L'operatore seleziona una segnalazione dalla propria coda di lavoro.
2. Il sistema mostra i dettagli della segnalazione e le opzioni di cambio stato.
3. L'operatore seleziona il nuovo stato (es. "In carico", "Risolta", "Rifiutata").
4. L'operatore inserisce una nota opzionale per spiegare il cambiamento.
5. Il sistema convalida il cambio di stato e salva le modifiche.
6. Il sistema invia una notifica automatica ai cittadini che seguono la segnalazione.

1. Administrator navigates to the system configuration section.
2. The system displays the current configuration, including the list of categories and user management options.
3. Administrator performs configuration changes (e.g., adding or renaming a category, or modifying user roles and access).
4. The system validates the changes.
5. The system saves the updated configuration and confirms the operation to the administrator.

**Extensions**

- 4a. Administrator attempts to delete a category that is still in use by existing reports:
  - 4a.1. The system informs the administrator that the category cannot be deleted while reports are associated with it.
  - 4a.2. Administrator either reassigns the affected reports or abandons the deletion.
- 4b. Administrator enters a category name that already exists:
  - 4b.1. The system informs the administrator of the duplicate name.
  - 4b.2. Administrator enters a different name.
- 

| Use Case                |   Login                     |
|:------------------------|:----------------------------|
| ID                      |   UC-01                          |
| Scope                   |     Participium Web Application|
| Level                   |     User goal               |
| Intention in Context    |     Accedere al sistema     |
| Primary actor           |   Utente registrato/loggato |
| Supporting actors       |   Servizio di autenticazione|
| Stakeholders' interests |          -                   |
| Precondition            |          -                   |
| Minimum guarantees      |          -                  |
| Success guarantees      |  L'utente è autenticato e autorizzato |
| Trigger                 |                             |
| Main success scenario   |      1. L'utente chiede di loggarsi a Participium <br>2. Il sistema mostra la login page <br>3. L'utente inserisce username e password <br>4. Il sistema manda le credenziali al servizio di autenticazione<br>5. Il servizio di autenticazione manda esito positivo<br>6. Il sistema autorizza l'utente                     |
| Extensions              |     5a. Il servizio di autenticazione manda esito negativo<br>5a.1 Il sistema non autorizza l'utente e il caso d'uso riprende dal punto 2<br>2a. L'utente annulla<br>2a.1 Il sistema interrompe il login, il caso d'uso termina con un fallimento                        |
---


| Use Case | Pubblicare nuova segnalazione |
|:---|:---|
| ID | UC-02 |
| Scope | Participium Web Application |
| Level | User Goal |
| Intention in Context | Permettere a un cittadino registrato di inserire una segnalazione geolocalizzata |
| Primary actor | Cittadino Registrato |
| Supporting actors | Servizio OpenStreetMap<br>Operatore Comunale |
| Stakeholders' interests | Cittadino vuole segnalare il problema facilmente e vedere se la segnalazione è andata a buon fine<br>Comune necessita di dati precisi per organizzare gli interventi |
| Precondition | L'utente ha effettuato l'accesso al sistema |
| Minimum guarantees | I dati inseriti non vengono persi in caso di errore di rete prima dell'invio finale |
| Success guarantees | La segnalazione è salvata nel database in stato "Pending Approval", è visibile sulla mappa ed è pronta per la revisione |
| Trigger | L'utente seleziona "Nuova Segnalazione" o tocca un punto della mappa |
| Main success scenario | 1. L’utente richiede di fare una segnalazione<br>2. Il sistema mostra l’interfaccia di inserimento integrata con la mappa<br>3. L’utente seleziona la posizione sulla mappa (coordinate ottenute tramite OSM)<br>4. L’utente compila i campi: titolo, descrizione e categoria<br>5. L’utente sceglie se rendere la segnalazione anonima al pubblico<br>6. L’utente carica opzionalmente fino a 3 foto<br>7. L’utente invia la segnalazione<br>8. Il sistema valida i dati e salva la segnalazione come "Pending Approval"<br>9. Il sistema notifica l'operatore comunale della nuova richiesta<br>10. L'operatore revisiona la segnalazione<br>11. L'operatore accetta la segnalazione e lo stato passa ad "Assigned" |
| Extensions | 3a. Errore OSM: se la mappa non carica, l'utente viene avvisato<br>4a. Se uno dei campi non viene compilato o la lunghezza supera il limite di caratteri il sistema non fa pubblicare la segnalazione<br>6a. Troppe foto: il sistema impedisce il caricamento di più di 3 file|
---


| Use Case | Seguire lo stato di una segnalazione |
|:---|:---|
| ID | UC-03 |
| Scope | Participium Web Application |
| Level | User Goal |
| Intention in Context | Permettere a un cittadino registrato di ricevere aggiornamenti automatici su una segnalazione propria o di altri cittadini |
| Primary actor | Cittadino Registrato |
| Supporting actors | Nessuno |
| Stakeholders' interests | Cittadino: Rimanere aggiornato sulla gestione del problema senza consultazioni manuali frequenti |
| Precondition | L'utente ha effettuato l'accesso e si trova nella pagina di dettaglio di una segnalazione esistente |
| Minimum guarantees | Lo stato di seguito della segnalazione viene salvato nel database |
| Success guarantees | L'utente viene inserito nella lista dei destinatari delle notifiche per quella specifica segnalazione |
| Trigger | L'utente seleziona il comando per seguire la segnalazione |
| Main success scenario | 1. L'utente visualizza il dettaglio di una segnalazione<br>2. L'utente richiede di seguire la segnalazione per monitorarne l'evoluzione<br>3. Il sistema associa l'account dell'utente alla segnalazione selezionata<br>4. Il sistema genera una notifica in piattaforma ogni volta che l'operatore cambia lo stato della segnalazione (es. Resolved o In Progress)<br>5. Il sistema invia una notifica email opzionale in base alle preferenze del profilo dell'utente<br>6. Il sistema notifica l'utente se vengono inseriti nuovi messaggi o chiarimenti dagli operatori nella pagina di dettaglio |
| Extensions | 2a. L'utente segue già la segnalazione: il sistema permette di rimuovere il follow e interrompe l'invio di futuri aggiornamenti |

| Use Case | Cittadino contatta operatore comunale |
|:---|:---|
| ID | UC-04 |
| Scope | Participium Web Application |
| Level | User Goal |
| Intention in Context | Permettere la comunicazione tra cittadino e operatore comunale per chiarimenti o aggiornamenti su una segnalazione |
| Primary actor | Cittadino Registrato |
| Supporting actors | Operatore Comunale |
| Stakeholders' interests | Cittadino: fornire dettagli aggiuntivi o ricevere spiegazioni sull'avanzamento dei lavori<br>Comune: ottenere informazioni precise per la risoluzione del problema e gestire il dialogo con l'utenza |
| Precondition | L'utente è autenticato e la segnalazione è in uno stato che permette l'interazione (es. "Pending Approval" o "In Progress") |
| Minimum guarantees | Il messaggio viene registrato nel sistema e associato in modo permanente alla segnalazione |
| Success guarantees | Il messaggio è visibile sia al cittadino sia all'operatore e le notifiche di ricezione vengono inviate correttamente |
| Trigger | L'utente invia un messaggio o risponde a una richiesta di chiarimento dell'operatore |
| Main success scenario | 1. L'utente accede alla sezione di messaggistica nella pagina di dettaglio della segnalazione<br>2. L'utente inserisce il testo del messaggio nell'apposito campo<br>3. L'utente invia il messaggio tramite la piattaforma<br>4. Il sistema salva il messaggio e lo aggiunge alla cronologia della segnalazione<br>5. Il sistema invia una notifica all'operatore comunale competente<br>6. L'operatore inserisce una risposta per fornire aggiornamenti o richiedere ulteriori dati<br>7. Il sistema genera una notifica in piattaforma per il cittadino<br>8. Il sistema invia una notifica email opzionale al cittadino se le preferenze del profilo lo prevedono |
| Extensions | 3a errore di invio: il sistema avvisa l'utente che il messaggio non è stato recapitato e permette di riprovare<br>6a l'operatore chiude la segnalazione |

| Use Case | Gestione profilo |
|:---|:---|
| ID | UC-05 |
| Scope | Participium Web Application |
| Level | User Goal |
| Intention in Context | Permettere al cittadino di aggiornare i propri dati personali e le preferenze di comunicazione |
| Primary actor | Cittadino Registrato |
| Supporting actors | Nessuno |
| Stakeholders' interests | Cittadino: Gestire la propria identità digitale e decidere come essere contattato dal Comune|
| Precondition | L'utente è autenticato nel sistema |
| Minimum guarantees | Le informazioni precedenti restano invariate se la procedura di modifica viene annullata o fallisce |
| Success guarantees | Le nuove impostazioni vengono salvate nel database e applicate al profilo |
| Trigger | L'utente seleziona la voce di menu dedicata alla gestione del profilo |
| Main success scenario | 1. L'utente accede alla pagina del profilo<br>2. L'utente visualizza i dati identificativi esistenti come nome cognome e username<br>3. L'utente carica o sostituisce la foto profilo opzionale<br>4. L'utente modifica l'impostazione per la ricezione delle notifiche email aggiuntive oltre a quelle di piattaforma<br>5. L'utente richiede il salvataggio delle modifiche tramite il comando di conferma<br>6. Il sistema valida i nuovi dati e aggiorna il record dell'utente nel database<br>7. Ll sistema mostra un messaggio di conferma dell'avvenuto aggiornamento |
| Extensions | 3a formato immagine non supportato o dimensioni troppo grandi: il sistema segnala l'errore e richiede un file compatibile<br>6a errore di connessione: il sistema avvisa che i dati non sono stati salvati e suggerisce un nuovo tentativo |

---


# 3) Traceability Table

| UC ID | REQ ID |
| :---- | :----- |
| UC-01 | FR-XX  |
| UC-02 | FR-02<br>FR-03<br>FR-04<br>FR-08   |
| UC-03 | FR-04<br>FR-07<br>FR-10  |
| UC-04 | FR-11  |
| UC-05 | FR-13  |
