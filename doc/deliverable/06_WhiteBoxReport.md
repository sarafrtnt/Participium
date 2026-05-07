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

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test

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

