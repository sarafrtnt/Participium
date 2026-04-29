
## 1 `participium.services.auth_service.AuthService.authenticate`

Suggested test file: `test_authenticate.py`

Prototype: `authenticate(identifier: str, password: str) -> User`

| TC-ID | identifier | password | Expected | Fixture |
| :---- | :--------- | :------- | :------- | :------ |
| TC-01 | `"mario.rossi"` | `"password123"` | `User` (id=101) | `USER_ACTIVE` esistente |
| TC-02 | `"mario.rossi@example.com"` | `"password123"` | `User` (id=101) | `USER_ACTIVE` esistente |
| TC-03 | `"mario.rossi"` | `"wrong_pass"` | `AuthenticationError` | `USER_ACTIVE` esistente |
| TC-04 | `"non.esisto"` | `"password123"` | `AuthenticationError` | Nessun utente corrispondente |
| TC-05 | `"luca.inattivo"` | `"password123"` | `AuthenticationError` | `USER_INACTIVE` esistente |
| TC-06 | `"giulia.neri@example.com"` | `"password123"` | `AuthenticationError` | `USER_UNVERIFIED` esistente |
| TC-07 | `""` | `"password123"` | `AuthenticationError` | Sistema vuoto |
| TC-08 | `"MARIO.ROSSI"` | `"password123"` | `User` (id=101) | `USER_ACTIVE` esistente |

Come test boundary sono stati presi in considerazione il caso in cui viene passata una stringa vuota come identificatore (TC-07) e il caso in cui come identificatore viene passato uno username con caratteri maiuscoli ma che corrispondono a uno user reale (case insensitive).


## 2 `participium.core.utils.parse_date`

Suggested test file: `test_parse_date.py`

Prototype: `parse_date(value: str | None) -> datetime | None`

| TC-ID | value | Expected | Fixture |
| :---- | :---- | :------- | :------ |
| TC-01 | "2026-04-19T11:42:00" | datetime("2026-04-19T11:42:00") | - |
| TC-02 | "" | None | - |
| TC-03 | None | None | - |
| TC-04 | "19-04-2026" | ValueError | - |
| TC-05 | "2026-13-01" | ValueError | - |
| TC-06 | "2023-02-29" | ValueError | - |
| TC-07 | "2026-04-31" | ValueError | - |
| TC-08 | "1500-13-01" | ValueError | - |
| TC-09 | "2026.04.19" | ValueError | - |

### Note
- TC-04: Formato errato;
- TC-05: Mese inesistente;
- TC-06: Anno non bisestile;
- TC-07: Giorno del mese non esistente;
- TC-08: Anno non supportato dal sistema;
- TC-09: Formato errato;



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

Il sistema deve convalidare se una transizione di stato è permessa per garantire la corretta progressione burocratica delle segnalazioni (FR-13). Se la transizione viola le regole di business o gli input non sono del tipo corretto, il sistema deve sollevare un ValidationError. <br>
Requirement Ref: FR-13 <br>
Use Case Ref: UC-15 <br>

Criterion:
- tipo di input (current_status e next_status)

Predicate: 
- entrambi gli input sono istanze della Enum ReportStatus → valido
- almeno uno dei due non è un ReportStatus (es. None, str, int) → invalido (ValidationError) 

Criterion:
- logica della transizione (coppia current -> next)

Predicate:
- la coppia appartiene all'insieme rappresentato dal grafo delle transizioni permesse -> valido (restituisce true)
- la coppia viola le regole di progressione (es. ritorno da uno stato terminale) -> invalido (ValidationError)

Equivalence Classes (EC)

Per tipo di input:

- EC1: input di tipo ReportStatus (valido)
- EC2: input None (invalido)
- EC3: input di tipo errato, es. stringa o intero (invalido)

Per logica di transizione (assumendo EC1 valido):

- EC4: transizione permessa di avanzamento (es. Pending Approval  -> Assigned)
- EC5: transizione riflessiva di stasi (Assigned -> Assigned)
- EC6: transizione vietata a ritroso (Resolved -> Assigned)
- EC7: salto di stato non autorizzato (es. Pending Approval -> Resolved)

| TC-ID | current_status | next_status | EC covered | Expected | Fixture |
| :---- | :------------- | :---------- | :-------  |:--------| :------ |
| TC3-1 | ReportStatus.PENDING_APPROVAL | ReportStatus.ASSIGNED | EC1, EC4 | True | - |
| TC3-2 | ReportStatus.ASSIGNED | ReportStatus.ASSIGNED | EC1, EC5 | True | - |
| TC3-3 | ReportStatus.RESOLVED | ReportStatus.PENDING_APPROVAL | EC1, EC6 | ValidationError | - |
| TC3-4 | ReportStatus.PENDING_APPROVAL | ReportStatus.RESOLVED | EC1, EC7 | ValidationError | - |
| TC3-5 | None | ReportStatus.ASSIGNED | EC2, EC1 | ValidationError | - |
| TC3-6 | 123 | ReportStatus.ASSIGNED | EC3, EC1 | ValidationError | - |

Boundary: Terminal states stasis (limiti del flusso)

Questo confine separa il corretto mantenimento dello stato finale dal tentativo illegale di riaprire una pratica chiusa.

| TC-ID | current_status | next_status | Boundary covered | Expected | Fixture |
| :---- | :------------- | :---------- | :-------  |:--------| :------ |
| TCB3-1 | ReportStatus.RESOLVED | ReportStatus.RESOLVED | exact boundary (terminal stasis) | True | - |
| TCB3-2 | ReportStatus.RESOLVED | ReportStatus.IN_PROGRESS | immediately below (illegal reversal) | ValidationError | - |
| TCB3-3 | ReportStatus.REJECTED | ReportStatus.REJECTED | exact boundary (terminal stasis) | True | - |

Boundary: Type recognition (confine di interfaccia)

Qui testiamo il confine tra l'oggetto Enum reale e una sua rappresentazione testuale (che per il sistema è un tipo diverso).

| TC-ID | current_status | next_status | Boundary covered | Expected | Fixture |
| :---- | :------------- | :---------- | :-------  |:--------| :------ |
| TCB3-4 | ReportStatus.PENDING_APPROVAL | ReportStatus.ASSIGNED | exact boundary (correct Enum object) | True | - |
| TCB3-5 | "PENDING_APPROVAL" | ReportStatus.ASSIGNED |  immediately below (string instead of Enum) | ValidationError | - |



## 4 `participium.services.report_service.ReportService.create_report`

Suggested test file: `test_create_report.py`

Prototype: `create_report(reporter: User, category_id: int | str | None, title: str | None, description: str | None, latitude: float | str | None, longitude: float | str | None, photos: list[FileStorage], is_anonymous: bool = False) -> Report`

| TC-ID | reporter | category_id | title | description | latitude | longitude | photos | is_anonymous | Expected | Fixture |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-1 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | Report | - |
| TC-2 | VALID_REPORTER | None | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-3 | VALID_REPORTER | "1" | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-4 | VALID_REPORTER | 999 | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-5 | VALID_REPORTER | INACTIVE_CATEGORY.id | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-6 | VALID_REPORTER | 1 | None | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-7 | VALID_REPORTER | 1 | "Title" | None | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-8 | VALID_REPORTER | 1 | None | None | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-9 | VALID_REPORTER | 1 | "Title" | "Description" | None | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-10 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | None | [VALID_PHOTO] | True | ValidationError | - |
| TC-11 | VALID_REPORTER | 1 | "Title" | "Description" | None | None | [VALID_PHOTO] | True | ValidationError | - |
| TC-12 | VALID_REPORTER | 1 | "Title" | "Description" | "abc" | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-13 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | "abc" | [VALID_PHOTO] | True | ValidationError | - |
| TC-14 | VALID_REPORTER | 1 | "Title" | "Description" | "abc" | "abc" | [VALID_PHOTO] | True | ValidationError | - |
| TC-15 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | 1.0 | [] | True | ValidationError | - |
| TC-16 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | 1.0 | INVALID_SET_PHOTO_NO_FILENAME | True | ValidationError | - |
| TC-17 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | 1.0 | INVALID_SET_PHOTO_TOO_MANY | True | ValidationError | - |
---
**Fixture**:
per i test è necessario che il database sia popolato almeno da un VALID_REPORTER (tipo User v), un INACTIVE_CATEGORY (Tipo Category con attributo is_active=False) e VALID_PHOTO e INVALID_PHOTO (tipo FileStorage la prima con filename valido, la seconda con filename=none).<br><br>
**Note**: nel test TC-4 si considera il caso in cui ci sia ValidationError a causa dell'inserimento di un id di uno User che non è presente nel database.


## 5 `participium.services.report_service.ReportService.update_status`

Suggested test file: `test_update_status.py`

Prototype: `update_status(report_id: int, operator: User, next_status_value: str, note: str | None = None) -> Report`

### Requirement

Il sistema deve permettere agli operatori autorizzati di aggiornare lo stato di una segnalazione (FR-13). Il sistema deve convalidare che la transizione sia permessa richiamando la logica di ensure_transition_allowed. Se lo stato viene impostato su "Rejected", è obbligatorio fornire una nota descrittiva (FR-19). L'accesso è limitato agli utenti con ruolo "operator" o "admin".<br>
Requirement Ref: FR-13, FR-19 <br>
Use Case Ref: UC-15, UC-17, UC-18, UC-19, UC-20 <br>

Criterion:
- ruolo dell'operatore (operator)

Predicate:
- operator.role è Role.OPERATOR o Role.ADMIN → valido
- operator.role è Role.CITIZEN → invalido (AuthorizationError)

Criterion:
- logica di transizione (stato attuale del report vs next_status_value)

Predicate:
- la transizione tra lo stato persistito e quello richiesto è ammessa dal grafo degli stati → valido
- la transizione viola le regole di progressione (es.ritorno da uno stato terminale) → invalido (ValidationError)

Criterion: 
- presenza della nota per stato "Rejected" (FR-19)

Predicate: 
- next_status_value == REJECTED AND note non vuota → valido
- next_status_value == REJECTED AND note vuota o None → invalido (ValidationError)

Criterion: 
- esistenza della segnalazione (report_id)

Predicate: 
- report_id esistente nel database → valido
- report_id non esistente → invalido (NotFoundError)

Equivalence Classes (EC)

Per ruolo operatore:

- EC1: utente autorizzato (OPERATOR / ADMIN)
- EC2: utente non autorizzato (CITIZEN)

Per logica transizione:

- EC3: transizione valida secondo la macchina a stati.
- EC4: transizione negata (es. tentativo di riaprire un report RESOLVED).

Per nota di rifiuto:

- EC5: stato diverso da REJECTED (nota opzionale)
- EC6: stato REJECTED con nota valida (stringa non vuota)
- EC7: stato REJECTED con nota assente o vuota.

Per esistenza report:

- EC8: report_id presente a sistema.
- EC9: report_id inesistente o ID negativo.

| TC-ID | report_id | operator | next_status_value | note | EC covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TC5-1 | 101 | User(role=Role.OPERATOR) | ReportStatus.ASSIGNED | "In carico" | EC1, EC3, EC5, EC8 | Report | Report#101 in PENDING_APPROVAL |
| TC5-2 | 101 | User(role=Role.CITIZEN) | ReportStatus.ASSIGNED | "Errore" | EC2, EC8 | AuthorizationError | Report#101 in PENDING_APPROVAL |
| TC5-3 | 101 | User(role=Role.OPERATOR) | ReportStatus.REJECTED | None | EC1, EC7, EC8 | ValidationError | Report#101 in PENDING_APPROVAL |
| TC5-4 | 102 | User(role=Role.OPERATOR) | ReportStatus.ASSIGNED | "Reset" | EC1, EC4, EC8 | ValidationError | Report#102 in RESOLVED |
| TC5-5 | 999 | User(role=Role.OPERATOR) | ReportStatus.ASSIGNED | "Test" | EC1, EC9 | NotFoundError | ID non presente |


Boundary: Autorizzazione (Ruolo)

Testiamo il confine tra il ruolo cittadino (non autorizzato) e operatore (autorizzato).

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-1 | 101 | User(role=Role.OPERATOR) | ReportStatus.ASSIGNED | None | Exact boundary (Min authorized) | Report | Report#101 in PENDING_APPROVAL |
| TCB5-2 | 101 | User(role=Role.ADMIN) | ReportStatus.ASSIGNED | None | Upper boundary (Max authorized) | Report | Report#101 in PENDING_APPROVAL |
| TCB5-3 | 101 | User(role=Role.CITIZEN) | ReportStatus.ASSIGNED | None | Immediately below (Unauthorized) | AuthorizationError | Report#101 in PENDING_APPROVAL |

Boundary: Validazione della nota obbligatoria (FR-19)

Testiamo il limite della stringa note quando lo stato è REJECTED.

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-4 | 101 | User(role=Role.OPERATOR) | ReportStatus.REJECTED | "A" | Exact boundary (min length 1) | Report | Report#101 in PENDING_APPROVAL |
| TCB5-5 | 101 | User(role=Role.OPERATOR) | ReportStatus.REJECTED | "" | Immediately below (empty string) | ValidationError | Report#101 in PENDING_APPROVAL |
| TCB5-6 | 101 | User(role=Role.OPERATOR) | ReportStatus.REJECTED | " " | Immediately below (whitespace) | ValidationError | Report#101 in PENDING_APPROVAL |


Boundary: esistenza del Report (ID)

Testiamo il confine dell'ID nel database.

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-7 | 1 | User(role=Role.OPERATOR) | ReportStatus.ASSIGNED | None | Exact boundary (Min valid ID) | Report | Report#1 esistente |
| TCB5-8 | 0 | User(role=Role.OPERATOR) | ReportStatus.ASSIGNED | None | Immediately below (Invalid ID) | NotFoundError | - |





## 6 `participium.services.report_service.ReportService.list_public_reports`

Suggested test file: `test_public_reports.py`

Prototype: `list_public_reports(category_id: int | None = None, status: ReportStatus | None = None, date_from: datetime | None = None, date_to: datetime | None = None, sort: str = "desc") -> list[Report]`

| TC-ID | category_id | status | date_from | date_to | sort | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ |
|  |  |  |  |  |  |  |  |

## 7 `participium.services.messaging_service.MessagingService.send_message`

Suggested test file: `test_send_message.py`

Prototype: `send_message(report: Report, sender: User, body: str) -> Message`

| TC-ID | report | sender | body | Expected | Fixture |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC-1 | VALID_REPORT | CITIZEN_AUTHOR | VALID_BODY | Message | - |
| TC-2 | VALID_REPORT | OPERATOR_GREEN | VALID_BODY | Message | - |
| TC-3 | VALID_REPORT | ADMIN_USER | VALID_BODY | Message | - |
| TC-4 | VALID_REPORT | CITIZEN_STRANGER | VALID_BODY | AuthorizationError | - |
| TC-5 | VALID_REPORT | OPERATOR_LIGHTS | VALID_BODY | AuthorizationError | - |
| TC-6 | VALID_REPORT | CITIZEN_AUTHOR | "   " | ValidationError | - |
| TC-7 | VALID_REPORT | CITIZEN_AUTHOR | "" | ValidationError | - |
| TC-8 | ORPHAN_REPORT | ADMIN_USER | VALID_BODY | ValidationError | - |
---
**Fixture**:<br>
per i test è necessario che il database sia popolato con gli utenti CITIZEN_AUTHOR, CITIZEN_STRANGER, OPERATOR_GREEN, OPERATOR_LIGHTS e ADMIN_USER.
<br><br>
**Note**: si è ipotizzato che un utente può accedere solo al thread di un proprio report (cioè se il campo reporter_id di report coincide con il campo id dello User di tipo CITIZEN) e che un operatore può rispondere solo nei thread che hanno come categoria la stessa del report (parametro category_id di operatore deve coincidere con quello di report_id). Nello specifico: OPERATOR_GREEN si occupa di categoria CAT_GREEN (la stessa del report fatto da CITIZEN_AUTHOR) e OPERATOR_LIGHTS si occupa di CAT_LIGHTS, incompatibile con quella del VALID_REPORT. Utenti di tipo ADMIN possono accedere a qualsiasi thread.<br>
Il parametro ORPHAN_REPORT serve per coprire il caso in cui un report è pendente, cioè non è più accessibile ma non è stato risolto da un operatore.


## 8 `participium.core.security.verify_password`

Suggested test file: `test_verify_password.py`

Prototype: `verify_password(password: str, password_hash: str) -> bool`

| TC-ID | password | password_hash | Expected | Fixture |
| :---- | :------- | :------------ | :------- | :------ |
| TC-01 | "esempiopassw" | hash(esempiopassw)  | True | Funzione di hash |
| TC-02 | "passerrata" | hash(esempiopassw)  | False | Funzione di hash  |
<!-- | TC-03 | None       | hash("")      | False     |  |
| TC-04 | ""       | None      | False     |  |-->


## 9 `participium.services.notification_service.NotificationService.create_notification`

Suggested test file: `test_create_notification.py`

Prototype: `create_notification(user: User | None, notification_type: NotificationType, title: str, body: str, report: Report | None = None) -> Notification | None`

| TC-ID | user | notification_type | title | body | report | Expected | Fixture |
| :---- | :--- | :---------------- | :---- | :--- | :----- | :------- | :------ |
| TC-01 | None  | SYSTEM | "Creazione Account" | "Creazione account avvenuta"  | None | None | - |
| TC-02 | User | STATUS_CHANGE | "Aggiornamento Stato" | "Stato segnalazione aggiornato" | Report | Notification | Esiste User e Report |
| TC-03 | User | MESSAGE | "Nuovo Messaggio" | "Aggiornamento conversazione operatore" | None | Notification | Esiste User |
| TC-04 | User | MESSAGE | "" | "Aggiornamento conversazione operatore" | None | Notification | Esiste User |
| TC-05 | User | MESSAGE | "Nuovo Messaggio" | "" | None | Notification | Esiste User |


## 10 `participium.services.user_service.UserService.update_profile`

Suggested test file: `test_update_profile.py`

Prototype: `update_profile(user: User, username: str | None = None, first_name: str | None = None, last_name: str | None = None, email_notifications_enabled: bool | None = None, profile_picture: FileStorage | None = None) -> User`

| TC-ID | user | username | first_name | last_name | email_notifications_enabled | profile_picture | Expected | Fixture |
| :---- | :--- | :------- | :--------- | :-------- | :-------------------------- | :-------------- | :------- | :------ |
| TC-01 | `user1` | `"nuovo.nome"` | `"Mario"` | `"Rossi"` | `True` | `FileStorage(filename="av.png")` | `User` aggiornato | `user1` esistente |
| TC-02 | `user1` | `None` | `"SoloNome"` | `None` | `None` | `None` | `User` (solo nome cambiato) | `user1` esistente |
| TC-03 | `user1` | `"user2.preso"` | `None` | `None` | `None` | `None` | `ValidationError` | `user1`, `user2` esistenti |
| TC-04 | `user1` | `None` | `None` | `None` | `None` | `None` | `User` (nessun cambiamento) | `user1` esistente |
| TC-05 | `user1` | `"user.originale"` | `None` | `None` | `None` | `None` | `User` (successo, stesso nick) | `user1` esistente |
| TC-06 | `user1` | `""` | `None` | `None` | `None` | `None` | `ValidationError` | `user1` esistente |
| TC-07 | `user1` | `None` | `None` | `None` | `False` | `FileStorage(filename="new.jpg")` | `User` (notifiche/foto cambiate) | `user1` esistente |
| TC-08 | `user1` | `"   "` | `None` | `None` | `None` | `None` | `ValidationError` | `user1` esistente |
