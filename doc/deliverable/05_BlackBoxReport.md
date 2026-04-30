## 1 `participium.services.auth_service.AuthService.authenticate`

Suggested test file: `test_authenticate.py`

Prototype: `authenticate(identifier: str, password: str) -> User`

| TC-ID | identifier | password | Expected | Fixture |
| :---- | :--------- | :------- | :------- | :------ |
|  |  |  |  |  |

## 2 `participium.core.utils.parse_date`

Suggested test file: `test_parse_date.py`

Prototype: `parse_date(value: str | None) -> datetime | None`

| TC-ID | value | Expected | Fixture |
| :---- | :---- | :------- | :------ |
|  |  |  |  |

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

| TC-ID | current_status | next_status | Expected | Fixture |
| :---- | :------------- | :---------- | :------- | :------ |
|  |  |  |  |  |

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

| TC-ID | report_id | operator | next_status_value | note | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :------ |
|  |  |  |  |  |  |  |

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
| TC-1 | VALID_REPORT | CITIZEN_AUTHOR | VALID_BODY | Message | VALID_REPORT, CITIZEN_AUTHOR |
| TC-2 | VALID_REPORT | OPERATOR_GREEN | VALID_BODY | Message | VALID_REPORT, OPERATOR_GREEN |
| TC-3 | VALID_REPORT | ADMIN_USER | VALID_BODY | Message | VALID_REPORT, ADMIN_USER |
| TC-4 | VALID_REPORT | CITIZEN_STRANGER | VALID_BODY | AuthorizationError | VALID_REPORT, CITIZEN_STRANGER |
| TC-5 | VALID_REPORT | OPERATOR_LIGHTS | VALID_BODY | AuthorizationError | VALID_REPORT, OPERATOR_LIGHTS |
| TC-6 | VALID_REPORT | CITIZEN_AUTHOR | "   " | ValidationError | VALID_REPORT, CITIZEN_AUTHOR |
| TC-7 | VALID_REPORT | CITIZEN_AUTHOR | "" | ValidationError | VALID_REPORT, CITIZEN_AUTHOR |
| TC-8 | REPORT_NO_CAT | ADMIN_USER | VALID_BODY | ValidationError | REPORT_NO_CAT, ADMIN_USER |
| TC-9 | REPORT_NO_REP | ADMIN_USER | VALID_BODY | ValidationError | REPORT_NO_REP, ADMIN_USER |
---
**Note**: si è ipotizzato che un utente può accedere solo al thread di un proprio report (cioè se il campo reporter_id di report coincide con il campo id dello User di tipo CITIZEN) e che un operatore può rispondere solo nei thread che hanno come categoria la stessa del report (parametro category_id di operatore deve coincidere con quello di report_id). Nello specifico: OPERATOR_GREEN si occupa di categoria CAT_GREEN (la stessa del report fatto da CITIZEN_AUTHOR) e OPERATOR_LIGHTS si occupa di CAT_LIGHTS, incompatibile con quella del VALID_REPORT. Utenti di tipo ADMIN possono accedere a qualsiasi thread.<br>
I test 8 e 9 usano REPORT_NO_CAT per un report che non ha category_id (dunque nessun operatore può rispondere) e REPORT_NO_REP per un report senza reporter_id (nessuno User può accedere al thread).

## 8 `participium.core.security.verify_password`

Suggested test file: `test_verify_password.py`

Prototype: `verify_password(password: str, password_hash: str) -> bool`

| TC-ID | password | password_hash | Expected | Fixture |
| :---- | :------- | :------------ | :------- | :------ |
|  |  |  |  |  |

## 9 `participium.services.notification_service.NotificationService.create_notification`

Suggested test file: `test_create_notification.py`

Prototype: `create_notification(user: User | None, notification_type: NotificationType, title: str, body: str, report: Report | None = None) -> Notification | None`

| TC-ID | user | notification_type | title | body | report | Expected | Fixture |
| :---- | :--- | :---------------- | :---- | :--- | :----- | :------- | :------ |
|  |  |  |  |  |  |  |  |

## 10 `participium.services.user_service.UserService.update_profile`

Suggested test file: `test_update_profile.py`

Prototype: `update_profile(user: User, username: str | None = None, first_name: str | None = None, last_name: str | None = None, email_notifications_enabled: bool | None = None, profile_picture: FileStorage | None = None) -> User`

| TC-ID | user | username | first_name | last_name | email_notifications_enabled | profile_picture | Expected | Fixture |
| :---- | :--- | :------- | :--------- | :-------- | :-------------------------- | :-------------- | :------- | :------ |
|  |  |  |  |  |  |  |  |  |
