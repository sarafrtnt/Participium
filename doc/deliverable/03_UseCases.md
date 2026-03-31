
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

| Use Case                | Ricezione notifiche |
|:------------------------|:----------------------------|
| ID                      |UC-15                        |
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
| ID                      |UC-16                        |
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
| ID                      |UC-17                        |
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
| ID                      |UC-18                        |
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
| ID                      |UC-19                        |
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
| ID                      |UC-20                        |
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
| ID                      |UC-21                        |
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
| ID                      |UC-22                        |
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
| ID                      |UC-23                        |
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
| ID                      |UC-24                        |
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
| Extensions              |1a. Errore caricamento mappa <br> 1a.1 rappresentazione su vista tabellare <br> <br> 2a. Campo ricerca vuoto <br> 2a.1 il sistema mostra tutte le segnalazioni <br> <br> 3a. Nessuna segnalazione disponibile per i filtri selezionato <br> 3a.1 l'operatore visualizza la mappa/lista vuota.   |

FR-06 (filtri)
FR-05 (visualizzazione)
FR-04 (mappa OpenStreetMap)


# 3) Traceability Table

Requistit operatore comunale
| UC ID | REQ ID |
| :---- | :----- |
| UC-15 | FR-10  |
| UC-15 | FR-13  |
| UC-16 | FR-05  |
| UC-16 | FR-07  |
| UC-17 | FR-09  |
| UC-17 | FR-10  |
| UC-18 | FR-09  |
| UC-18 | FR-17  |
| UC-18 | FR-10  |
| UC-18 | FR-15  |
| UC-19 | FR-09  |
| UC-19 | FR-16  |
| UC-19 | FR-10  |
| UC-19 | FR-15  |
| UC-20 | FR-09  |
| UC-20 | FR-10  |
| UC-21 | FR-09  |
| UC-21 | FR-10  |
| UC-21 | FR-15  |
| UC-22 | FR-11  |
| UC-22 | FR-10  |
| UC-23 | FR-07  |
| UC-24 | FR-06  |
| UC-24 | FR-05  |
| UC-24 | FR-04  |
