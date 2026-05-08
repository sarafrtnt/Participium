## 1 `ReportService.create_report`

### Control Flow Graph

![img](../../data/img/control_flow_graph_create_report_colored.svg)

### Atomic Conditions
* C1: `category_id is not None`
* C2: `resolved_category_id`
* C3a: `not category`
* C3b: `not category.is_active` — combined via `or`
* C4a: `not title`
* C4b: `not description` — combined via `or`
* C5a: `latitude is None`
* C5b: `longitude is None` — combined via `or`
* C6: `for photo in photos`
* C7a: `photo`
* C7b: `photo.filename` — combined via `and`
* C8: `not valid_photos`
* C9: `len(valid_photos) > 3`

### Structural Lower Bound
Ci sono 5 if indipendenti e 2 try-except che potrebbero far terminare il programma. Considerando anche il caso di successo il structural lower bound è 8.

### Node Coverage

| Test | Input | Final return |
| :--- | :---  | :----- |
| N1   | `category_id = 'abc'` | `ValidationError("A valid active category is required.")`|
| N2   | `category_id = 999` (id inesistente) | `ValidationError("A valid active category is required.")`| 
| N3   | `title = ""` | `ValidationError("Title and description are required.")`|
| N4   | `latitude = None` | `ValidationError("Latitude and longitude are required.")`|
| N5   | `latitude = 'abc'` | `ValidationError("Latitude and longitude must be valid numbers.")`|
| N6   | `photos = []` | `ValidationError("At least one photo is required.")`|
| N7   | `photos = [ph1, ph2, ph3, ph4]` | `ValidationError("A report can contain at most 3 photos.")`|
| N8   | - | `self.get_report(report.id)`|
---
Note: è stato specificato il parametro di input che causa il comportamento ipotizzando che tutti gli altri parametri passati siano validi.

### Edge Coverage
| Test | Input | Visited |
| :--- | :---  | :----- |
| E1   | `category_id = 'abc'` | C1 T e CATCH primo try-catch|
| E2 | `'category_id = "1"`|  C1 T e SUCCESS primo try-catch C2 T, C3a F, C3b F| 
| E3 | `category_id = None` | C1 F, C2 F, C3 T| 
| E4   | `title = ""` | C4 T|
| E5   | `latitude = None` | C4 F, C5 T|
| E6   | `latitude = 'abc'` | C5 F, CATCH di try-catch del float(latitude)|
| E7   | `photos = []` | SUCCESS di try-catch del float(latitude), C6 F, C8 T|
| E8  | `photos = [ph1, ph2, ph3, ph4]` | C6 T, C7 T, C8 F, C9 T|
|   E9   | `photos = [ph1, invalid_photo]`| C7 F| 
| E10   | - | `self.get_report(report.id)`| C9 F|


### Condition Coverage
| Test | Input | Covered conditions |
| :--- | :---  | :----- |
| CC1   | `category_id = 'abc'` | C1 T e CATCH primo try-catch|
| CC2 | `'category_id = "1"`|  C1 T e SUCCESS primo try-catch C2 T, C3a F, C3b F| 
| CC3 | `category_id = None` | C1 F, C2 F, C3a T| 
| CC4 | `category_id = 1` e `category.is_active = false` | C3b T| 
| CC5   | `title = ""` | C4a T|
| CC6   | `description = ""` | C4b T|
| CC7   | `latitude = None` | C4a F, C4b F, C5a T|
| CC8   | `longitude = None` | C4a F, C4b F, C5b T|
| CC9   | `latitude = 'abc'` | C5a F, C5b F, CATCH di try-catch del float(latitude)|
| CC10   | `photos = []` | SUCCESS di try-catch del float(latitude), C6 F, C8 T|
| CC11  | `photos = [ph1, ph2, ph3, ph4]` | C6 T, C7a T, C7b T, C8 F, C9 T|
|   CC12   | `photos = [ph1, None, photo.filename = None]`| C7a F, C7b F| 
| CC13   | tutti parametri validi passati | C9 F|

### Loop Coverage
| Test| Input (photos) |Obiettivo Loop Coverage|Risultato Atteso |
| :--- | :---  | :----- | :--- |
|LC1 | `photos = []` | Iterazioni: 0, salta entrambi i cicli | ValidationError (At least one photo required)| 
|LC2 | `photos = [ph1]` | Iterazioni: 1 entra nei cicli una sola volta|Successo (Report con 1 foto)|
|LC3|`photos = [ph1, ph2]` | iterazioni: 2 | Successo (Report con 2 foto)|
|LC4|`photos = [ph1, ph2, ph3]`|Limite massimo, iterazioni: 3, testa il limite massimo di foto | Successo (Report con 3 foto)|
|LC5 |`photos = [p1, p2, p3, p4]`| Oltre il limite |ValidationError (Max 3 photos)|

### Path Coverage
Ogni volta che è presente un if o un except che lancia una ValidationError si interrompe un path, dunque il numero di path è limitato. Senza considerare che il for può avere n iterazioni e quindi creare infiniti path, e trattandolo come un bivio dove o si entra nel for o si esce si hanno:
* Path 1: errore nella conversione int(category_id)
* Path 2: categoria non trovata (Category è None)
* Path 3: categoria trovata ma non attiva
* Path 4: titolo mancante (not title)
* Path 5: titolo presente, ma descrizione mancante (not description)
* Path 6: latitudine mancante (latitude is None)
* Path 7: latitudine presente, ma longitudine mancante (longitude is None)
* Path 8: errore nella conversione float() delle coordinate
* Path 9: nessuna foto valida dopo il filtraggio (not valid_photos)
* Path 10: troppe foto valide (len > 3)
* Path 11: Tutti i controlli passano

### Minimal Suite Test

Questa suite soddisfa i criteri di Node, Edge, Condition, Loop (0, 1, 3, >3 iterazioni) e Path Coverage.

| ID | Scenario di Test | Input | Obiettivo di Copertura | Risultato Atteso |
| :--- | :--- | :--- | :--- | :--- |
| T01 | Conversione ID fallita | `category_id = "non_num"` | Node (Exception 1), Edge (Try-Except) | `ValidationError` |
| T02 | Categoria assente | `category_id = None` | Edge (Ternario), C3a | `ValidationError` |
| T03 | Categoria disattivata | `is_active = False` | C3b | `ValidationError` |
| T04 | Titolo mancante | `title = ""` | C4a | `ValidationError` |
| T05 | Descrizione mancante | `description = ""` | C4b | `ValidationError` |
| T06 | Latitudine mancante | `latitude = None` | C5a | `ValidationError` |
| T07 | Longitudine mancante | `longitude = None` | C5b| `ValidationError` |
| T08 | Coordinate invalide | `latitude = "abc"` | Node (Exception 2), Edge (Try-Except) | `ValidationError` |
| T09 | Lista foto vuota | `photos = []` | Loop (0 iterazioni), C8 | `ValidationError` |
| T10 | Filtraggio foto | `photos = [ph1, None, ph_no_name]` | C7a, C7b, Loop (Filtro) | Successo (1 foto) |
| T11 | Limite massimo foto | `photos = [p1, p2, p3, p4]` | Loop (>3), C9 | `ValidationError` |
| T12 | Path di successo con numero minimo di foto | Dati corretti, 1 foto | Loop (1 iterazione), Path (Successo) | `Report Object` |
| T13 | Path di successo con numero massimod di foto | Dati corretti, 3 foto | Loop (3 iterazioni) | `Report Object` |

### Giustificazione della Suite

*   Analisi delle Condizioni: i test T04-T05 e T06-T07 sono separati per garantire che entrambi i lati degli operatori `OR` siano stati valutati singolarmente
*   Copertura dei Cicli: copre i casi critici del Loop Coverage: skip (T09), iterazione singola (T12), limite massimo (T13) e violazione del limite (T11)
*   Integrità del filtro delle foto non valide: il test T10 si assicura che il flusso scarti i dati sporchi senza interrompere l'intero processo

## 2 `MessagingService._resolve_recipient`

### Control Flow Graph

![CFG_resolve_recipient](../../data/img/ControlFlowGraph_resolve_recipient.drawio.svg)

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

![CFG_notify_status_change](../../data/img/CFG_notify_status_change.svg)

### Atomic Conditions
- C1: `for recipient in recipients` (loop guard)
- C2a: `recipient is None`
- C2b: `recipient.id in seen` - combinati con "or"

### Structural Lower Bound
Nella funzione non sono presenti eccezioni e return. Lo Structural Lower Bound è quindi definito da 4 test.

### Node Coverage

| Test | Input | Percorso | Final return |
|:--| :-----| :------| :------|
| N1 | [ ] | 1 -> 2 -> 3 | `None` |
| N2 | [User1] | 1 -> 2 -> 4 -> 5 -> 2 -> 3 | `None` |
| N3 | [None] | 1 -> 2 -> 4 -> 6 -> 2 -> 3 | `None` |

#### Note
- Ho deciso di mantenere separati i test N2 e N3 e non considerare un unico test `[User1, None]` per garantire atomicità e indipendenza dei rami (in questo caso l'ordine conta e quindi l'output potrebbe essere diverso per `[None, User1]`).
- Ho utilizzato dei numeri per definire il percorso dei signoli test. Per il corrispettivo nodo, guardare il Control Flow Graph.

### Edge Coverage
Archi rilevanti:
- 1 -> 2
- 2 -> 3 (C1: F) 
- 2 -> 4 (C1: T)
- 4 -> 5 (C2a && C2b: F)

- Con short-circuit:
    - 4 -> 6 (C2a: T || (C2a: F && C2b: T)) 
- Senza short-circuit:
    - 4 -> 6 ((C2a: T && C2b: F) || (C2a: F && C2b: T)) 

L'Edge Coverage è verificta dalla stessa suite di test della Node Coverage.

### Condition Coverage
Riporto per facilità l'unica condizione da valutare nella funzione:

| Condizione | Requisiti True | Requisiti False |
|:-----------|:---------------|:----------------|
| C2a | recipient is None | recipient is not None |
| C2b | recipient.id in seen | recipient.id not in seen |

#### Con short-circuit
| Test | Input | C1 | C2a | C2b |
|:--| :-----| :------| :-----| :---|
| T1 | [ ] | `False` | Non Valutata | Non Valutata |
| T2 | [None] | `True` -> `False` | `True` | Non Valutata |
| T3 | [User1] | `True` -> `False` | `False` | `False` |
| T4 | [User1, User1] | `True` -> `True` -> `False` | `False` -> `False` | `False` -> `True` | 

#### Senza short-circuit
| Test | Input | C1 | C2a | C2b |
|:--| :-----| :------| :-----| :---|
| T1 | [ ] | `False` | Non Valutata | Non Valutata |
| T2 | [None] | `True` -> `False` | `True` | `False` |
| T3 | [User1] | `True` -> `False` | `False` | `False` |
| T4 | [User1, User1] | `True` -> `True` -> `False` | `False` -> `False` | `False` -> `True` |

In entrambi i casi, il numero minimo di test è 4.

#### Note
La freccia presente in alcune righe indica il risultato riferito alla iterazione successiva.

### Loop Coverage

| Test | Input | Iterazioni | Note |
|:-----|:------|:-----------|:-----|
| L1 | [ ] | 0 | Uscita immaediata |
| L2 | [User1] "or" [None] | 1 | A seconda dell'input viene eseguito il body della funzione |
| L3 | [User1, None, User1, User2, ..., UserN] | > 1 |

### Path Coverage
Tutti i percorsi sono coperti dalle condizioni enunciate nella sezione "Condition Coverage".

```python
notify_status_change([ ], report, body) # 0 iterazioni
notify_status_change([User1], report, body) # 1 iterazione
notify_status_change([None], report, body) # 1 iterazione
notify_status_change([User1, User1], report, body) # 2 iterazioni
```

### Minimal Suite Test
```python
notify_status_change([ ], report, body)
notify_status_change([User1], report, body) 
notify_status_change([None], report, body)
notify_status_change([User1, User1], report, body)
```

## 4 `NotificationService.count_unread_message_notifications_by_report`

### Control Flow Graph

![imm](../../data/img/CFG_notification_count.drawio.svg)

### Atomic Conditions
C1: notification.report_id is None

### Structural Lower Bound
Una lista con almeno due elementi permette di attraversare tutti i nodi e gli edge. Inoltre abbiamo solo un return, quindi il minimo è 1.

### Node Coverage
Nei Nodi è presente un if, quindi servirebbero 2 test per copire l'output true e false, tuttavia una singola lista che contiene un elemento con Id uguale a None e Id diverso da None testa entrambi i branch.
| Test | Input | Reached nodes |
| :---- | :------- | :------------ |
| N1 | {None, 10} | Start, For, C1, C1, update, return|

### Edge Coverage
In totale sono 7 edge di cui dopo il For, 2 possibili edge: Return e C1. Da C1 ci sono 2 possibili edge:  C1->True, C1->False. Come in precedenza basta tuttavia un test per coprirli tutti.

| Test | Input | Edges covered |
| :---- | :------- | :------------ |
| E1 | {None, 10} |S->For->C1->T->For->C1->Update->False->return|

### Condition Coverage
C'è sola condizione C1, basata sul report_id. Come in precedenza, un test che comprende una lista che abbia 2 notifiche, una con id a None e una con un id valido, è sufficiente per testare entrambi i risultati
| Condition | T requires | F requires |
| :---- | :------- | :------------ |
| C1 | report_id=None| report_id!=None |

### Loop Coverage
è presente un loop, per testarlo copriamo i casi di ciclo non iniziato, 1 iterazione, 2+ iterazioni

| Test | Input | Iterations | Notes |
| :---- | :------- | :------- | :----------- |
|L0 | [] | 0 | Uscita Immediata
|L1 | [01] | 1 | Corpo eseguito una volta
|L2| [None, 01, 02] | 2 | tre iterazioni

### Path Coverage
Potenzialmente infiniti, equivalenti alla lunghezza della lista di notification. copriamo i casi di ciclo non iniziato, 1 iterazione, 2+ iterazioni


### Minimal Suite Test

|Criterion |Min tests
| :---- | :----- |
|Node |1
|Edge |1
|Condition | 2
|Path |∞ (Approssimati a 3 dai test per loop coverage)
|Loop |3 (0, 1, 2+)


## 5 `UserService.update_user`

### Control Flow Graph

 ![](../../data/img/UserService.update_user_colored.drawio.svg)

### Atomic Conditions

| ID | Condizione Atomica | Contesto |
| :--- | :--- | :--- |
| C1a | username (non nullo/valutato True) | Validazione Username |
| C1b | username != user.username | Verifica se il nome è cambiato |
| C1c | self.user_repository.get_by_username(username) | Query di esistenza nel DB |
| C2a | email (non nullo) | Validazione Email |
| C2b | email != user.email | Verifica se l'email è cambiata |
| C2c | self.user_repository.get_by_email(email) | Query di esistenza nel DB |
| C3 | field in ["username", "first_name", "last_name", "email"] | Condizione loop |
| C4 | payload.get(field) is not None | Ciclo di aggiornamento campi |
| C5 | isinstance(value, str) | Ternario per il .strip() |
| C6 | payload.get("role") is not None | Scelta del ruolo |
| C7 | "category_id" in payload | Logica categoria |
| C8 | category (esiste dopo risoluzione) | Ternario assegnamento ID categoria |
| C9 | payload.get("is_active") is not None | Flag attivo |
| C10 | payload.get("email_notifications_enabled") is not None | Flag notifiche |

### Structural Lower Bound

Ci sono 3 punti in cui esce la funzione: 2 raise e 1 return. La structural Lower Bound è pari a 3

### Node Coverage

| ID | Descrizione  | Input (user_id, payload) | Nodi Coperti (Obiettivi) |
| :--- | :--- | :--- | :--- |
| **TC-01** | Conflitto Username | `{"username": "luca"}` | Nodo dove viene lanciata l'eccezione `ValidationError` per lo username. |
| **TC-02** | Conflitto Email | `{"email": "duplicata@test.it"}` | Nodo dove viene lanciata l'eccezione `ValidationError`  per l'email. |
| **TC-03** | Update Completo  | `{"username": "new.mario", "email": "new@test.it", "last_name": 123, "is_active": False, "email_notifications_enabled": True, "role": "admin"}` | 1. Nodo `setattr` (copre sia ramo stringa che non-stringa).<br>2. Nodi di assegnazione Role e Category.<br>3. Nodi di conversione booleana.<br>4. Nodi finali: `session.commit()` e `return user`. |
| **TC-04** | Categoria Fallita | `{"role": "op", "category_id": 99}` | Nodo di assegnazione `user.category_id = None` (ramo else del ternario di risoluzione della categoria). |
| **TC-05** | Payload Minimale | `{"username": "mario.super"}` | 1. Nodo update username.<br>2. Verifica del corretto salto (skip) dei nodi opzionali non presenti nel payload. |

In TC-03 viene assegnato al campo "last_name" del payload un intero, al posto di una stringa, per verificare che il nodo che segue C5=False venga coperto.

### Edge Coverage

Basta la stessa test suite definita per la Node Coverage.
#### 1. Blocchi di Validazione (Username & Email)

* **Ramo True (Eccezione):** Coperto da **TC-01** (Username già in uso) e **TC-02** (Email già in uso). L'esecuzione si interrompe con `ValidationError`.
* **Ramo False (Successo):** Coperto da **TC-03** (Nuovi dati validi).

#### 2. Controllo Field nel ciclo for

* **Ramo True :** Coperto da **TC-03** (campi `username`, `first_name` passati come stringhe). 
* **Ramo False (Tipo non stringa):** Coperto da Qualsiasi test, quando finisce il ciclo e non ci sono più campi 

#### 3. Controllo payload[field] non None

* **Ramo True :** Coperto da **TC-03** (campi `username`, `first_name` passati come stringhe).
* **Ramo False:** Coperto da **TC-03** (campo `first_name` passato come None).


#### 4. Normalizzazione Stringhe (`setattr`)

* **Ramo True (Tipo Stringa):** Coperto da **TC-03** (campi `username`). 
* **Ramo False (Tipo non stringa):** Coperto da **TC-03** (campo `last_name` passato come intero `123`).


#### 5. Calcolo del Ruolo (`next_role`)

* **Ramo True (role presente):** Coperto da **TC-03** e **TC-04**.
* **Ramo False (role assente):** Coperto da **TC-05** (Payload vuoto).


#### 6. Condizione Gestione Categoria ("category_id" in payload or payload.get("role") is not None)

* **Ramo True:** Coperto da **TC-03** (entrambi presenti) e **TC-04** (solo role presente). 
* **Ramo False:** Coperto da **TC-05**. 


#### 7. Risoluzione Categoria ( if category)

* **Ramo True (Categoria trovata):** Coperto da **TC-03**. 
* **Ramo False (Categoria non trovata):** Coperto da **TC-04** (Mock del resolver impostato a `None`).


#### 8. Flag Booleani (`is_active` e `email_notifications_enabled`)

* **Ramo True (Presenti):** Coperto da **TC-03** per entrambi. 
* **Ramo False (Assenti):** Coperto da **TC-05** per entrambi.

### Condition Coverage

| ID | Condizione Atomica | **T** (True) richiede... | **F** (False) richiede... |
| :--- | :--- | :--- | :--- |
| C1a | `username` (valutato True) | `payload` contiene `"username"` (non nullo/non vuoto) | `payload` non contiene `"username"` o è `None`/vuoto |
| C1b | `username != user.username` | Lo username nel `payload` è diverso da quello attuale nel DB | Lo username nel `payload` è identico a quello attuale |
| C1c| `self.user_repository.get_by_username(username)` | Lo username esiste già nel database (conflitto) | Lo username non esiste nel database (disponibile) |
| C2a | `email` (valutato True) | `payload` contiene `"email"` (non nullo/non vuoto) | `payload` non contiene `"email"` o è `None`/vuoto |
| C2b | `email != user.email` | La nuova email nel `payload` è diversa da quella attuale | La nuova email nel `payload` è identica a quella attuale |
| C2c | `self.user_repository.get_by_email(email)` | L'email esiste già nel database (conflitto) | L'email non esiste nel database (disponibile) |
| C3 | `field in ["username", ...]` | L'iterazione corrente del ciclo `for` riguarda uno dei 4 campi definiti | (Fine del ciclo o campo non presente nella lista) |
| C4 | `payload.get(field) is not None` | Il campo specifico (es. `first_name`) è presente nel `payload` | Il campo specifico è assente nel `payload` |
| C5 | `isinstance(value, str)` | Il valore associato al campo è di tipo stringa (esegue `.strip()`) | Il valore non è una stringa (es. `int`, `bool`, `None`) |
| C6 | `payload.get("role") is not None` | La chiave `"role"` è presente nel `payload` | La chiave `"role"` è assente dal `payload` |
| C7 | `"category_id" in payload` | La chiave `"category_id"` è presente (anche se `None`) nel `payload` | La chiave `"category_id"` non è stata inviata nel `payload` |
| C8 | `category` (esiste) | Il metodo `_resolve_operator_category` restituisce un oggetto categoria | Il metodo `_resolve_operator_category` restituisce `None` |
| C9 | `payload.get("is_active") is not None` | La chiave `"is_active"` è presente nel `payload` | La chiave `"is_active"` è assente dal `payload` |
| C10 | `payload.get("email_notifications_enabled") is not None` | La chiave `"email_notifications_enabled"` è nel `payload` | La chiave `"email_notifications_enabled"` è assente |

| ID | Descrizione | Contesto (Stato DB/Oggetto) | Input (user_id, payload) | Condizioni Atomiche Coperte |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Conflitto Username | Utente B ("luca") esiste già. | `{"username": "luca"}` | C1a=T, C1b=T, C1c=T (Triggera 1° raise) |
| **TC-02** | Conflitto Email | Utente B ("duplicata@test.it") esiste. | `{"email": "duplicata@test.it"}` | C1a=F, C2a=T, C2b=T, C2c=T (Triggera 2° raise) |
| **TC-03** | Update Completo  | Nessun conflitto nel DB. | `{"username": "new.mario", "email": "new@test.it", "last_name": 123, "is_active": False, "role": "admin"}` | C1a=T, C1b=T, C1c=F, C2a=T, C2b=T, C2c=F, C4=T, C5=F, C6=T, C7=T |
| **TC-04** | Categoria Fallita | `_resolve_operator_category` mockato a `None`. | `{"role": "op", "category_id": 99}` | C6=T, C7=T, C8=F (Assegnazione `None`) |
| **TC-05** | Payload Minimale | Utente esistente. | `{"username": "mario.super"}` | C4=F (altri campi), C6=F, C7=F, C9=F, C10=F$ (Skip/Fallback) |
| **TC-06** | Username Identico | L'utente ha già username "mario". | `{"username": "mario"}` | C1a=T, C1b=F$ (Saltata validazione per il Short-circuit) |
| **TC-07** | Email Identica | L'utente ha già email "mario@test.it". | `{"email": "mario@test.it"}` | C1a=F, C2a=T, C2b=F$ (Saltata validazione per il Short-circuit) |
| **TC-08** | Solo Category ID | Utente esistente. | `{"category_id": 5}` | C6=F, C7=T (Attivazione primo ramo dell'OR) |

La Condition Coverage è stata ottenuta tendendo in considerazione la short-circuit evaluation, in linea con la la semantica di Python.
I 3 test (TC-06/TC-08) aggiunti rispetto a quelli individuati in precedenza (TC-01/TC-05) permettono di effettuare questo tipo di analisi, dove l'interprete interrompe la valutazione di un'espressione booleana non appena il risultato è certo.


#### 1. Valutazione con Short-Circuit 
 
#### Logica AND (Username)
**Condizione:** `if username and username != user.username and repo.get_by_username(username):`  
**Atomi:** C1a: presente, C1b: diverso, C1c: esiste nel DB.

| Test Case | C1a | C1b | C1c | Percorso di Valutazione | Esito |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **TC-01** | **T** | **T** | **T** | Valuta C1a -> C1b -> C1c | **True** (Errore) |
| **TC-03** | **T** | **T** | **F** | Valuta C1a -> C1b -> C1c | **False** (Prosegue) |
| **TC-06** | **T** | **F** | — | **Corto circuito su C1b**. C1c non viene letta. | **False** (Prosegue) |
| **TC-02** | **F** | — | — | **Corto circuito su C1a**. C1b, C1c non valutate. | **False** (Prosegue) |

#### Logica AND (Email)
**Condizione:** `if email and email != user.email and repo.get_by_email(email):`  
**Atomi:** C2a: presente, C2b: diversa, C2c: esiste nel DB.

| Test Case | C2a | C2b | C2c | Percorso di Valutazione | Esito |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **TC-02** | **T** | **T** | **T** | Valuta C2a -> C2b -> C2c | **True** (Errore) |
| **TC-03** | **T** | **T** | **F** | Valuta C2a -> C2b -> C2c | **False** (Prosegue) |
| **TC-07** | **T** | **F** | — | **Corto circuito su C2b**. C2c non viene letta. | **False** (Prosegue) |
| **TC-05** | **F** | — | — | **Corto circuito su C2a**. C2b, C2c non valutate. | **False** (Prosegue) |

#### Logica OR (Categoria)
**Condizione:** `if "category_id" in payload or payload.get("role") is not None:`  
**Atomi:** C7: ID Categoria presente, C6: Ruolo presente.

| Test Case | C7 | C6 | Percorso di Valutazione | Esito |
| :--- | :---: | :---: | :--- | :--- |
| **TC-08** | **T** | — | **Corto circuito su C7**. C6 non valutata. | **True** (Entra) |
| **TC-03** | **F** | **T** | Valuta C7 (F), poi valuta C6 (T). | **True** (Entra) |
| **TC-05** | **F** | **F** | Valuta C7 -> C6. | **False** (Salta) |

---

### Loop Coverage

Il TC-05 (payload vuoto) copre il caso in cui il corpo del ciclo (la parte dopo l'if) non viene mai eseguito. (0)

Il TC-03 (payload completo) copre il caso in cui il corpo del ciclo viene eseguito per ogni elemento della lista. (2+)

I TC-01/06 coprono il caso in cui il corpo viene eseguito solo per alcuni elementi. (1)

### Path Coverage

Dall'analisi della Path Coverage è emerso che per ottenere una copertura completa, a livello teorico, sarebbe richiesto un numero enorme di test. Per questo motivo, si è passati da una ricerca di esaustività assoluta a una strategia basata sulle classi di equivalenza.

#### 1. Calcolo dei Percorsi

La struttura a blocchi indipendenti della funzione genera un numero elevato di possibili cammini. Dall'analisi dei percorsi totali possibili si osserva:

* **Uscita anticipata:** 2 percorsi per le eccezioni iniziali (username ed email).
* **Ciclo for (4 iterazioni):** Ogni campo ha 3 stati (Assente, Presente-Stringa , Presente-Non Stringa). Combinazioni: $3^4 = 81$.
* **Blocchi Role/Category:** Circa 7 combinazioni tra presenza del ruolo, risoluzione categoria e assegnazione.
* **Campi Finali:** 2 percorsi per `is_active` e 2 per `email_notifications_enabled`.

 **Totale :** $1 (\text{User}) + 1 (\text{Email}) + (81 \times 7 \times 2 \times 2) = \mathbf{2270}$ percorsi.

 Eseguire ogni combinazione sarebbe inefficiente, poiché la maggior parte dei cammini testa interazioni tra variabili prive di correlazione.



#### 2. Ridondanza Logica e Vincoli di Raggiungibilità

L'analisi del codice rivela che la condizione `payload.get("role") is not None` viene valutata tre volte in punti distinti. Poiché queste decisioni dipendono dallo stesso identico input, sono correlate. Non è possibile percorrere cammini in cui la prima valutazione sia `True` e le successive `False`.
Questa ridondanza riduce il numero di percorsi effettivamente raggiungibili, semplificando la definizione dei test che coprono i cammini.


#### 3. Classi di Equivalenza

Al posto di valutare un test case per ciascun cammino possibile si è optato per un approccio orientato  all'Equivalence Partitioning applicato alle iterazioni e ai cammini. Questa scelta riduce la complessità a 8 test case (Quelli già valutati per la Condition Coverage).

#### Ottimizzazione:

1.  **Partitioning sulle Iterazioni:** Invece di testare le 81 combinazioni del ciclo, la logica è stata suddivisa in tre classi:
    * Corpo mai eseguito (**TC-05**).
    * Corpo eseguito per una singola iterazione (**TC-01**).
    * Esecuzione completa (**TC-03**).
2.  **Indipendenza dei Blocchi:** Poiché l'aggiornamento di un campo (es. username) non influenza la logica degli altri (es. ruolo), è possibile testare più parti del codice in contemporanea.
3.  **Test in Parallelo:** Un unico cammino (come il **TC-03**) permette di convalidare simultaneamente le classi di equivalenza di più blocchi isolati.

####  Suite di Test per la Path Coverage

Gli 8 test (**TC-01/TC-08**) garantiscono una copertura ottimale (sia per l'efficienza che per il numero di cammini percorsi), coprendo le classi di equivalenza critiche:

* **Percorsi di Interruzione (Errori):** TC-01 e TC-02.
* **Percorso Completo:** TC-03.
* **Percorso Minimale (Payload vuoto):** TC-05.
* **Percorsi di Frontiera e Fallback:** TC-04, TC-06, TC-07 e TC-08.

### Minimal Suite Test

Dall'analisi precedente emerge che la test suite minimale è costituita da 8 test.

