# 1) Use Case Diagram

Attach your use case diagram as an image under `../data/img/` and link it here:

![UCD Visitatore](../../data/img/UseCaseDiagram_Visitatori.svg)

Also, make sure to include the JSON source file downloaded from the UML Modeler used to draw the diagram in the `../data/` folder.

# 2) Use Case Narratives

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
| ID                      | UC05                        |
| Scope                   | Applicazione Participium    |
| Level                   | User goal                   |
| Intention in Context    | Accedere al sistema         |
| Primary actor           | Utente non registrato       |
| Supporting actors       | Servizio di autenticazione  |
| Stakeholders' interests | STK-01: segnalare problemi urbani, comunicazione diretta con operatore comunale    |
| Precondition            | -                           |
| Minimum guarantees      | -                           |
| Success guarantees      | L'utente è autenticato e autorizzato |
| Trigger                 | -                           |
| Main success scenario   | 1. L'utente chiede di eseguire il login a Participium <br> 2. Il sistema mostra la pagina di login <br> 3. L'utente inserisce username e password <br> 4. Il sistema manda le credenziali al servizio di autenticazione <br> 5. Il servizio di autenticazione manda esito positivo <br> 6. Il sistema autorizza l'utente <br> <br> Il caso d'uso termina con successo |
| Extensions              | 2a. L'utente annulla <br> 2a.1 Il sistema interrompe il login, il caso d'uso termina con un fallimento <br> <br> 5a. Il servizio di  utenticazione manda esito negativo <br> 5a.1 Il sistema non autorizza l'utente e il caso d'uso riprende dal punto 2 |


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
