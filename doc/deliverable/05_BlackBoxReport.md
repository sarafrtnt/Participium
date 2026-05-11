## 1 `participium.services.auth_service.AuthService.authenticate`

Suggested test file: `test_authenticate.py`

Prototype: `authenticate(identifier: str, password: str) -> User`


### Requirement

Il sistema deve autenticare un utente tramite username o email e password (FR-01).
L’utente deve essere attivo e aver verificato la propria email per poter accedere al sistema.

In caso di credenziali non valide o condizioni non soddisfatte, il sistema deve sollevare AuthenticationError.<br>

Requirement Ref: FR-01<br>
Use Case Ref: UC-01<br>

Criterion:
- autenticazione credenziali

Predicate:
- username/email + password corretti → autenticazione riuscita
- password errata → AuthenticationError
- utente inesistente → AuthenticationError

Criterion:
- stato account

Predicate:
- utente attivo e verificato → login consentito
- utente inattivo → AuthenticationError
- email non verificata → AuthenticationError

Equivalence Classes (EC)

Per identificazione utente:
- EC1: username valido esistente
- EC2: email valida esistente
- EC3: utente inesistente
- EC4: identificatore vuoto

Per password:
- EC5: password corretta
- EC6: password errata

Per stato utente:
- EC7: utente attivo e verificato
- EC8: utente inattivo
- EC9: email non verificata

Combinations of equivalence classes

```
EC1 × EC5 × EC7
EC2 × EC5 × EC7
EC1 × EC6 × EC7
EC3 × EC5
EC1 × EC5 × EC8
EC2 × EC5 × EC9
EC4 × EC5
```
| TC-ID | identifier | password | EC covered | Expected | Fixture |
| :---- | :--------- | :------- | :--------- | :------- | :------ |
| TC1-01 | `username valido` | `corretta` | EC1, EC5, EC7 | `User` | USER_ACTIVE |
| TC1-02 | `email valido` | `corretta` | EC2, EC5, EC7 | `User` | USER_ACTIVE |
| TC1-03 | `username valido` | `errata` | EC1, EC6 | `AuthenticationError` | USER_ACTIVE |
| TC1-04 | `non esiste` | `password` | EC3 | `AuthenticationError` | Nessun utente |
| TC1-05 | `utente inattivo` | `corretta` | EC1, EC5, EC8 | `AuthenticationError` | USER_INACTIVE |
| TC1-06 | `email non verificata` | `corretta` | EC2, EC5, EC9 | `AuthenticationError` | USER_UNVERIFIED |
| TC1-07 | `` | `password` | EC4 | `AuthenticationError` | Sistema vuoto |



## 2 `participium.core.utils.parse_date`

Suggested test file: `test_parse_date.py`

Prototype: `parse_date(value: str | None) -> datetime | None`

### Requirement

Il sistema deve permettere la conversione di una stringa in formato ISO-8601 in un oggetto `datetime`.  
Se il valore fornito è vuoto oppure `None`, il sistema deve restituire `None`.  
Se il formato della data non è valido oppure rappresenta una data inesistente, il sistema deve sollevare `ValueError`.<br>


Criterion:
- presenza valore input

Predicate:
- value presente → parsing eseguito
- value == "" → ritorno `None`
- value == None → ritorno `None`

Criterion:
- validità formato ISO-8601

Predicate:
- stringa ISO valida → `datetime`
- formato non valido → `ValueError`

Criterion:
- validità calendario/data

Predicate:
- data esistente → `datetime`
- mese inesistente → `ValueError`
- giorno inesistente → `ValueError`
- data non valida per anno non bisestile → `ValueError`

Equivalence Classes (EC)

Per presenza input:
- EC1: value valido e non vuoto
- EC2: value stringa vuota
- EC3: value == None

Per formato:
- EC4: formato ISO-8601 valido
- EC5: formato non valido

Per validità data:
- EC6: data valida
- EC7: mese inesistente
- EC8: giorno inesistente
- EC9: data non valida in anno non bisestile

Combinations of equivalence classes

```
EC1 × EC4 × EC6
EC2
EC3
EC1 × EC5
EC1 × EC7
EC1 × EC8
EC1 × EC9
```

| TC-ID | value | EC covered | Expected | Fixture |
| :---- | :---- | :------- | :-----| :------ |
| TC2-01 | `"2026-04-19T11:42:00"` |  EC1, EC4, EC6 | `datetime("2026-04-19T11:42:00")` | - |
| TC2-02 | `""` | EC2 | `None` | - |
| TC2-03 | `None` | EC3 | `None` | - |
| TC2-04 | `"19-04-2026"` | EC1, EC5 |`ValueError` | - |
| TC2-05 | `"2026-13-01"` | EC1, EC7 | `ValueError` | - |
| TC2-06 | `"2023-02-29"` | EC1, EC9 | `ValueError` | - |
| TC2-07 | `"2026-04-31"` | EC1, EC8 | `ValueError` | - |
| TC2-08 | `"2026.04.19"` | EC1, EC5 |`ValueError` | - |


#### Note:
- L’implementazione utilizza datetime.fromisoformat(...) per effettuare il parsing della stringa.
- Valori None o stringhe vuote vengono gestiti tramite il controllo if not value: e producono None.
- Il metodo non effettua validazioni personalizzate: eventuali errori di parsing o date invalide dipendono direttamente dal comportamento di datetime.fromisoformat(...).
- Formati differenti da ISO-8601 (es. "19-04-2026" oppure "2026.04.19") causano ValueError.


## 3 `participium.core.status_flow.ensure_transition_allowed`

Suggested test file: `test_status_flow.py`

Prototype: `ensure_transition_allowed(current_status: ReportStatus, next_status: ReportStatus) -> bool` 

Allowed transitions:
`Pending Approval -> Pending Approval | Assigned | Rejected`;
`Assigned -> Assigned | In Progress | Suspended | Resolved`;
`In Progress -> In Progress | Suspended | Resolved`;
`Suspended -> Suspended | In Progress | Resolved`;
`Rejected -> Rejected`;
`Resolved -> Resolved`.

### Requirement

Il sistema deve verificare che la transizione di stato di una segnalazione rispetti il workflow definito dall’applicazione.  
Le transizioni consentite devono restituire `True`, incluse le self-transition (stesso stato iniziale e finale).  
Le transizioni non consentite devono sollevare `ValidationError`.<br>
Requirement Ref: FR-13 <br>
Use Case Ref: UC-15 <br>

Criterion:
- transizione consentita

Predicate:
- transizione presente nel workflow → `True`
- self-transition → `True`

Criterion:
- transizione non consentita

Predicate:
- transizione assente dal workflow → `ValidationError`


Equivalence Classes (EC)

Per transizioni valide:
- EC1: self-transition valida
- EC2: transizione valida verso stato differente

Per transizioni invalide:
- EC3: transizione non consentita dal workflow

Combinations of equivalence classes

```
EC1
EC2
EC3
```
| TC-ID | current_status | next_status | EC covered | Expected | Fixture |
| :---- | :------------- | :---------- | :--------- | :------- | :------ |
| TC3-01 | `PENDING_APPROVAL` | `PENDING_APPROVAL` | EC1 | `True` | * |
| TC3-02 | `PENDING_APPROVAL` | `ASSIGNED` | EC2 | `True` |  |
| TC3-03 | `PENDING_APPROVAL` | `REJECTED` | EC2 | `True` |  |
| TC3-04 | `PENDING_APPROVAL` | `IN_PROGRESS` | EC3 | `ValidationError` |  |
| TC3-05 | `PENDING_APPROVAL` | `RESOLVED` | EC3 | `ValidationError` |  |
| TC3-06 | `ASSIGNED` | `ASSIGNED` | EC1 | `True` |  |
| TC3-07 | `ASSIGNED` | `IN_PROGRESS` | EC2 | `True` |  |
| TC3-08 | `ASSIGNED` | `SUSPENDED` | EC2 | `True` |  |
| TC3-09 | `ASSIGNED` | `PENDING_APPROVAL` | EC3 | `ValidationError` |  |
| TC3-10 | `ASSIGNED` | `RESOLVED` | EC2 | `True` |  |
| TC3-11 | `IN_PROGRESS` | `IN_PROGRESS` | EC1 | `True` |  |
| TC3-12 | `IN_PROGRESS` | `SUSPENDED` | EC2 | `True` |  |
| TC3-13 | `IN_PROGRESS` | `RESOLVED` | EC2 | `True` |  |
| TC3-14 | `IN_PROGRESS` | `ASSIGNED` | EC3 | `ValidationError` |  |
| TC3-15 | `IN_PROGRESS` | `REJECTED` | EC3 | `ValidationError` |  |
| TC3-16 | `IN_PROGRESS` | `PENDING_APPROVAL` | EC3 | `ValidationError` |  |
| TC3-17 | `PENDING_APPROVAL` | `SUSPENDED` | EC3 | `ValidationError` |  |
| TC3-18 | `ASSIGNED` | `REJECTED` | EC3 | `ValidationError` |  |
| TC3-19 | `SUSPENDED` | `SUSPENDED` | EC1 | `True` |  |
| TC3-20 | `SUSPENDED` | `IN_PROGRESS` | EC2 | `True` |  |
| TC3-21 | `SUSPENDED` | `RESOLVED` | EC2 | `True` |  |
| TC3-22 | `SUSPENDED` | `ASSIGNED` | EC3 | `ValidationError` |  |
| TC3-23 | `SUSPENDED` | `REJECTED` | EC3 | `ValidationError` |  |
| TC3-24 | `SUSPENDED` | `PENDING_APPROVAL` | EC3 | `ValidationError` |  |
| TC3-25 | `REJECTED` | `REJECTED` | EC1 | `True` |  |
| TC3-26 | `REJECTED` | `IN_PROGRESS` | EC3 | `ValidationError` |  |
| TC3-27 | `REJECTED` | `RESOLVED` | EC3 | `ValidationError` |  |
| TC3-28 | `REJECTED` | `ASSIGNED` | EC3 | `ValidationError` |  |
| TC3-29 | `REJECTED` | `SUSPENDED` | EC3 | `ValidationError` |  |
| TC3-30 | `REJECTED` | `PENDING_APPROVAL` | EC3 | `ValidationError` |  |
| TC3-31 | `RESOLVED` | `RESOLVED` | EC1 | `True` |  |
| TC3-32 | `RESOLVED` | `IN_PROGRESS` | EC3 | `ValidationError` |  |
| TC3-33 | `RESOLVED` | `REJECTED` | EC3 | `ValidationError` |  |
| TC3-34 | `RESOLVED` | `ASSIGNED` | EC3 | `ValidationError` |  |
| TC3-35 | `RESOLVED` | `SUSPENDED` | EC3 | `ValidationError` |  |
| TC3-36 | `RESOLVED` | `PENDING_APPROVAL` | EC3 | `ValidationError` |  |
| TC3-37 | `None` | `None` | EC3 (out-of-domain) | `True` | - |


#### Note:
- Per tutti i test cases si assume che la fixture preveda l'esistenza di un report.
- L’implementazione corrente non gestisce esplicitamente valori `None` come stati validi del workflow: 
  - il caso `None → None` viene considerato una self-transition e restituisce `True` per effetto del controllo `current_status == next_status`;
  - transizioni che coinvolgono `None` con valori diversi, non sono previste dal modello di dominio e risultano, quindi,  fuori specifica.

## 4 `participium.services.report_service.ReportService.create_report`

Suggested test file: `test_create_report.py`

Prototype: `create_report(reporter: User, category_id: int | str | None, title: str | None, description: str | None, latitude: float | str | None, longitude: float | str | None, photos: list[FileStorage], is_anonymous: bool = False) -> Report`

### Requirement

Il sistema deve consentire la creazione di una nuova segnalazione, eventualmente contrassegnata come anonima (FR-09) da parte di un cittadino autenticato (FR-06).  
La segnalazione deve essere associata a una categoria valida e attiva, contenere titolo, descrizione, coordinate valide, e almeno una foto valida, fino a un massimo di 3 (FR-07).  
Il sistema deve creare il report con stato iniziale `PENDING_APPROVAL`.  
In presenza di dati mancanti o non validi il sistema deve sollevare `ValidationError`.<br>

Requirement Ref: FR-06, FR-07, FR-09 <br> 
Use Case Ref: UC-04<br>

Criterion:
- validità categoria

Predicate:
- categoria esistente e attiva → report creato
- categoria inesistente → `ValidationError`
- categoria inattiva (`is_active=False`) → `ValidationError`
- category_id nullo/non convertibile → `ValidationError`

Criterion:
- validità contenuti testuali

Predicate:
- title e description presenti → report creato
- title mancante → `ValidationError`
- description mancante → `ValidationError`

Criterion:
- validità coordinate

Predicate:
- latitude e longitude presenti e convertibili in `float` → report creato
- latitude/longitude mancanti → `ValidationError`
- latitude/longitude non numeriche → `ValidationError`

Criterion:
- validità foto

Predicate:
- almeno una foto valida → report creato
- nessuna foto → `ValidationError`
- foto senza filename valido → `ValidationError`
- più di 3 foto valide → `ValidationError`


Equivalence Classes (EC)

Per categoria:
- EC1: categoria valida ed attiva
- EC2: categoria nulla
- EC3: categoria non convertibile
- EC4: categoria inesistente
- EC5: categoria inattiva

Per contenuti testuali:
- EC6: titolo e descrizione validi
- EC7: titolo mancante
- EC8: descrizione mancante
- EC9: titolo e descrizione mancanti

Per coordinate:
- EC10: coordinate valide
- EC11: latitude mancante
- EC12: longitude mancante
- EC13: latitude e longitude mancanti
- EC14: latitude non numerica
- EC15: longitude non numerica
- EC16: latitude e longitude non numeriche

Per foto:
- EC17: set foto valido
- EC18: nessuna foto
- EC19: foto prive di filename valido
- EC20: più di 3 foto valide


Combinations of equivalence classes

```
EC1 × EC6 × EC10 × EC17
EC2 × EC6 × EC10 × EC17
EC3 × EC6 × EC10 × EC17
EC4 × EC6 × EC10 × EC17
EC5 × EC6 × EC10 × EC17
EC1 × EC7 × EC10 × EC17
EC1 × EC8 × EC10 × EC17
EC1 × EC9 × EC10 × EC17
EC1 × EC6 × EC11 × EC17
EC1 × EC6 × EC12 × EC17
EC1 × EC6 × EC13 × EC17
EC1 × EC6 × EC14 × EC17
EC1 × EC6 × EC15 × EC17
EC1 × EC6 × EC16 × EC17
EC1 × EC6 × EC10 × EC18
EC1 × EC6 × EC10 × EC19
EC1 × EC6 × EC10 × EC20
```

| TC-ID | reporter | category_id | title | description | latitude | longitude | photos | is_anonymous | EC covered | Expected | Fixture |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC4-01 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | `True` | EC1, EC6, EC10, EC17 | `Report` | `VALID_CATEGORY` |
| TC4-02 | `VALID_REPORTER` | `None` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | `True` | EC2, EC6, EC10, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-03 | `VALID_REPORTER` | `"abc"` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | `True` | EC3, EC6, EC10, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-04 | `VALID_REPORTER` | `999` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | `True` | EC4, EC6, EC10, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-05 | `VALID_REPORTER` | `2` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | `True` | EC5, EC6, EC10, EC17 | `ValidationError` | `INACTIVE_CATEGORY` |
| TC4-06 | `VALID_REPORTER` | `1` | `None` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | `True` | EC1, EC7, EC10, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-07 | `VALID_REPORTER` | `1` | `"Title"` | `None` | `1.0` | `1.0` | `[VALID_PHOTO]` | `True` | EC1, EC8, EC10, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-08 | `VALID_REPORTER` | `1` | `None` | `None` | `1.0` | `1.0` | `[VALID_PHOTO]` | `True` | EC1, EC9, EC10, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-09 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `None` | `1.0` | `[VALID_PHOTO]` | `True` | EC1, EC6, EC11, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-10 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `1.0` | `None` | `[VALID_PHOTO]` | `True` | EC1, EC6, EC12, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-11 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `None` | `None` | `[VALID_PHOTO]` | `True` | EC1, EC6, EC13, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-12 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `"abc"` | `1.0` | `[VALID_PHOTO]` | `True` | EC1, EC6, EC14, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-13 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `1.0` | `"abc"` | `[VALID_PHOTO]` | `True` | EC1, EC6, EC15, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-14 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `"abc"` | `"abc"` | `[VALID_PHOTO]` | `True` | EC1, EC6, EC16, EC17 | `ValidationError` | `VALID_CATEGORY` |
| TC4-15 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[]` | `True` | EC1, EC6, EC10, EC18 | `ValidationError` | `VALID_CATEGORY` |
| TC4-16 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `1.0` | `1.0` | `INVALID_SET_PHOTO_NO_FILENAME` | `True` | EC1, EC6, EC10, EC19 | `ValidationError` | `VALID_CATEGORY` |
| TC4-17 | `VALID_REPORTER` | `1` | `"Title"` | `"Description"` | `1.0` | `1.0` | `INVALID_SET_PHOTO_TOO_MANY` | `True` | EC1, EC6, EC10, EC20 | `ValidationError` | `VALID_CATEGORY` |

#### Fixture:
Per i test è necessario predisporre:
- VALID_REPORTER: utente valido autenticato
- VALID_CATEGORY: categoria esistente con is_active=True
- INACTIVE_CATEGORY: categoria esistente con is_active=False
- VALID_PHOTO: FileStorage con filename valido
- INVALID_PHOTO: FileStorage con filename=None

#### Note:
- La validazione della categoria dipende dall’esistenza della categoria nel repository e dal valore dell’attributo is_active.
- L’implementazione converte category_id tramite int(category_id); valori non convertibili generano ValidationError.
- Le coordinate vengono convertite tramite float(...); valori non numerici generano ValidationError.
- Una foto è considerata valida solo se presente e con filename valorizzato.
- Il sistema consente al massimo 3 foto valide per report.
- Il report viene creato automaticamente con stato iniziale PENDING_APPROVAL.


## 5 `participium.services.report_service.ReportService.update_status`

Suggested test file: `test_update_status.py`

Prototype: `update_status(report_id: int, operator: User, next_status_value: str, note: str | None = None) -> Report`

### Requirement

Il sistema deve permettere agli operatori autorizzati (ruolo OPERATOR o ADMIN)di aggiornare lo stato di una segnalazione (FR-13). Il sistema deve convalidare che la transizione sia permessa richiamando la logica di ensure_transition_allowed. Se lo stato viene impostato su REJECTED, è obbligatorio fornire una nota descrittiva (FR-19). Se il report non esiste, deve sollevare NotFoundError. <br>

Requirement Ref: FR-13, FR-19 <br>
Use Case Ref: UC-15, UC-17, UC-18, UC-19, UC-20 <br>

Criterion:
- ruolo dell'operatore (operator)

Predicate:
- operator.role in {Role.OPERATOR o Role.ADMIN} → valido
- operator.role == Role.CITIZEN → invalido (AuthorizationError)

Criterion:
- logica di transizione (stato attuale del report vs next_status_value)

Predicate:
- la transizione tra lo stato persistito e quello richiesto è ammessa dal grafo degli stati → valido
- la transizione viola le regole di progressione (es.ritorno da uno stato terminale) → invalido (ValidationError)

Criterion: 
- presenza della nota per stato REJECTED (FR-19)

Predicate: 
- next_status_value == REJECTED AND note non vuota → valido
- next_status_value == REJECTED AND note assente o stringa vuota  → invalido (ValidationError)

Criterion: 
- esistenza della segnalazione (report_id)

Predicate: 
- report_id esistente nel database → valido
- report_id non esistente → invalido (NotFoundError)

Criterion:
- competenza per categoria 

Predicate:
- operator.category_id == report.category_id (o role == ADMIN) → valido
- operator.category_id != report.category_id → invalido (AuthorizationError)

Criterion:
- validità formale dello stato richiesto (next_status_value)

Predicate:
- next_status_value appartiene ai valori dell'Enum ReportStatus → valido
- next_status_value non appartiene all'Enum (es. stringa inventata) → invalido (ValidationError)

Equivalence Classes (EC)

Per ruolo operatore:
- EC1: utente autorizzato (OPERATOR / ADMIN)
- EC2: utente non autorizzato (CITIZEN)

Per logica transizione:
- EC3: transizione valida secondo la macchina a stati
- EC4: transizione negata (es. tentativo di riaprire un report RESOLVED)

Per nota di rifiuto:
- EC5: stato != REJECTED (nota opzionale)
- EC6: stato == REJECTED con nota valida fornita (stringa non vuota)
- EC7: stato == REJECTED con nota assente o vuota.

Per esistenza report:
- EC8: report_id presente a sistema
- EC9: report_id inesistente o report_id < 0

Per competenza categoria:
- EC10: categoria operatore corrispondente a quella del report (o utente ADMIN)
- EC11: categoria operatore non corrispondente

Per validità formale dello stato:
- EC12: next_status_value è una stringa di stato valida
- EC13: next_status_value è una stringa non valida o non presente nell'Enum

Combinations of equivalence classes

Poiché il comportamento dipende sia dall'input che dallo stato caricato dal database, le combinazioni sono:

```
EC1 × EC8 × EC12 × EC3 × EC5 × EC10
EC1 × EC8 × EC12 × EC3 × EC6 × EC10
EC1 × EC8 × EC12 × EC3 × EC7 × EC10
EC1 × EC8 × EC12 × EC4 × EC10
EC1 × EC9
EC2 × EC8
EC1 × EC8 × EC12 × EC3 × EC11
EC1 × EC8 × EC13
```

| TC-ID | report_id | operator | next_status_value | note | EC covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TC5-1 | `101` | `User(role=Role.ADMIN)` | `ReportStatus.ASSIGNED` | `"In carico"` | EC1, EC8, EC12, EC3, EC5, EC10 | `Report` | Report#101 in PENDING_APPROVAL |
| TC5-2 | `101` | `User(role=Role.OPERATOR, operator.category_id=1)` | `ReportStatus.REJECTED` | `"Documentazione insufficiente"` | EC1, EC8, EC12, EC3, EC6, EC10 | `Report` | Report#101 (cat.1) in PENDING_APPROVAL |
| TC5-3 | `101` | `User(role=Role.OPERATOR, operator.category_id=1)` | `ReportStatus.REJECTED` | `None` | EC1, EC8, EC12, EC3, EC7, EC10 | `ValidationError` | Report#101 in PENDING_APPROVAL |
| TC5-4 | `102` | `User(role=Role.OPERATOR, operator.category_id=1)` | `ReportStatus.ASSIGNED` | `"Reset"` | EC1, EC8, EC12, EC4, EC10 | `ValidationError` | Report#102 in RESOLVED |
| TC5-5 | `101` | `User(role=Role.CITIZEN)` | `ReportStatus.ASSIGNED` | `"Errore"` | EC2, EC8 | `AuthorizationError` | Report#101 in PENDING_APPROVAL |
| TC5-6 | `999` | `User(role=Role.OPERATOR)` | `ReportStatus.ASSIGNED` | `"Test"` | EC1, EC9 | `NotFoundError` | ID non presente |
| TC5-7 | `101` | `User(role=Role.OPERATOR, operator.category_id=1)` | `ReportStatus.ASSIGNED` | `"Test"` | EC1, EC8, EC12, EC3, EC11 | `AuthorizationError` | Report#101 (cat.1) in PENDING_APPROVAL |
| TC5-8 | `101` | `User(role=Role.OPERATOR, operator.category_id=1)` | `"pippo_stato_inventato"` | `"Test"` | EC1, EC8, EC13 | `ValidationError` | Report#101 in PENDING_APPROVAL |


#### Note:
- Le classi EC9 (ID inesistente) e EC2 (Operatore non autorizzato) sono considerate "bloccanti": qualora queste condizioni si verifichino, il sistema interrompe l'esecuzione sollevando rispettivamente un NotFoundError o un AuthorizationError. In questi scenari, la validazione delle altre classi (come la correttezza della transizione o la presenza della nota) non viene eseguita, rendendo superfluo il test delle loro combinazioni.

- La colonna Fixture indica la pre-condizione necessaria nel database affinché il test sia significativo. Questo è fondamentale per le classi EC3 (transizione valida) e EC4 (transizione negata): la logica di update_status non riceve lo stato corrente come parametro, ma lo recupera dal database. Pertanto, i test vengono eseguiti manipolando preventivamente lo stato di partenza del report nel sistema (es. impostando il report in PENDING_APPROVAL o RESOLVED) prima di invocare il comando di aggiornamento.

- Il criterio di competenza per categoria (EC10, EC11) modella il vincolo per cui un OPERATOR può gestire solo segnalazioni appartenenti alla propria categoria (competenza territoriale/funzionale). La classe EC10 include sia il caso di corrispondenza tra category_id dell'operatore e del report, sia il caso del ruolo ADMIN, il quale possiede privilegi globali e scavalca nativamente il controllo di categoria. La classe EC11 rappresenta invece il caso di mismatch tra operator.category_id e report.category_id, che deve produrre AuthorizationError.

Boundary: Autorizzazione (ruolo)

Testiamo il confine tra il ruolo cittadino (non autorizzato) e operatore (autorizzato).

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-1 | `101` | `User(role=Role.OPERATOR)` | `ReportStatus.ASSIGNED` | `None` | Exact boundary (Min authorized) | `Report` | Report#101 in PENDING_APPROVAL |
| TCB5-2 | `101` | `User(role=Role.ADMIN)` | `ReportStatus.ASSIGNED` | `None` | Upper boundary (Max authorized) | `Report` | Report#101 in PENDING_APPROVAL |
| TCB5-3 | `101` | `User(role=Role.CITIZEN)` | `ReportStatus.ASSIGNED` | `None` | Immediately below (Unauthorized) | `AuthorizationError` | Report#101 in PENDING_APPROVAL |

Boundary: Validazione della nota obbligatoria (FR-19)

Testiamo il limite della stringa note quando lo stato è REJECTED.

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-4 | `101` | `User(role=Role.OPERATOR)` | `ReportStatus.REJECTED` | `"A"` | Exact boundary (min length 1) | Report | Report#101 in PENDING_APPROVAL |
| TCB5-5 | `101` | `User(role=Role.OPERATOR)` | `ReportStatus.REJECTED` | `""` | Immediately below (empty string) | `ValidationError` | Report#101 in PENDING_APPROVAL |


#### Nota:
Il caso " " (solo whitespace) non viene modellato come boundary invalidante poiché l'implementazione corrente lo considera valido.


Boundary: esistenza del Report (report_id)

Testiamo il confine dell'ID nel database.

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-6 | `1` | `User(role=Role.OPERATOR)` | `ReportStatus.ASSIGNED` | `None` | Exact boundary (Min valid ID) | `Report` | Report#1 esistente |
| TCB5-7 | `0` | `User(role=Role.OPERATOR)` | `ReportStatus.ASSIGNED` | `None` | Immediately below (Invalid ID) | `NotFoundError` | - |


## 6 `participium.services.report_service.ReportService.list_public_reports`

Suggested test file: `test_public_reports.py`

Prototype: `list_public_reports(category_id: int | None = None, status: ReportStatus | None = None, date_from: datetime | None = None, date_to: datetime | None = None, sort: str = "desc") -> list[Report]`

### Requirement

Il sistema deve fornire filtri di ricerca per categoria, stato della segnalazione e intervallo temporale di inserimento (FR-11). <br>

Requirement Ref: FR-11 <br>
Use Case Ref: UC-06 <br>

Criterion:
- filtraggio per categoria

Predicate:
- category_id fornito → vengono richiesti solo report della categoria specificata
- category_id == None → nessun filtro categoria applicato

Criterion:
- filtraggio per stato

Predicate:
- status fornito → vengono richiesti solo report con quello stato
- status == None → nessun filtro stato applicato

Criterion:
- filtraggio temporale

Predicate:
- date_from/date_to forniti → vengono richiesti solo report rientranti nei limiti temporali specificati
- date_from/date_to == None → nessun filtro temporale applicato

Criterion:
- ordinamento risultati

Predicate:
- sort == "asc" → ordinamento crescente  
- sort == "desc" → ordinamento decrescente 
- sort omesso → applicazione del default "desc"

Criterion:
- presenza risultati

Predicate:
- esistono report compatibili con i filtri → ritorna list[Report] popolata
- nessun report compatibile → ritorna lista vuota []

Equivalence Classes (EC)

Per filtri categoria/stato:
- EC1: filtri assenti
- EC2: filtro category_id applicato
- EC3: filtro status applicato
- EC4: filtri category_id e status applicati contemporaneamente

Per intervallo temporale:
- EC5: date_from/date_to assenti
- EC6: date_from/date_to presenti

Per ordinamento:
- EC7: sort="asc"
- EC8: sort="desc"
- EC9: sort omesso (default)

Per risultati:
- EC10: presenza di match
- EC11: nessun match

Combinations of equivalence classes

```
EC1 × EC5 × EC9 × EC10
EC2 × EC5 × EC8 × EC10
EC3 × EC5 × EC8 × EC10
EC4 × EC6 × EC7 × EC10
EC4 × EC5 × EC8 × EC11
```


| TC-ID | category_id | status | date_from | date_to | sort | EC covered | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ | :-------|
| TC6-1 | `None` | `None`  |  `None` | `None` | `None`  | EC1 × EC5 × EC9 × EC10 | `list[Report]`  | Report pubblici presenti |
| TC6-2 | `1` |  `None`  | `None`   | `None`  | `"desc"`  | EC2 × EC5 × EC8 × EC10 | `list[Report]`  | Report Cat#1 presenti |
| TC6-3 | `None` | `ReportStatus.ASSIGNED`  | `None`  | `None`  | `"desc"`  | EC3 × EC5 × EC8 × EC10 | `list[Report]` | Report ASSIGNED presenti |
| TC6-4 | `1` | `ReportStatus.ASSIGNED`  | `2026-01-01`  | `2026-01-31` | `"asc"`  | EC4 × EC6 × EC7 × EC10 | `list[Report]` | Match presenti |
| TC6-5 | `999` | `ReportStatus.RESOLVED`  | `None`  | `None` | `"desc"`  | EC4, EC5, EC8, EC11 | `[]` | Nessun match nel DB |

Boundary: Intervallo temporale (date_from, date_to)

Testiamo il limite esatto in cui la data di inizio e la data di fine coincidono, ed equivalgono all'istante preciso di creazione di un report.


| TC-ID | category_id | status | date_from | date_to | sort | Boundary covered | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ | :-------|
| TCB6-1 | `None` | `None`  | `2026-01-20`  | `2026-01-20` | `"desc"`  | Exact boundary (date_from == date_to) | `list[Report]` | Report con created_at == 2026-01-20 |

Boundary: Ordinamento (sort string)

Testiamo il comportamento di fallback del sistema quando riceve una stringa di ordinamento imprevista (né asc né desc). Poiché il codice implementa reverse = sort == "desc", qualsiasi altra stringa viene interpretata come reverse=False (comportamento "asc").

| TC-ID | category_id | status | date_from | date_to | sort | Boundary covered | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ | :-------|
| TCB6-1 | `None` | `None`  | `None`  | `None` | `"pippo"`  | Invalid sort string (fallback to asc) | `list[Report]` | Report pubblici presenti |



## 7 `participium.services.messaging_service.MessagingService.send_message`

Suggested test file: `test_send_message.py`

Prototype: `send_message(report: Report, sender: User, body: str) -> Message`

### Requirement

Il sistema deve permettere l’invio di messaggi all’interno di un thread associato a una segnalazione (FR-15).
Il sistema deve verificare che l’utente abbia i permessi necessari per accedere al thread prima di consentire l’invio del messaggio. Il corpo del messaggio deve essere non vuoto e non composto esclusivamente da spazi vuoti (whitespace) dopo l'operazione di trimming. Infine, il sistema deve essere in grado di risolvere univocamente un destinatario (recipient) per il messaggio. Se il report è incompleto e non permette di identificare il destinatario, il messaggio viene rifiutato.<br>

Requirement Ref: FR-15<br> 
Use Case Ref: UC-21<br>

Criterion:
- accesso al thread (permessi del mittente)

Predicate:
- sender è CITIZEN e sender.id == report.reporter_id (proprietario) → valido
- sender è OPERATOR e sender.category_id == report.category_id → valido
- sender è ADMIN (accesso globale) → valido
- qualunque altro caso (cittadino estraneo, operatore di altra categoria) → invalido (AuthorizationError)

Criterion:
- validazione formale del corpo del messaggio (body)

Predicate:
- body.strip() non è una stringa vuota → valido
- body è una stringa vuota ("") o contiene solo spazi ("   ") → invalido (ValidationError)

Criterion:
- risolubilità del destinatario (integrità del report)

Predicate:
- Esiste una controparte valida a cui recapitare il messaggio → valido
- Il mittente è un cittadino ma il report non ha category_id (nessun operatore a cui inviare) → invalido (ValidationError)
- Il mittente è un operatore/admin ma il report non ha reporter_id (nessun cittadino a cui inviare) → invalido (ValidationError)

Equivalence Classes (EC)

Per accesso thread:
- EC1: CITIZEN proprietario del report
- EC2: OPERATOR con categoria corrispondente
- EC3: ADMIN (accesso globale)
- EC4: utente non autorizzato (CITIZEN estraneo)
- EC5: utente non autorizzato (OPERATOR fuori competenza)

Per validazione body:
- EC6: body valido (testo significativo)
- EC7: body invalido (stringa vuota "")
- EC8: body invalido (stringa di soli spazi "   ")

Per validità report (risolubilità destinatario):
- EC9: report valido (reporter_id e category_id presenti)
- EC10: report invalido (manca category_id)
- EC11: report invalido (manca reporter_id)

Combinations of equivalence classes

```
EC1 × EC6 × EC9
EC2 × EC6 × EC9
EC3 × EC6 × EC9
EC4 × EC6 × EC9
EC5 × EC6 × EC9
EC1 × EC7 × EC9
EC1 × EC8 × EC9
EC4 × EC6 × EC10
EC4 × EC6 × EC11
EC1 × EC6 × EC10
EC3 × EC6 × EC11
```

| TC-ID | report | sender | body | EC covered | Expected |
| :---- | :----- | :----- | :--- | :--------- | :------- |
| TC7-1 | `VALID_REPORT` | `CITIZEN_AUTHOR` | `VALID_BODY` | EC1, EC6, EC9 | `Message` |
| TC7-2 | `VALID_REPORT` | `OPERATOR_GREEN` | `VALID_BODY` | EC2, EC6, EC9 | `Message` |
| TC7-3 | `VALID_REPORT` | `ADMIN_USER` | `VALID_BODY` | EC3, EC6, EC9 | `Message` |
| TC7-4 | `VALID_REPORT` | `CITIZEN_STRANGER` | `VALID_BODY` | EC4, EC6, EC9 | `AuthorizationError` |
| TC7-5 | `VALID_REPORT` | `OPERATOR_LIGHTS` | `VALID_BODY` | EC5, EC6, EC9 | `AuthorizationError` |
| TC7-6 | `VALID_REPORT` | `CITIZEN_AUTHOR` | `""` | EC1, EC7, EC9 | `ValidationError` |
| TC7-7 | `VALID_REPORT` | `CITIZEN_AUTHOR` | `"   "` | EC1, EC8, EC9 | `ValidationError` |
| TC7-8 | `REPORT_NO_CAT` | `CITIZEN_STRANGER` | `VALID_BODY` | EC4, EC6, EC10 | `AuthorizationError` |
| TC7-9 | `REPORT_NO_REP` | `CITIZEN_STRANGER` | `VALID_BODY` | EC4, EC6, EC11 | `AuthorizationError` |
| TC7-10 | `REPORT_NO_CAT` | `CITIZEN_AUTHOR` | `VALID_BODY` | EC1, EC6, EC10 | `ValidationError` |
| TC7-11 | `REPORT_NO_REP` | `ADMIN_USER` | `VALID_BODY` | EC3, EC6, EC11 | `ValidationError` |

#### Note:
- Ruoli: `CITIZEN_AUTHOR` (id=1) è l'autore del `VALID_REPORT` (reporter_id=1). `OPERATOR_GREEN` condivide la `category_id=1` con il report. `CITIZEN_STRANGER` e `OPERATOR_LIGHTS` simulano tentativi di intrusione in un thread altrui.
- Integrità del Report: `REPORT_NO_CAT` non possiede categoria (impedendo la risoluzione di un operatore ricevente quando scrive il cittadino, TC7-10). `REPORT_NO_REP` non possiede reporter (impedendo la risoluzione del cittadino ricevente quando scrive l'Admin, TC7-11). 
- Priorità dei controlli (TC7-8 e TC7-9): pur utilizzando report incompleti (EC10 e EC11), le chiamate con mittente non autorizzato (EC4) scartano la richiesta per `AuthorizationError` a monte. Il sistema interrompe l'esecuzione per violazione di sicurezza prima di valutare la risolubilità del destinatario.


## 8 `participium.core.security.verify_password`

Suggested test file: `test_verify_password.py`

Prototype: `verify_password(password: str, password_hash: str) -> bool`

### Requirement

Il sistema deve verificare la correttezza delle credenziali dell’utente confrontando una password in chiaro con il relativo hash salvato nel sistema.  
La verifica deve utilizzare un algoritmo sicuro di password hashing e non deve mai esporre informazioni sul motivo del fallimento.<br>

Requirement Ref: FR-02<br> 
Use Case Ref: UC-02<br> 

Criterion:
- correttezza password

Predicate:
- password corrisponde all’hash → True
- password non corrisponde all’hash → False

Criterion:
- validità hash

Predicate:
- password_hash valido → verifica eseguita normalmente
- password_hash non valido → False (nessuna eccezione propagata)

Criterion:
- gestione input vuoti

Predicate:
- password "" → trattata come password non valida → False

Equivalence Classes (EC)

Per password:
- EC1: password corretta
- EC2: password errata
- EC3: password vuota

Per hash:
- EC4: hash valido
- EC5: hash non valido

Combinations of equivalence classes
```
EC1 × EC4
EC2 × EC4
EC3 × EC4
EC1 × EC5
```

| TC-ID | password | password_hash | EC covered | Expected | Fixture |
| :---- | :------- | :------------ | :--------- | :------- | :------ |
| TC8-1 | `"corretta"` | hash valido | EC1 × EC4 | `True` | hash generato da password reale |
| TC8-2 | `"errata"` | hash valido | EC2 × EC4 | `False` | hash generato da password reale |
| TC8-3 | `""` | hash valido | EC3 × EC4 | `False` | hash generato da password reale |
| TC8-4 | `"corretta"` | `"INVALID"` | EC1 × EC5 | `False` | hash non valido |


#### Note:

- La funzione non solleva eccezioni in caso di hash non valido, ma ritorna semplicemente `False`.
- Le password vuote vengono trattate come non valide ma senza validazione esplicita di formato.


## 9 `participium.services.notification_service.NotificationService.create_notification`

Suggested test file: `test_create_notification.py`

Prototype: `create_notification(user: User | None, notification_type: NotificationType, title: str, body: str, report: Report | None = None) -> Notification | None`

### Requirement

Il sistema deve permettere la creazione di notifiche associate opzionalmente a una segnalazione (FR-14).  
Se il destinatario (`user`) non è presente, la notifica non deve essere creata.  
Quando le notifiche email sono abilitate per l’utente, il sistema deve tentare l’invio dell’email tramite il gateway configurato. Eventuali errori di consegna email non devono interrompere la creazione della notifica, ma devono essere gestiti internamente tramite logging.<br>

Requirement Ref: FR-14<br>
Use Case Ref: UC-16<br>

Criterion:
- presenza destinatario (`user`)

Predicate:
- user presente → notifica creata
- user == None → ritorno `None`

Criterion:
- associazione al report

Predicate:
- report presente → `notification.report_id` impostato
- report == None → `notification.report_id == None`

Criterion:
- invio notifiche email

Predicate:
- user.email_notifications_enabled == True → tentativo invio email
- user.email_notifications_enabled == False → nessun invio email

Criterion:
- gestione errori email gateway

Predicate:
- email_gateway.send(...) eseguito correttamente → notifica creata
- email_gateway.send(...) solleva Exception → errore gestito internamente e notifica comunque creata

Criterion:
- contenuto title/body

Predicate:
- title/body presenti → valido
- title/body stringhe vuote → valido (nessuna validazione applicata)

Equivalence Classes (EC)

Per destinatario:
- EC1: user presente
- EC2: user assente (`None`)

Per report:
- EC3: report presente
- EC4: report assente

Per notifiche email:
- EC5: email notifications abilitate
- EC6: email notifications disabilitate

Per email gateway:
- EC7: invio email completato correttamente
- EC8: eccezione durante invio email

Per contenuto title/body:
- EC9: title/body presenti 
- EC10: title vuoto
- EC11: body vuoto

Combinations of equivalence classes

```
EC2
EC1 × EC3 × EC5 × EC7 × EC9
EC1 × EC4 × EC5 × EC7 × EC9
EC1 × EC4 × EC5 × EC7 × EC10
EC1 × EC4 × EC5 × EC7 × EC11
EC1 × EC4 × EC6 × EC7 × EC9
EC1 × EC4 × EC5 × EC8 × EC9
```

| TC-ID | user | notification_type | title | body | report | EC covered | Expected | Fixture |
| :---- | :--- | :---------------- | :---- | :--- | :----- | :--------- | :------- | :------ |
| TC9-1 | `None` | `NotificationType.SYSTEM` | `"Creazione Account"` | `"Creazione account avvenuta"` | `None` | EC2 | `None` | - |
| TC9-2 | `user1` | `NotificationType.STATUS_CHANGE` | `"Aggiornamento Stato"` | `"Stato segnalazione aggiornato"` | `report1` | EC1, EC3, EC5, EC7, EC9 | `Notification` | `user1`, `report1` esistenti |
| TC9-3 | `user1` | `NotificationType.MESSAGE` | `"Nuovo Messaggio"` | `"Aggiornamento conversazione"` | `None` | EC1, EC4, EC5, EC7, EC9 | `Notification` | `user1` esistente |
| TC9-4 | `user1` | `NotificationType.MESSAGE` | `""` | `"Aggiornamento conversazione"` | `None` | EC1, EC4, EC5, EC7, EC10 | `Notification` | `user1` esistente |
| TC9-5 | `user1` | `NotificationType.MESSAGE` | `"Nuovo Messaggio"` | `""` | `None` | EC1, EC4, EC5, EC7, EC11 | `Notification` | `user1` esistente |
| TC9-6 | `user2` | `NotificationType.MESSAGE` | `"Test"` | `"Body"` | `None` | EC1, EC4, EC6, EC7, EC9 | `Notification` | `user2` con email_notifications_enabled=False |
| TC9-7 | `user1` | `NotificationType.MESSAGE` | `"Test"` | `"Body"` | `None` | EC1, EC4, EC5, EC8, EC9 | `Notification` | email gateway che solleva Exception |

#### Note:
- L’implementazione corrente non applica validazioni formali sui campi `title` e `body`. Pertanto stringhe vuote (`""`) sono considerate input validi e la notifica viene comunque creata.
- Eventuali eccezioni durante l’invio email vengono intercettate internamente tramite `try/except` e registrate tramite `logger.exception(...)`. Il metodo non propaga l’errore al chiamante.
- La creazione della notifica dipende esclusivamente dalla presenza di `user`: se `user == None`, il metodo termina immediatamente restituendo `None`.
- Il flag `is_read` viene inizializzato automaticamente a `False` per ogni nuova notifica.
- Il TC9-7 rappresenta un exceptional behavior relativo al fallimento del gateway email. Il sistema intercetta l’errore e prosegue la creazione della notifica senza propagare l’eccezione.



## 10 `participium.services.user_service.UserService.update_profile`

Suggested test file: `test_update_profile.py`

Prototype: `update_profile(user: User, username: str | None = None, first_name: str | None = None, last_name: str | None = None, email_notifications_enabled: bool | None = None, profile_picture: FileStorage | None = None) -> User`

### Requirement
Il sistema deve permettere a un cittadino registrato di gestire preferenze per la personalizzazione del proprio account (username, foto profilo) e di abilitare o disabilitare le notifiche via email (FR-03, FR-05). 
Il sistema deve verificare che il nuovo username non sia già utilizzato da un altro account, e se viene caricata un’immagine profilo valida, il sistema deve salvarne il percorso nel profilo utente.<br>

Requirement Ref: FR-03, FR-05<br> 
Use Case Ref: UC-03<br>

Criterion:
- unicità dello username

Predicate:
- username non presente nel sistema → valido
- username già associato ad altro utente → invalido (ValidationError)
- username uguale a quello corrente dell’utente → valido
- username == "" → nessuna modifica applicata
- username composto solo da whitespace → valido dopo trim (risultato stringa vuota)

Criterion:
- aggiornamento campi anagrafici

Predicate:
- first_name valorizzato → aggiornamento first_name
- last_name valorizzato → aggiornamento last_name
- first_name/last_name == None → nessuna modifica applicata

Criterion:
- aggiornamento preferenze notifiche

Predicate:
- email_notifications_enabled == True → notifiche abilitate
- email_notifications_enabled == False → notifiche disabilitate
- email_notifications_enabled == None → nessuna modifica applicata

Criterion:
- gestione immagine profilo

Predicate:
- profile_picture presente con filename valido → salvataggio immagine e aggiornamento del profile_picture_path
- profile_picture == None → nessun aggiornamento immagine

Criterion:
- assenza modifiche

Predicate:
- tutti i parametri opzionali == None → profilo restituito invariato


Equivalence Classes (EC)

Per username:
- EC1: username nuovo e disponibile
- EC2: username già utilizzato da altro account
- EC3: username identico a quello corrente
- EC4: username stringa vuota ""
- EC5: username composto solo da whitespace " "

Per aggiornamento dati anagrafici:
- EC6: aggiornamento first_name e/o last_name
- EC7: nessun aggiornamento anagrafico

Per notifiche email:
- EC8: email_notifications_enabled=True
- EC9: email_notifications_enabled=False
- EC10: email_notifications_enabled=None

Per immagine profilo:
- EC11: profile_picture presente
- EC12: profile_picture assente

Per modifiche globali:
- EC13: almeno un campo modificato
- EC14: nessuna modifica richiesta


Combinations of equivalence classes

```
EC1 × EC6 × EC8 × EC11 × EC13
EC6 × EC10 × EC12 × EC13
EC2
EC14
EC3 × EC7 × EC10 × EC12 × EC13
EC4 × EC7 × EC10 × EC12 × EC13
EC5 × EC7 × EC10 × EC12 × EC13
EC7 × EC9 × EC11 × EC13
```

| TC-ID | user | username | first_name | last_name | email_notifications_enabled | profile_picture | EC covered | Expected | Fixture |
| :---- | :--- | :------- | :--------- | :-------- | :-------------------------- | :-------------- | :--------- | :------- | :------ |
| TC10-01 | `user1` | `"nuovo.nome"` | `"Mario"` | `"Rossi"` | `True` | `FileStorage(filename="av.png")` | EC1, EC6, EC8, EC11, EC13 | `User` aggiornato | `user1` esistente |
| TC10-02 | `user1` | `None` | `"SoloNome"` | `None` | `None` | `None` | EC6, EC10, EC12, EC13 | `User` (solo nome cambiato) | `user1` esistente |
| TC10-03 | `user1` | `"user2.preso"` | `None` | `None` | `None` | `None` | EC2 | `ValidationError` | `user1`, `user2` esistenti |
| TC10-04 | `user1` | `None` | `None` | `None` | `None` | `None` | EC14 | `User` invariato | `user1` esistente |
| TC10-05 | `user1` | `"user.originale"` | `None` | `None` | `None` | `None` | EC3, EC7, EC10, EC12, EC13 | `User` aggiornato (stesso nick) | `user1` esistente |
| TC10-06 | `user1` | `""` | `None` | `None` | `None` | `None` | EC4, EC7, EC10, EC12, EC13 | `User` invariato | `user1` esistente |
| TC10-07 | `user1` | `None` | `None` | `None` | `False` | `FileStorage(filename="new.jpg")` | EC7, EC9, EC11, EC13 | `User` aggiornato (notifiche/foto cambiate) | `user1` esistente |
| TC10-08 | `user1` | `"  "` | `None` | `None` | `None` | `None` | EC5, EC7, EC10, EC12, EC13 | `User` con username vuoto | `user1` esistente |


#### Note:
- L’implementazione corrente non valida esplicitamente username vuoti o composti esclusivamente da whitespace.  
Per questo motivo:
  - `username=""` viene ignorato poiché la condizione `if username:` risulta falsa
  - `username="   "` viene invece accettato, eseguito il `strip()` e salvato come stringa vuota `""`.

- Dunque, il sistema non effettua validazioni di lunghezza minima o formato sullo username e i test TC10-06 e TC10-08 documentano il comportamento reale dell’implementazione corrente, anche se semanticamente potrebbe essere considerato indesiderato dal punto di vista applicativo.

- Per il caricamento dell’immagine profilo, la presenza di `profile_picture` non è sufficiente: è necessario che `profile_picture.filename` non sia vuoto. In tal caso il servizio salva il path restituito da `storage_service.save(...)`.


Boundary: filename immagine profilo

Testiamo il comportamento limite del `FileStorage` quando il file esiste ma possiede filename vuoto.

| TC-ID | user | username | first_name | last_name | email_notifications_enabled | profile_picture | Boundary covered | Expected | Fixture |
| :---- | :--- | :------- | :--------- | :-------- | :-------------------------- | :-------------- | :---------------- | :------- | :------ |
| TCB10-1 | `user1` | `None` | `None` | `None` | `None` | `FileStorage(filename="")` | Exact boundary (filename vuoto) | `User` invariato (immagine ignorata) | `user1` esistente |