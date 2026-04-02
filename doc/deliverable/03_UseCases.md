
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
| ID                      | UC05                        |
| Scope                   | Applicazione Participium    |
| Level                   | User goal                   |
| Intention in Context    | Accedere al sistema         |
| Primary actor           | Utente non registrato       |
| Supporting actors       | -                           |
| Stakeholders' interests | STK-01: segnalare problemi urbani, comunicazione diretta con operatore comunale    |
| Precondition            | -                           |
| Minimum guarantees      | -                           |
| Success guarantees      | L'utente è autenticato e autorizzato |
| Trigger                 | -                           |
| Main success scenario   | 1. L'utente chiede di eseguire il login a Participium <br> 2. Il sistema mostra la pagina di login <br> 3. L'utente inserisce username e password <br> 4. Il sistema manda esito positivo <br> 5. Il sistema autorizza l'utente <br> <br> Il caso d'uso termina con successo |
| Extensions              | 2a. L'utente annulla <br> 2a.1 Il sistema interrompe il login, il caso d'uso termina con un fallimento <br> <br> 5a. Il servizio di  utenticazione manda esito negativo <br> 5a.1 Il sistema non autorizza l'utente e il caso d'uso riprende dal punto 2 |

| Use Case | UC-20: Login / Autenticazione |
|:---|:---|
| ID | UC-20 |
| Scope | Piattaforma Participium |
| Level | User Goal |
| Intention in Context | Identificare l'utente per garantirgli l'accesso alle funzionalità specifiche del suo ruolo.|
| Primary actor | Utente Registrato (Cittadino, Operatore o Amministratore) |
| Supporting actors | - |
| Stakeholders' interests | Cittadino, Operatore Comunale, Amministratore,  Garante Protezione Dati personali|
| Precondition | L'Amministratore e l'Operatore Comunale possiedono un account attivo e configurato nel sistema; Il Cittadino ha effettuato la registrazione |
| Minimum guarantees | Il sistema non permette a utenti non autenticati l'accesso e il permesso di svolgere specifiche funzionalità |
| Success guarantees | L'identità dell'utente è verificata e l'utente viene autenticato e autorizzato |
| Trigger | - |
| Main success scenario | 1. L'utente chiede di fare il login a Participium <br>2. Il sistema reindirizza l'utente alla pagina di login.<br>3. L'utente inserisce le proprie credenziali (username e password).<br>4. Il sistema  verifica le credenziali inserite, abilita i permessi specifici dell'utente e autorizza l'utente.   |
| Extensions | 2a. L'utente annulla <br>2a.1 Il sistema interrompe il login, il caso d'uso termina con un fallimento  <br><br>3a. L'utente inserisce credenziali errate  <br>3a.1 Il sistema mostra un messaggio di errore e il caso d'uso riparte dal punto 2  |

---
<br>
 <br>

| Use Case | UC-21: Configurare l'Applicazione |
|:---|:---|
| ID | UC-21 |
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
| Extensions | 1a. L'Amministratore annulla.<br> 1a.1 Il sistema segnala i campi obbligatori non compilati e impedisce il salvataggio.<br><br>3a. L'Amministratore inserisce dati errati o mancanti.<br> 3a.1 Il sistema interrompe la procedura e il caso d'uso fallisce |

---
<br>
<br>

| Use Case | UC-22: Gestione dei permessi |
|:---|:---|
| ID | UC-22 |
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
| Extensions | 1a. L'Amministratore cerca un utente non presente <br>1a.1 Il sistema mostra un messaggio di errore e chiede di verificare i dati inseriti. <br><br>3a. L'Amministratore inserisce un ruolo già assegnato all'utente <br>3a.1 Il sistema non conferma l'operazione e avvisa di inserire un ruolo diverso|

---

<br>
<br>

| Use Case | UC-23: Gestire le Categorie di Segnalazione |
|:---|:---|
| ID | UC-23 |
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
| Extensions | 3a. L'Amministratore inserisce una categoria duplicata <br>3a.1 Il sistema impedisce il salvataggio  e avverte con un messaggio <br><br> 3b. L'Amministratore annulla l'operazione <br>3a.1 Il sistema non applica le modifiche e il caso d'uso termina con fallimento  |

---
<br>

| Use Case | UC-24: Visualizzare Statistiche Private |
|:---|:---|
| ID | UC-24 |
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
| Extensions | 1a. L'Amministratore annulla l'operazione <br>1a.1 Il sistema non mostra le statistiche e il caso d'uso termina con un fallimento <br><br>3.a Nessun filtro selezionato <br>3a.1 Il caso d'uso termina con successo |

<br>
<br>

| Use Case | UC-25: Registrare Operatore |
|:---|:---|
| ID | UC-25 |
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
| Extensions | 3a. L'Amministratore annulla l'operazione <br>3a.1  Il caso d'uso termina con un fallimento <br><br>5.a L'Amministratore non conferma i dati inseriti <br>5a.1 Ilsistema mostra un messaggio di errore e il caso d'uso termina con fallimento |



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
