## 1 `ReportService.create_report`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test

## 2 `MessagingService._resolve_recipient`

### Control Flow Graph

- ![CFG _resolve_recipient](../../data/img/ControlFlowGraph_resolve_recipient.svg)

### Atomic Conditions

| ID | Condizione Atomica | Contesto |
| :--- | :--- | :--- |
| C1 | `sender.role in {Role.ADMIN, Role.OPERATOR}` | verifica se l'utente che invia il messaggio è un membro del personale autorizzato: se l'esito del controllo è positivo, il destinatario sarà il cittadino che ha segnalato il problema `(report.reporter)`. |
| C2 | `message in reversed(messages)` | itera a ritroso sui messaggi per identificare l'ultimo operatore che ha interagito nella conversazione. |
| C3a | `message.sender` | verifica l'esistenza dell'oggetto mittente per gestire messaggi di sistema o utenti rimossi. |
| C3b | `message.sender.role in {Role.ADMIN, Role.OPERATOR}` — combined via `and` | verifica se l'autore dell'ultimo messaggio appartiene al personale tecnico/amministrativo. |
| C4 | `status_event in reversed(report.status_history)` | se non ci sono messaggi, cerca nella cronologia dei cambi di stato l'ultimo gestore che ha preso in carico la segnalazione. |
| C5a | `status_event.changed_by` | verifica se il cambio di stato è stato effettuato da un utente fisico; fondamentale poiché il campo è nullable nel database. |
| C5b | `status_event.changed_by.role in {Role.ADMIN, Role.OPERATOR}` — combined via `and` | verifica se l'utente che ha aggiornato lo stato è un operatore o amministratore di sistema. |


### Structural Lower Bound
La funzione `_resolve_recipient` ha il compito di determinare dinamicamente il destinatario di un messaggio all'interno di una segnalazione, applicando una logica di ricerca a cascata (fallback):
- se il mittente è un membro del personale autorizzato (Amministratore o Operatore), il destinatario viene identificato automaticamente nel cittadino che ha aperto la segnalazione
- se, invece, il mittente è un cittadino, la funzione tenta di identificare l'interlocutore tecnico più appropriato analizzando, in ordine di priorità, l'ultimo membro del personale ad aver inviato un messaggio e, in subordine, l'ultimo ad aver modificato lo stato della pratica.

A causa di questa struttura logica, si identificano 4 esiti finali mutuamente esclusivi, corrispondenti ai 4 punti di uscita (return) del flusso:
- `return report.reporter` — eseguito quando il mittente appartiene al personale autorizzato e risponde al segnalatore originale;
- `return message.sender` — eseguito quando il sistema identifica un membro del personale autorizzato tra gli autori dei messaggi precedenti;
- `return status_event.changed_by` — eseguito come fallback se nessun operatore ha inviato messaggi, identificando l'ultimo gestore che ha modificato lo stato del report;
- `return None` — fallback finale eseguito qualora non sia stato possibile identificare alcun membro del personale associato alla segnalazione.

Ogni esecuzione del test restituisce esattamente uno di questi valori, pertanto qualsiasi criterio che richieda di visitare ogni nodo di ritorno finale impone un limite inferiore di ≥ 4 test. Questo rappresenta il limite dominante per la copertura di nodi, archi e condizioni.

#### Complete paths

| ID | Path | Condition | Outcome |
| :--- | :--- | :--- | :--- |
| P1 | entry → C1(T) → return | C1 | `report.reporter` |
| P2 | entry → C1(F) → C2(T) → C3a(T) ∧ C3b(T) → return | ¬C1 ∧ C2 ∧ C3a ∧ C3b | `message.sender` |
| P3 | entry → C1(F) → C2(F) → C4(T) → C5a(T) ∧ C5b(T) → return | ¬C1 ∧ ¬C2 ∧ C4 ∧ C5a ∧ C5b | `status_event.changed_by` |
| P4 | entry → C1(F) → C2(F) → C4(F) → return | ¬C1 ∧ ¬C2 ∧ ¬C4 | `None` |

### Node Coverage

I nodi di ritorno (terminali) sono mutuamente esclusivi: ogni esecuzione della funzione termina esattamente in uno di essi. Sono quindi necessarie quattro esecuzioni distinte per garantire la visita di tutti i nodi del Control-Flow Graph.

| ID | Descrizione | Input (`report`, `sender`) | Reached nodes / Conditions | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| N1 | Chiusura immediata (mittente autorizzato) | `report=Report(), sender=User(role=ADMIN)` | entry, C1(T), return | `report.reporter` |
| N2 | Risoluzione tramite ultimo messaggio (loop 1)| `report=Report(messages=[Message(sender=User(role=OPERATOR))]), sender=User(role=CITIZEN)` | entry, C1(F), C2(T), C3a(T), C3b(T), return | `message.sender` |
| N3 | Risoluzione tramite cronologia stati (loop 2) | `report=Report(messages=[], status_history=[StatusEvent(changed_by=User(role=OPERATOR))]), sender=User(role=CITIZEN)` | entry, C1(F), C2(F), C4(T), C5a(T), C5b(T), return | `status_event.changed_by`  |
| N4 | Terminazione per assenza di riferimenti validi | `report=Report(messages=[], status_history=[]), sender=User(role=CITIZEN)` | entry, C1(F), C2(F), C4(F), return | `None` |

### Edge Coverage

Per ottenere la copertura completa degli archi, è sufficiente la stessa test suite definita per la Node Coverage. Ogni decisione (ramo True/False) del flusso viene esercitata almeno una volta.

#### 1. Controllo Ruolo Mittente (C1)
* Ramo True: coperto da **N1**. Il mittente appartiene al personale autorizzato; la funzione termina subito restituendo `report.reporter`.
* Ramo False: coperto da **N2, N3, N4**. Il mittente è un cittadino; l'esecuzione prosegue verso il primo ciclo di ricerca.

#### 2. Risoluzione tramite Messaggi (C2, C3a, C3b)
* Ramo True (entrata nel loop e match): coperto da **N2**. Il ciclo viene attivato, le condizioni di esistenza e ruolo del mittente del messaggio sono soddisfatte e viene restituito l'oggetto `message.sender`.
* Ramo False (loop terminato/saltato): coperto da **N3, N4**. Il ciclo viene completato senza trovare operatori o non viene proprio inserito (lista messaggi vuota), permettendo al flusso di scendere al fallback successivo.

#### 3. Risoluzione tramite Cronologia Stati (C4, C5a, C5b)
* Ramo True (entrata nel loop e match): coperto da **N3**. Il ciclo viene attivato, si identifica l'utente che ha modificato lo stato come operatore autorizzato e viene restituito `status_event.changed_by`.
* Ramo False (loop terminato/saltato): coperto da **N4**. Il ciclo viene esaurito senza match, portando l'esecuzione verso l'uscita finale della funzione.

#### 4. Uscita di Fallback Finale
* Ramo di terminazione: coperto da **N4**. Rappresenta l'arco che collega l'uscita dell'ultimo ciclo decisionale al nodo `return None`.

### Condition Coverage

I connettivi logici `and` all'interno delle condizioni composte (C3 e C5) rendono, questo criterio, l'unico in cui la semantica di short-circuit risulti determinante.

#### Case A — without short-circuit (3 test aggiuntivi rispetto alla Node Coverage, totale 7)

Per ogni condizione atomica, devono essere testimoniati entrambi i valori (True e False):

| Condition | T requires | F requires |
| :--- | :--- | :--- |
| C1 | sender.role in {Role.ADMIN, Role.OPERATOR} | sender.role == Role.CITIZEN |
| C2 | report.messages non vuota | report.messages vuota o esaurita |
| C3a | message.sender is not None | message.sender is None |
| C3b | message.sender.role in {Role.ADMIN, Role.OPERATOR} | message.sender.role == Role.CITIZEN |
| C4 | report.status_history non vuota | report.status_history vuota o esaurita |
| C5a | status_event.changed_by is not None | status_event.changed_by is None |
| C5b | status_event.changed_by.role in {Role.ADMIN, Role.OPERATOR} | status_event.changed_by.role == Role.CITIZEN |

Key observation: 

- Per restituire il mittente del messaggio sono necessari C3a=T e C3b=T. Per la Condition Coverage, però, è necessario testimoniare separatamente i diversi motivi per cui la guardia può fallire: un test deve coprire l'assenza del mittente (C3a=F), mentre un altro deve coprire il caso in cui il mittente esiste ma non è autorizzato (C3b=F). La suite di Node Coverage (4 test) non può ospitare entrambe le varianti.

- Analogamente, per la cronologia stati (C5), occorrono test distinti per testimoniare il fallimento dovuto a un autore nullo (C5a=F, es. sistema) e il fallimento dovuto a un autore non autorizzato (C5b=F, es. cittadino). Per coprire queste sottoparti atomiche in entrambi i cicli di ricerca, il numero minimo di test sale a 7.

#### Suggested 7-test suite (Case A):

| Test | Input (report, sender) | Conditions witnessed | Outcome |
| :--- | :--- | :--- | :--- |
| T1 | `report=Report(), sender=User(role=Role.ADMIN)` | C1=T | `report.reporter` |
| T2 | `report=Report(messages=[Message(sender=User(role=Role.OPERATOR))]), sender=User(role=Role.CITIZEN)` | C1=F, C2=T, C3a=T, C3b=T | `message.sender` |
| T3 | `report=Report(messages=[Message(sender=User(role=Role.CITIZEN))]), sender=User(role=Role.CITIZEN)` | C1=F, C3a=T, C3b=F, C2=F (exit) | `None` |
| T4 | `report=Report(messages=[Message(sender=None)]), sender=User(role=Role.CITIZEN)` | C3a=F, C3b=F (would-have) | `None` |
| T5 | `report=Report(messages=[], status_history=[ReportStatusHistory(changed_by=User(role=Role.OPERATOR))]), sender=User(role=Role.CITIZEN)` | C2=F, C4=T, C5a=T, C5b=T | `status_event.changed_by` |
| T6 | `report=Report(messages=[], status_history=[ReportStatusHistory(changed_by=User(role=Role.CITIZEN))]), sender=User(role=Role.CITIZEN)` | C4=T, C5a=T, C5b=F, C4=F (exit) | `None` |
| T7 | `report=Report(messages=[], status_history=[ReportStatusHistory(changed_by=None)]), sender=User(role=Role.CITIZEN)` | C5a=F, C5b=F (would-have) | `None` |

#### Case B — with short-circuit, strict convention

Sotto la reale semantica di Python, C3b viene valutata solo quando C3a è True, e C5b viene valutata solo quando C5a è True. Gli stessi 7 test funzionano: 
* Il test T3 ha C3a=T quindi C3b viene effettivamente valutata come False.
* Il test T4 ha C3a=F quindi C3b viene saltata (short-circuit).
* Similmente, T6 ha C5a=T (C5b valutata F) e T7 ha C5a=F (C5b saltata).

Minimum: 7 tests per entrambe le convenzioni.

### Loop Coverage — 3 tests (0, 1, 2+)

Seguendo il principio di equivalenza comportamentale, la copertura dei cicli viene analizzata identificando tre classi rappresentative per le strutture iterative messages e status_history.

| Test | Input | Iterations | Notes |
| :--- | :--- | :--- | :--- |
| L0 | `report.messages=[]` / `report.status_history=[]` | 0 | uscita immediata dal ciclo senza esecuzione del corpo (coperto da **N4** per entrambi i cicli) |
| L1 | `report.messages=[Message(...)]` / `report.status_history=[ReportStatusHistory(...)]` | 1 | singola esecuzione del corpo e terminazione (coperto da **T2** per i messaggi e **T5** per la cronologia) |
| L2+ | `report.messages=[Msg1, Msg2]` / `report.status_history=[Ev1, Ev2]` | 2+ | verifica dell'interazione tra transizioni consecutive (coperto da **T3** per i messaggi e **T6** per la cronologia) |

### Path Coverage

#### 1. Calcolo dei Percorsi
La funzione presenta una struttura a fallback (cascata). Sebbene non vi siano rami indipendenti paralleli, la presenza dei loop e delle condizioni composte genera un numero di cammini teoricamente infinito.

* **Uscita immediata (C1):** 1 percorso (T1).
* **Ciclo Messaggi (C2):** con *n* messaggi e 2 rami interni (C3a/b), si ottengono $2^n$ combinazioni.
* **Ciclo Cronologia (C4):** con *m* eventi e 2 rami interni (C5a/b), si ottengono $2^m$ combinazioni.
* **Totale:** $1 + (2^n \times 2^m)$. Per $n, m$ arbitrari, i cammini sono countably infinite.

#### 2. Approssimazione e Classi di Equivalenza
Si adotta un'approssimazione basata sull'Equivalence Partitioning. Due cammini sono considerati equivalenti se inducono la stessa traiettoria sullo stato rilevante per l'esito finale. 

Le classi identificate sono:
1. **Percorso di interruzione autorizzata:** (C1=T) -> coperto da **T1**.
2. **Percorso di risoluzione interna:** identificazione tramite messaggi o stati -> Coperti da **T2** e **T5**.
3. **Percorso di salto/fallimento condizionale:** (C3=F o C5=F) -> coperti dai test di short-circuit **T4, T6, T7**.
4. **Percorso minimale di fallback:** esaurimento di tutti i tentativi senza match -> coperto da **T4**.

#### 3. Suite di Test per la Path Coverage
I 7 test definiti per la Condition Coverage rappresentano la migliore approssimazione comportamentale del set infinito di cammini, poiché esercitano ogni possibile transizione di stato tra i blocchi di fallback e ogni interazione significativa nei cicli.

### Minimal Suite Test

Dall'analisi incrociata di tutti i criteri, emerge che la Condition Coverage sia il criterio dominante. La test suite minimale coincide con quella identificata per la Condition Coverage (Case A/B) costituita da 7 test, poiché essa soddisfa simultaneamente tutti gli altri criteri: 

| Criterion | Min tests | Note |
| :--- | :--- | :--- |
| Node | 4 | T1, T2, T5, T4 |
| Edge | 4 | stessi della Node Coverage |
| Condition | 7 | richiede test extra per atomi interni e short-circuit (T3, T4, T6, T7) |
| Path | ∞ | approssimati dai 7 test della Condition suite |
| Loop | 3 | L0, L1, L2+ (distribuiti tra i 7 test della suite) |


## 3 `NotificationService.notify_status_change`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test


## 4 `NotificationService.count_unread_message_notifications_by_report`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test


## 5 `UserService.update_user`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test

