## 1 `participium.services.auth_service.AuthService.authenticate`

Suggested test file: `test_authenticate.py`

Prototype: `authenticate(identifier: str, password: str) -> User`

### Requirement

Il sistema deve autenticare un utente tramite username o email e password (FR-01).  
L’utente deve essere attivo e aver verificato la propria email per poter accedere al sistema.

In caso di credenziali non valide o condizioni non soddisfatte, il sistema deve sollevare `AuthenticationError`.

Requirement Ref: FR-01  
Use Case Ref: UC-01

Criterion:
- autenticazione credenziali

Predicate:
- username valido e password corretta → autenticazione riuscita
- email valida e password corretta → autenticazione riuscita
- credenziali non valide, inclusa password errata o vuota → `AuthenticationError`
- utente inesistente → `AuthenticationError`

Criterion:
- stato account

Predicate:
- utente attivo e verificato → login consentito
- utente inattivo → `AuthenticationError`
- email non verificata → `AuthenticationError`

Equivalence Classes (EC)

Per identificazione utente:
- EC1: username valido esistente
- EC2: email valida esistente
- EC3: utente inesistente
- EC4: identificatore vuoto

Per password:
- EC5: password corretta
- EC6: password errata
- EC7: password vuota

Per stato utente:
- EC8: utente attivo e verificato
- EC9: utente inattivo
- EC10: email non verificata

Combinations of equivalence classes

```
EC1 × EC5 × EC8
EC2 × EC5 × EC8
EC1 × EC6 × EC8
EC3 × EC5
EC1 × EC5 × EC9
EC2 × EC5 × EC10
EC4 × EC5
EC1 × EC7 × EC8
```

| TC-ID | identifier | password | EC covered | Expected | Fixture |
| :---- | :--------- | :------- | :--------- | :------- | :------ |
| TC1-01 | `mario.rossi` | `password123` | EC1, EC5, EC8 | `User` | Utente attivo e verificato presente nel DB |
| TC1-02 | `mario.rossi@example.com` | `password123` | EC2, EC5, EC8 | `User` | Utente attivo e verificato presente nel DB |
| TC1-03 | `mario.rossi` | `wrong_pass` | EC1, EC6, EC8 | `AuthenticationError` | Utente attivo e verificato presente nel DB |
| TC1-04 | `utente.fantasma` | `password123` | EC3, EC5 | `AuthenticationError` | Nessun utente corrispondente presente nel DB |
| TC1-05 | `luca.inattivo` | `password123` | EC1, EC5, EC9 | `AuthenticationError` | Utente inattivo presente nel DB |
| TC1-06 | `giulia.neri@example.com` | `password123` | EC2, EC5, EC10 | `AuthenticationError` | Utente con email non verificata presente nel DB |
| TC1-07 | `""` | `password123` | EC4, EC5 | `AuthenticationError` | Database popolato, ma nessun match possibile |
| TC1-08 | `mario.rossi` | `""` | EC1, EC7, EC8 | `AuthenticationError` | Utente attivo e verificato presente nel DB |

#### Note:
- L’autenticazione può avvenire tramite username oppure email.
- Solo utenti attivi e con email verificata possono autenticarsi.
- Credenziali non valide producono `AuthenticationError`.
- La funzione non distingue il motivo specifico del fallimento dell’autenticazione.



## 2 `participium.core.utils.parse_date`

Suggested test file: `test_parse_date.py`

Prototype: `parse_date(value: str | None) -> datetime | None`

### Requirement

Il sistema deve permettere la conversione di una stringa in formato ISO-8601 in un oggetto `datetime`.  
Se il valore fornito è vuoto oppure `None`, il sistema deve restituire `None`.  
Se il formato della data non è valido oppure rappresenta una data inesistente, il sistema deve sollevare `ValueError`.


Criterion:
- presenza valore input

Predicate:
- value presente → parsing eseguito
- value == `""` → ritorno `None`
- value == `None` → ritorno `None`

Criterion:
- validità formato ISO-8601

Predicate:
- stringa ISO-8601 valida → `datetime`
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
- EC3: value == `None`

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
| :---- | :---- | :--------- | :------- | :------ |
| TC2-01 | `"2026-04-19T11:42:00"` | EC1, EC4, EC6 | `datetime(2026, 4, 19, 11, 42, 0)` | - |
| TC2-02 | `""` | EC2 | `None` | - |
| TC2-03 | `None` | EC3 | `None` | - |
| TC2-04 | `"19-04-2026"` | EC1, EC5 | `ValueError` | - |
| TC2-05 | `"2026-13-01"` | EC1, EC7 | `ValueError` | - |
| TC2-06 | `"2023-02-29"` | EC1, EC9 | `ValueError` | - |
| TC2-07 | `"2026-04-31"` | EC1, EC8 | `ValueError` | - |
| TC2-08 | `"2026.04.19"` | EC1, EC5 | `ValueError` | - |


#### Note:
- Valori `None` o stringhe vuote producono `None`.
- Stringhe non conformi al formato ISO-8601 producono `ValueError`.
- Date inesistenti producono `ValueError`.
- Il sistema non corregge automaticamente date o formati invalidi.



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
Le transizioni consentite devono restituire `True`, incluse le self-transition (stessi stato iniziale e finale).  
Le transizioni non consentite devono sollevare `ValidationError`.

Requirement Ref: FR-13  
Use Case Ref: UC-15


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
| TC3-01 | `PENDING_APPROVAL` | `PENDING_APPROVAL` | EC1 | `True` | - |
| TC3-02 | `PENDING_APPROVAL` | `ASSIGNED` | EC2 | `True` | - |
| TC3-03 | `PENDING_APPROVAL` | `REJECTED` | EC2 | `True` | - |
| TC3-04 | `PENDING_APPROVAL` | `IN_PROGRESS` | EC3 | `ValidationError` | - |
| TC3-05 | `PENDING_APPROVAL` | `RESOLVED` | EC3 | `ValidationError` | - |
| TC3-06 | `ASSIGNED` | `ASSIGNED` | EC1 | `True` | - |
| TC3-07 | `ASSIGNED` | `IN_PROGRESS` | EC2 | `True` | - |
| TC3-08 | `ASSIGNED` | `SUSPENDED` | EC2 | `True` | - |
| TC3-09 | `ASSIGNED` | `PENDING_APPROVAL` | EC3 | `ValidationError` | - |
| TC3-10 | `ASSIGNED` | `RESOLVED` | EC2 | `True` | - |
| TC3-11 | `IN_PROGRESS` | `IN_PROGRESS` | EC1 | `True` | - |
| TC3-12 | `IN_PROGRESS` | `SUSPENDED` | EC2 | `True` | - |
| TC3-13 | `IN_PROGRESS` | `RESOLVED` | EC2 | `True` | - |
| TC3-14 | `IN_PROGRESS` | `ASSIGNED` | EC3 | `ValidationError` | - |
| TC3-15 | `IN_PROGRESS` | `REJECTED` | EC3 | `ValidationError` | - |
| TC3-16 | `IN_PROGRESS` | `PENDING_APPROVAL` | EC3 | `ValidationError` | - |
| TC3-17 | `PENDING_APPROVAL` | `SUSPENDED` | EC3 | `ValidationError` | - |
| TC3-18 | `ASSIGNED` | `REJECTED` | EC3 | `ValidationError` | - |
| TC3-19 | `SUSPENDED` | `SUSPENDED` | EC1 | `True` | - |
| TC3-20 | `SUSPENDED` | `IN_PROGRESS` | EC2 | `True` | - |
| TC3-21 | `SUSPENDED` | `RESOLVED` | EC2 | `True` | - |
| TC3-22 | `SUSPENDED` | `ASSIGNED` | EC3 | `ValidationError` | - |
| TC3-23 | `SUSPENDED` | `REJECTED` | EC3 | `ValidationError` | - |
| TC3-24 | `SUSPENDED` | `PENDING_APPROVAL` | EC3 | `ValidationError` | - |
| TC3-25 | `REJECTED` | `REJECTED` | EC1 | `True` | - |
| TC3-26 | `REJECTED` | `IN_PROGRESS` | EC3 | `ValidationError` | - |
| TC3-27 | `REJECTED` | `RESOLVED` | EC3 | `ValidationError` | - |
| TC3-28 | `REJECTED` | `ASSIGNED` | EC3 | `ValidationError` | - |
| TC3-29 | `REJECTED` | `SUSPENDED` | EC3 | `ValidationError` | - |
| TC3-30 | `REJECTED` | `PENDING_APPROVAL` | EC3 | `ValidationError` | - |
| TC3-31 | `RESOLVED` | `RESOLVED` | EC1 | `True` | - |
| TC3-32 | `RESOLVED` | `IN_PROGRESS` | EC3 | `ValidationError` | - |
| TC3-33 | `RESOLVED` | `REJECTED` | EC3 | `ValidationError` | - |
| TC3-34 | `RESOLVED` | `ASSIGNED` | EC3 | `ValidationError` | - |
| TC3-35 | `RESOLVED` | `SUSPENDED` | EC3 | `ValidationError` | - |
| TC3-36 | `RESOLVED` | `PENDING_APPROVAL` | EC3 | `ValidationError` | - |


#### Note:
- Il sistema consente esclusivamente le transizioni definite dal workflow applicativo.
- Le self-transition sono considerate valide.
- Le transizioni non previste dal workflow producono `ValidationError`.



## 4 `participium.services.report_service.ReportService.create_report`

Suggested test file: `test_create_report.py`

Prototype: `create_report(reporter: User, category_id: int | str | None, title: str | None, description: str | None, latitude: float | str | None, longitude: float | str | None, photos: list[FileStorage], is_anonymous: bool = False) -> Report`

### Requirement

Il sistema deve consentire la creazione di una nuova segnalazione, eventualmente contrassegnata come anonima (FR-09), da parte di un cittadino autenticato (FR-06).  
La segnalazione deve essere associata a una categoria valida e attiva, contenere titolo, descrizione, coordinate valide e almeno una foto valida, fino a un massimo di 3 (FR-07).  
Il sistema deve creare il report con stato iniziale `PENDING_APPROVAL`.  
In presenza di dati mancanti o non validi il sistema deve sollevare `ValidationError`.

Requirement Ref: FR-06, FR-07, FR-09  
Use Case Ref: UC-04

Criterion:
- validità categoria

Predicate:
- categoria esistente e attiva → report creato
- categoria inesistente → `ValidationError`
- categoria inattiva → `ValidationError`
- category_id nullo o non valido → `ValidationError`

Criterion:
- validità contenuti testuali

Predicate:
- title e description presenti → report creato
- title mancante → `ValidationError`
- description mancante → `ValidationError`

Criterion:
- validità coordinate

Predicate:
- latitude e longitude presenti e numeriche → report creato
- latitude/longitude mancanti → `ValidationError`
- latitude/longitude non numeriche → `ValidationError`

Criterion:
- validità foto

Predicate:
- almeno una foto valida → report creato
- nessuna foto → `ValidationError`
- foto priva di nome file valido → `ValidationError`
- più di 3 foto valide → `ValidationError`


Equivalence Classes (EC)

Per categoria:
- EC1: categoria valida ed attiva
- EC2: categoria nulla
- EC3: categoria non valida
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
- EC19: foto prive di nome file valido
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

| TC-ID | category_id | title | description | latitude | longitude | photos | EC covered | Expected |
| :---- | :---------- | :---- | :---------- | :------- | :-------- | :----- | :--------- | :------- |
| TC4-01 | `1` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | EC1, EC6, EC10, EC17 | `Report` |
| TC4-02 | `None` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | EC2, EC6, EC10, EC17 | `ValidationError` |
| TC4-03 | `"abc"` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | EC3, EC6, EC10, EC17 | `ValidationError` |
| TC4-04 | `999` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | EC4, EC6, EC10, EC17 | `ValidationError` |
| TC4-05 | `2` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | EC5, EC6, EC10, EC17 | `ValidationError` |
| TC4-06 | `1` | `None` | `"Description"` | `1.0` | `1.0` | `[VALID_PHOTO]` | EC1, EC7, EC10, EC17 | `ValidationError` |
| TC4-07 | `1` | `"Title"` | `None` | `1.0` | `1.0` | `[VALID_PHOTO]` | EC1, EC8, EC10, EC17 | `ValidationError` |
| TC4-08 | `1` | `None` | `None` | `1.0` | `1.0` | `[VALID_PHOTO]` | EC1, EC9, EC10, EC17 | `ValidationError` |
| TC4-09 | `1` | `"Title"` | `"Description"` | `None` | `1.0` | `[VALID_PHOTO]` | EC1, EC6, EC11, EC17 | `ValidationError` |
| TC4-10 | `1` | `"Title"` | `"Description"` | `1.0` | `None` | `[VALID_PHOTO]` | EC1, EC6, EC12, EC17 | `ValidationError` |
| TC4-11 | `1` | `"Title"` | `"Description"` | `None` | `None` | `[VALID_PHOTO]` | EC1, EC6, EC13, EC17 | `ValidationError` |
| TC4-12 | `1` | `"Title"` | `"Description"` | `"abc"` | `1.0` | `[VALID_PHOTO]` | EC1, EC6, EC14, EC17 | `ValidationError` |
| TC4-13 | `1` | `"Title"` | `"Description"` | `1.0` | `"abc"` | `[VALID_PHOTO]` | EC1, EC6, EC15, EC17 | `ValidationError` |
| TC4-14 | `1` | `"Title"` | `"Description"` | `"abc"` | `"abc"` | `[VALID_PHOTO]` | EC1, EC6, EC16, EC17 | `ValidationError` |
| TC4-15 | `1` | `"Title"` | `"Description"` | `1.0` | `1.0` | `[]` | EC1, EC6, EC10, EC18 | `ValidationError` |
| TC4-16 | `1` | `"Title"` | `"Description"` | `1.0` | `1.0` | `INVALID_SET_PHOTO_NO_FILENAME` | EC1, EC6, EC10, EC19 | `ValidationError` |
| TC4-17 | `1` | `"Title"` | `"Description"` | `1.0` | `1.0` | `INVALID_SET_PHOTO_TOO_MANY` | EC1, EC6, EC10, EC20 | `ValidationError` |


#### Fixture

Per i test è necessario predisporre:

- `VALID_REPORTER`: utente valido autenticato
- `VALID_CATEGORY`: categoria esistente e attiva
- `INACTIVE_CATEGORY`: categoria esistente ma inattiva
- `VALID_PHOTO`: file immagine valido
- `INVALID_PHOTO`: file immagine privo di nome file valido

#### Note:
- La categoria deve esistere ed essere attiva.
- Titolo e descrizione sono obbligatori.
- Latitude e longitude devono essere valori numerici validi.
- Una foto è considerata valida solo se ha un nome file valido.
- Il sistema consente al massimo 3 foto valide per report.
- Il report viene creato con stato iniziale `PENDING_APPROVAL`.



## 5 `participium.services.report_service.ReportService.update_status`

Suggested test file: `test_update_status.py`

Prototype:

`update_status(report_id: int, operator: User, next_status_value: str, note: str | None = None) -> Report`

### Requirement

Il sistema deve permettere agli operatori autorizzati, con ruolo `OPERATOR` o `ADMIN`, di aggiornare lo stato di una segnalazione.

Il sistema deve verificare che:
- l’utente sia autorizzato;
- il report esista;
- l’operatore abbia competenza sulla categoria del report, salvo ruolo `ADMIN`;
- il nuovo stato richiesto sia valido;
- la transizione di stato sia consentita dal workflow;
- in caso di stato `REJECTED`, venga fornita una nota.

Se una di queste condizioni non è rispettata, il sistema deve sollevare l’eccezione appropriata.

Requirement Ref: FR-13, FR-19  
Use Case Ref: UC-15, UC-17, UC-18, UC-19, UC-20


Criterion:
- ruolo dell’operatore

Predicate:
- `operator.role` in `{Role.OPERATOR, Role.ADMIN}` → valido
- `operator.role == Role.CITIZEN` → `AuthorizationError`

Criterion:
- esistenza della segnalazione

Predicate:
- `report_id` esistente → valido
- `report_id` inesistente → `NotFoundError`

Criterion:
- competenza per categoria

Predicate:
- `operator.category_id == report.category_id` oppure `operator.role == Role.ADMIN` → valido
- `operator.category_id != report.category_id` → `AuthorizationError`

Criterion:
- validità formale dello stato richiesto

Predicate:
- `next_status_value` appartiene ai valori di `ReportStatus` → valido
- `next_status_value` non appartiene ai valori di `ReportStatus` → `ValidationError`

Criterion:
- logica di transizione

Predicate:
- transizione consentita dal workflow → valido
- transizione non consentita dal workflow → `ValidationError`

Criterion:
- nota obbligatoria per rifiuto

Predicate:
- `next_status_value == REJECTED` e nota presente → valido
- `next_status_value == REJECTED` e nota assente o vuota → `ValidationError`


Equivalence Classes (EC)

Per ruolo operatore:
- EC1: utente autorizzato (`OPERATOR` / `ADMIN`)
- EC2: utente non autorizzato (`CITIZEN`)

Per esistenza report:
- EC3: report_id presente
- EC4: report_id inesistente

Per competenza categoria:
- EC5: categoria compatibile oppure ruolo `ADMIN`
- EC6: categoria non compatibile

Per validità stato richiesto:
- EC7: stato richiesto valido
- EC8: stato richiesto non valido

Per logica transizione:
- EC9: transizione valida
- EC10: transizione non consentita

Per nota di rifiuto:
- EC11: stato diverso da `REJECTED`
- EC12: stato `REJECTED` con nota presente
- EC13: stato `REJECTED` con nota assente o vuota


Combinations of equivalence classes

```
EC1 × EC3 × EC5 × EC7 × EC9 × EC11
EC1 × EC3 × EC5 × EC7 × EC9 × EC12
EC1 × EC3 × EC5 × EC7 × EC9 × EC13
EC1 × EC3 × EC5 × EC7 × EC10
EC2 × EC3
EC1 × EC4
EC1 × EC3 × EC6
EC1 × EC3 × EC5 × EC8
```

| TC-ID | report_id | operator | next_status_value | note | EC covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :--------- | :------- | :------ |
| TC5-01 | `101` | `ADMIN` | `ReportStatus.ASSIGNED.value` | `"In carico"` | EC1, EC3, EC5, EC7, EC9, EC11 | `Report` | Report#101 in `PENDING_APPROVAL` |
| TC5-02 | `101` | `OPERATOR` cat. `1` | `ReportStatus.REJECTED.value` | `"Documentazione insufficiente"` | EC1, EC3, EC5, EC7, EC9, EC12 | `Report` | Report#101 cat. `1` in `PENDING_APPROVAL` |
| TC5-03 | `101` | `OPERATOR` cat. `1` | `ReportStatus.REJECTED.value` | `None` | EC1, EC3, EC5, EC7, EC9, EC13 | `ValidationError` | Report#101 cat. `1` in `PENDING_APPROVAL` |
| TC5-04 | `102` | `OPERATOR` cat. `1` | `ReportStatus.ASSIGNED.value` | `"Reset"` | EC1, EC3, EC5, EC7, EC10 | `ValidationError` | Report#102 cat. `1` in `RESOLVED` |
| TC5-05 | `101` | `CITIZEN` | `ReportStatus.ASSIGNED.value` | `"Errore"` | EC2, EC3 | `AuthorizationError` | Report#101 in `PENDING_APPROVAL` |
| TC5-06 | `999` | `OPERATOR` cat. `1` | `ReportStatus.ASSIGNED.value` | `"Test"` | EC1, EC4 | `NotFoundError` | ID non presente |
| TC5-07 | `101` | `OPERATOR` cat. `2` | `ReportStatus.ASSIGNED.value` | `"Test"` | EC1, EC3, EC6 | `AuthorizationError` | Report#101 cat. `1` in `PENDING_APPROVAL` |
| TC5-08 | `101` | `OPERATOR` cat. `1` | `"pippo_stato_inventato"` | `"Test"` | EC1, EC3, EC5, EC8 | `ValidationError` | Report#101 cat. `1` in `PENDING_APPROVAL` |


#### Additional authorization cases

| TC-ID | report_id | operator | next_status_value | note | Case covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :----------- | :------- | :------ |
| TCB5-01 | `101` | `OPERATOR` | `ReportStatus.ASSIGNED.value` | `None` | Ruolo autorizzato | `Report` | Report#101 in `PENDING_APPROVAL` |
| TCB5-02 | `101` | `ADMIN` | `ReportStatus.ASSIGNED.value` | `None` | Ruolo con privilegi globali | `Report` | Report#101 in `PENDING_APPROVAL` |
| TCB5-03 | `101` | `CITIZEN` | `ReportStatus.ASSIGNED.value` | `None` | Ruolo non autorizzato | `AuthorizationError` | Report#101 in `PENDING_APPROVAL` |


#### Boundary Value Analysis

Boundary: nota obbligatoria per `REJECTED`

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :--------------- | :------- | :------ |
| TCB5-04 | `101` | `OPERATOR` | `ReportStatus.REJECTED.value` | `"A"` | Lunghezza minima valida | `Report` | Report#101 in `PENDING_APPROVAL` |
| TCB5-05 | `101` | `OPERATOR` | `ReportStatus.REJECTED.value` | `""` | Stringa vuota invalida | `ValidationError` | Report#101 in `PENDING_APPROVAL` |

Boundary: esistenza del report

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :--------------- | :------- | :------ |
| TCB5-06 | `1` | `OPERATOR` | `ReportStatus.ASSIGNED.value` | `None` | ID minimo valido presente | `Report` | Report#1 esistente |
| TCB5-07 | `0` | `OPERATOR` | `ReportStatus.ASSIGNED.value` | `None` | ID non presente sotto il minimo valido | `NotFoundError` | ID non presente |


#### Note:
- Il report deve essere presente nel sistema per poter essere aggiornato.
- Solo utenti con ruolo `OPERATOR` o `ADMIN` possono aggiornare lo stato.
- Un `OPERATOR` può aggiornare solo report appartenenti alla propria categoria.
- Un `ADMIN` può aggiornare report di qualsiasi categoria.
- Il valore di `next_status_value` deve corrispondere a uno stato valido di `ReportStatus`.
- Le transizioni devono rispettare il workflow degli stati.
- La nota è obbligatoria quando il nuovo stato è `REJECTED`.



## 6 `participium.services.report_service.ReportService.list_public_reports`

Suggested test file: `test_public_reports.py`

Prototype: `list_public_reports(category_id: int | None = None, status: ReportStatus | None = None, date_from: datetime | None = None, date_to: datetime | None = None, sort: str = "desc") -> list[Report]`


### Requirement

Il sistema deve restituire l’elenco delle segnalazioni pubblicamente visibili, consentendo l’applicazione opzionale di filtri per categoria, stato, intervallo temporale e ordinamento.

Requirement Ref: FR-11  
Use Case Ref: UC-06


Criterion:
- filtro categoria

Predicate:
- `category_id` fornito → vengono restituiti solo report della categoria richiesta
- `category_id == None` → nessun filtro categoria applicato

Criterion:
- filtro stato

Predicate:
- `status` fornito → vengono restituiti solo report con quello stato
- `status == None` → nessun filtro stato applicato

Criterion:
- filtro temporale

Predicate:
- `date_from` / `date_to` forniti → vengono restituiti solo report compatibili con l’intervallo temporale richiesto
- `date_from` / `date_to == None` → nessun filtro temporale applicato

Criterion:
- ordinamento

Predicate:
- `sort == "asc"` → ordinamento crescente richiesto
- `sort == "desc"` → ordinamento decrescente richiesto
- `sort` omesso → viene usato il valore di default `"desc"`

Criterion:
- presenza risultati

Predicate:
- esistono report compatibili con i filtri → ritorna `list[Report]` popolata
- nessun report compatibile → ritorna lista vuota `[]`


Equivalence Classes (EC)

Per filtri categoria/stato:
- EC1: filtri categoria e stato assenti
- EC2: filtro `category_id` applicato
- EC3: filtro `status` applicato
- EC4: filtri `category_id` e `status` applicati contemporaneamente

Per intervallo temporale:
- EC5: `date_from` / `date_to` assenti
- EC6: `date_from` / `date_to` presenti

Per ordinamento:
- EC7: `sort="asc"`
- EC8: `sort="desc"`
- EC9: `sort` omesso, default `"desc"`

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
| :---- | :---------- | :----- | :-------- | :------ | :--- | :--------- | :------- | :------ |
| TC6-01 | `None` | `None` | `None` | `None` | omitted | EC1, EC5, EC9, EC10 | `list[Report]` | Report pubblici presenti |
| TC6-02 | `1` | `None` | `None` | `None` | `"desc"` | EC2, EC5, EC8, EC10 | `list[Report]` | Report pubblici della categoria richiesta presenti |
| TC6-03 | `None` | `ReportStatus.ASSIGNED` | `None` | `None` | `"desc"` | EC3, EC5, EC8, EC10 | `list[Report]` | Report pubblici con stato richiesto presenti |
| TC6-04 | `1` | `ReportStatus.ASSIGNED` | `2026-01-01` | `2026-01-31` | `"asc"` | EC4, EC6, EC7, EC10 | `list[Report]` | Report pubblici compatibili con tutti i filtri presenti |
| TC6-05 | `999` | `ReportStatus.RESOLVED` | `None` | `None` | `"desc"` | EC4, EC5, EC8, EC11 | `[]` | Nessun report compatibile con i filtri |


#### Boundary Value Analysis

Boundary: intervallo temporale

| TC-ID | category_id | status | date_from | date_to | sort | Boundary covered | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :--------------- | :------- | :------ |
| TCB6-01 | `None` | `None` | `2026-01-20` | `2026-01-20` | `"desc"` | `date_from == date_to` | `list[Report]` | Report pubblico con timestamp compatibile con il limite temporale |


#### Note:
- La funzione restituisce solo segnalazioni pubblicamente visibili.
- I filtri indicati vengono applicati alla ricerca.
- La funzione non dichiara eccezioni di dominio.
- Il valore predefinito di `sort` è `"desc"`.



## 7 `participium.services.messaging_service.MessagingService.send_message`

Suggested test file: `test_send_message.py`

Prototype: `send_message(report: Report, sender: User, body: str) -> Message`

### Requirement

Il sistema deve permettere l’invio di messaggi all’interno di un thread associato a una segnalazione.

Prima dell’invio, il sistema deve verificare che il mittente abbia accesso al thread, che il corpo del messaggio non sia vuoto dopo il trimming, e che sia possibile risolvere un destinatario valido.

Requirement Ref: FR-15  
Use Case Ref: UC-21


Criterion:
- accesso al thread

Predicate:
- `sender` è il cittadino proprietario del report → valido
- `sender` è un operatore con categoria corrispondente → valido
- `sender` è un amministratore → valido
- cittadino estraneo → `AuthorizationError`
- operatore di altra categoria → `AuthorizationError`


Criterion:
- validazione body

Predicate:
- `body` non vuoto dopo trimming → valido
- `body == ""` → `ValidationError`
- `body` composto solo da whitespace → `ValidationError`


Criterion:
- risoluzione destinatario

Predicate:
- destinatario risolvibile per la conversazione → valido
- destinatario non risolvibile → `ValidationError`


Equivalence Classes (EC)

Per accesso thread:
- EC1: cittadino proprietario del report
- EC2: operatore con categoria corrispondente
- EC3: amministratore
- EC4: cittadino estraneo
- EC5: operatore fuori competenza

Per validazione body:
- EC6: body valido
- EC7: body vuoto
- EC8: body composto solo da spazi

Per risoluzione destinatario:
- EC9: destinatario risolvibile
- EC10: destinatario non risolvibile per cittadino
- EC11: destinatario non risolvibile per admin/operator


Combinations of equivalence classes

```
EC1 × EC6 × EC9
EC2 × EC6 × EC9
EC3 × EC6 × EC9
EC4 × EC6 × EC9
EC5 × EC6 × EC9
EC1 × EC7 × EC9
EC1 × EC8 × EC9
EC1 × EC6 × EC10
EC3 × EC6 × EC11
```

| TC-ID | report | sender | body | EC covered | Expected |
| :---- | :----- | :----- | :--- | :--------- | :------- |
| TC7-01 | `VALID_REPORT` | `CITIZEN_AUTHOR` | `VALID_BODY` | EC1, EC6, EC9 | `Message` |
| TC7-02 | `VALID_REPORT` | `OPERATOR_GREEN` | `VALID_BODY` | EC2, EC6, EC9 | `Message` |
| TC7-03 | `VALID_REPORT` | `ADMIN_USER` | `VALID_BODY` | EC3, EC6, EC9 | `Message` |
| TC7-04 | `VALID_REPORT` | `CITIZEN_STRANGER` | `VALID_BODY` | EC4, EC6, EC9 | `AuthorizationError` |
| TC7-05 | `VALID_REPORT` | `OPERATOR_LIGHTS` | `VALID_BODY` | EC5, EC6, EC9 | `AuthorizationError` |
| TC7-06 | `VALID_REPORT` | `CITIZEN_AUTHOR` | `""` | EC1, EC7, EC9 | `ValidationError` |
| TC7-07 | `VALID_REPORT` | `CITIZEN_AUTHOR` | `"   "` | EC1, EC8, EC9 | `ValidationError` |
| TC7-08 | `REPORT_NO_RECIPIENT` | `CITIZEN_AUTHOR` | `VALID_BODY` | EC1, EC6, EC10 | `ValidationError` |
| TC7-09 | `REPORT_NO_REPORTER` | `ADMIN_USER` | `VALID_BODY` | EC3, EC6, EC11 | `ValidationError` |


#### Note:
- `CITIZEN_AUTHOR` è l'autore del `VALID_REPORT`.
- `OPERATOR_GREEN` appartiene alla stessa categoria del report.
- `OPERATOR_LIGHTS` appartiene a una categoria differente e non può accedere al thread.
- Il corpo del messaggio viene validato dopo il trimming.
- Se il messaggio viene inviato da un cittadino, deve essere disponibile una controparte autorizzata nella conversazione.
- Se il messaggio viene inviato da un admin/operator, deve essere disponibile il cittadino autore della segnalazione.
- Se nessun destinatario può essere risolto, il sistema solleva `ValidationError`.
- I controlli di autorizzazione vengono eseguiti prima della risoluzione del destinatario.



## 8 `participium.core.security.verify_password`

Suggested test file: `test_verify_password.py`

Prototype: `verify_password(password: str, password_hash: str) -> bool`

### Requirement

Il sistema deve verificare la correttezza delle credenziali dell’utente confrontando una password in chiaro con il relativo hash salvato nel sistema.  
La verifica deve utilizzare un algoritmo sicuro di password hashing e non deve esporre informazioni sul motivo del fallimento.

Requirement Ref: FR-02  
Use Case Ref: UC-02

Criterion:
- correttezza password

Predicate:
- password corrispondente all’hash → `True`
- password non corrispondente all’hash → `False`

Criterion:
- validità hash

Predicate:
- password_hash valido → verifica eseguita normalmente
- password_hash non valido → `False`

Criterion:
- gestione input vuoti

Predicate:
- password `""` → `False`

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
| TC8-01 | `"corretta"` | hash valido | EC1, EC4 | `True` | hash generato da password reale |
| TC8-02 | `"errata"` | hash valido | EC2, EC4 | `False` | hash generato da password reale |
| TC8-03 | `""` | hash valido | EC3, EC4 | `False` | hash generato da password reale |
| TC8-04 | `"corretta"` | `"INVALID"` | EC1, EC5 | `False` | hash non valido |

#### Note:
- La funzione restituisce `True` solo quando la password corrisponde all’hash fornito.
- Password errata, password vuota o hash non valido producono `False`.
- La funzione non dichiara eccezioni di dominio.



## 9 `participium.services.notification_service.NotificationService.create_notification`

Suggested test file: `test_create_notification.py`

Prototype: `create_notification(user: User | None, notification_type: NotificationType, title: str, body: str, report: Report | None = None) -> Notification | None`

### Requirement

Il sistema deve permettere la creazione di notifiche associate opzionalmente a una segnalazione (FR-14).  
Se il destinatario (`user`) non è presente, la notifica non deve essere creata.  
Quando le notifiche email sono abilitate per l’utente, il sistema deve tentare l’invio dell’email. Eventuali errori di consegna email non devono interrompere la creazione della notifica e non devono essere propagati al chiamante.

Requirement Ref: FR-14  
Use Case Ref: UC-16

Criterion:
- presenza destinatario (`user`)

Predicate:
- user presente → notifica creata
- user == `None` → ritorno `None`

Criterion:
- associazione al report

Predicate:
- report presente → notifica associata al report
- report == `None` → notifica non associata ad alcun report

Criterion:
- invio notifiche email

Predicate:
- notifiche email abilitate → tentativo invio email
- notifiche email disabilitate → nessun invio email

Criterion:
- gestione errori email

Predicate:
- invio email completato correttamente → notifica creata
- invio email non riuscito → notifica comunque creata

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

Per invio email:
- EC7: invio email completato correttamente
- EC8: invio email non riuscito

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
| TC9-01 | `None` | `NotificationType.SYSTEM` | `"Creazione Account"` | `"Creazione account avvenuta"` | `None` | EC2 | `None` | - |
| TC9-02 | `user1` | `NotificationType.STATUS_CHANGE` | `"Aggiornamento Stato"` | `"Stato segnalazione aggiornato"` | `report1` | EC1, EC3, EC5, EC7, EC9 | `Notification` | `user1`, `report1` esistenti |
| TC9-03 | `user1` | `NotificationType.MESSAGE` | `"Nuovo Messaggio"` | `"Aggiornamento conversazione"` | `None` | EC1, EC4, EC5, EC7, EC9 | `Notification` | `user1` esistente |
| TC9-04 | `user1` | `NotificationType.MESSAGE` | `""` | `"Aggiornamento conversazione"` | `None` | EC1, EC4, EC5, EC7, EC10 | `Notification` | `user1` esistente |
| TC9-05 | `user1` | `NotificationType.MESSAGE` | `"Nuovo Messaggio"` | `""` | `None` | EC1, EC4, EC5, EC7, EC11 | `Notification` | `user1` esistente |
| TC9-06 | `user2` | `NotificationType.MESSAGE` | `"Test"` | `"Body"` | `None` | EC1, EC4, EC6, EC7, EC9 | `Notification` | `user2` con notifiche email disabilitate |
| TC9-07 | `user1` | `NotificationType.MESSAGE` | `"Test"` | `"Body"` | `None` | EC1, EC4, EC5, EC8, EC9 | `Notification` | invio email non riuscito |

#### Note:
- Se `user == None`, la notifica non viene creata e il metodo restituisce `None`.
- Se il report è presente, la notifica viene associata al report indicato.
- Se il report è assente, la notifica viene creata senza associazione a una segnalazione.
- I campi `title` e `body` non sono soggetti a validazione di non-vuotezza.
- Se le notifiche email dell’utente sono abilitate, il sistema tenta l’invio dell’email.
- Se le notifiche email dell’utente sono disabilitate, non viene effettuato alcun invio email.
- Un eventuale errore nell’invio email non impedisce la creazione della notifica.
- Ogni nuova notifica viene inizializzata come non letta.



## 10 `participium.services.user_service.UserService.update_profile`

Suggested test file: `test_update_profile.py`

Prototype: `update_profile(user: User, username: str | None = None, first_name: str | None = None, last_name: str | None = None, email_notifications_enabled: bool | None = None, profile_picture: FileStorage | None = None) -> User`

### Requirement

Il sistema deve permettere a un cittadino registrato di gestire preferenze per la personalizzazione del proprio account, come username e foto profilo, e di abilitare o disabilitare le notifiche via email (FR-03, FR-05).  
Il sistema deve verificare che il nuovo username non sia già utilizzato da un altro account.  
Se viene caricata un’immagine profilo valida, il sistema deve salvarne il percorso nel profilo utente.

Requirement Ref: FR-03, FR-05  
Use Case Ref: UC-03

Criterion:
- unicità dello username

Predicate:
- username non presente nel sistema → valido
- username già associato ad altro utente → invalido (`ValidationError`)
- username uguale a quello corrente dell’utente → valido
- username == `""` → nessuna modifica applicata
- username composto solo da whitespace → valido, risultato username `""`

Criterion:
- aggiornamento campi anagrafici

Predicate:
- first_name fornito → aggiornamento first_name
- last_name fornito → aggiornamento last_name
- first_name/last_name == `None` → nessuna modifica applicata

Criterion:
- aggiornamento preferenze notifiche

Predicate:
- email_notifications_enabled == `True` → notifiche abilitate
- email_notifications_enabled == `False` → notifiche disabilitate
- email_notifications_enabled == `None` → nessuna modifica applicata

Criterion:
- gestione immagine profilo

Predicate:
- profile_picture presente con nome file valido → salvataggio immagine e aggiornamento del profilo
- profile_picture == `None` → nessun aggiornamento immagine
- profile_picture presente senza nome file valido → nessun aggiornamento immagine

Criterion:
- assenza modifiche

Predicate:
- tutti i parametri opzionali == `None` → profilo restituito invariato


Equivalence Classes (EC)

Per username:
- EC1: username nuovo e disponibile
- EC2: username già utilizzato da altro account
- EC3: username identico a quello corrente
- EC4: username stringa vuota `""`
- EC5: username composto solo da whitespace

Per aggiornamento dati anagrafici:
- EC6: aggiornamento first_name e/o last_name
- EC7: nessun aggiornamento anagrafico

Per notifiche email:
- EC8: email_notifications_enabled=`True`
- EC9: email_notifications_enabled=`False`
- EC10: email_notifications_enabled=`None`

Per immagine profilo:
- EC11: profile_picture presente con nome file valido
- EC12: profile_picture assente
- EC15: profile_picture presente senza nome file valido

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
| TC10-01 | `user1` | `"nuovo.nome"` | `"Mario"` | `"Rossi"` | `True` | `FileStorage("av.png")` | EC1, EC6, EC8, EC11, EC13 | `User` aggiornato | Utente `user1` registrato; storage file simulato |
| TC10-02 | `user1` | `None` | `"SoloNome"` | `None` | `None` | `None` | EC6, EC10, EC12, EC13 | `User` aggiornato solo su first_name | Utente `user1` registrato |
| TC10-03 | `user1` | `"user2.preso"` | `None` | `None` | `None` | `None` | EC2 | `ValidationError` | Utenti `user1` e `user2` registrati |
| TC10-04 | `user1` | `None` | `None` | `None` | `None` | `None` | EC14 | `User` invariato | Utente `user1` registrato |
| TC10-05 | `user1` | `"user.originale"` | `None` | `None` | `None` | `None` | EC3, EC7, EC10, EC12, EC13 | `User` invariato | Utente `user1` registrato |
| TC10-06 | `user1` | `""` | `None` | `None` | `None` | `None` | EC4, EC7, EC10, EC12, EC13 | `User` invariato | Utente `user1` registrato |
| TC10-07 | `user1` | `"   "` | `None` | `None` | `None` | `None` | EC5, EC7, EC10, EC12, EC13 | `User` aggiornato con username `""` | Utente `user1` registrato |
| TC10-08 | `user1` | `None` | `None` | `None` | `False` | `FileStorage("new.jpg")` | EC7, EC9, EC11, EC13 | `User` aggiornato su notifiche e foto | Utente `user1` registrato; storage file simulato |


#### Boundary Value Analysis

Boundary: immagine profilo senza nome file valido

| TC-ID | user | profile_picture | Boundary covered | Expected | Fixture |
| :---- | :--- | :-------------- | :--------------- | :------- | :------ |
| TCB10-01 | `user1` | `FileStorage(filename="")` | File immagine senza nome file valido | Nessun aggiornamento immagine | Utente `user1` registrato |


#### Note:
- Se `username == ""`, il profilo viene restituito senza modifiche allo username.
- Se `username` contiene esclusivamente whitespace, il valore salvato risulta una stringa vuota `""`.
- Se `username` coincide con quello corrente dell’utente, non viene generato alcun errore.
- L’immagine profilo viene aggiornata solo quando viene fornito un file immagine valido.
- Se tutti i parametri opzionali sono `None`, il profilo viene restituito invariato.