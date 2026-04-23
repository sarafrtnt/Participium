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

## 2 `participium.core.utils.parse_date`

Suggested test file: `test_parse_date.py`

Prototype: `parse_date(value: str | None) -> datetime | None`

| TC-ID | value | Expected | Fixture |
| :---- | :---- | :------- | :------ |
| TC-01 | `None` | `None` | - |
| TC-02 | `""` | `None` | - |
| TC-03 | `"2026-04-18T10:00:00"` | `datetime(2026, 4, 18, 10, 0, 0)`| - |
| TC-04 | `"2026-04-18"` | `datetime(2026, 4, 18)` | - |
| TC-05 | `"18-04-2026"` | `ValueError` | - |
| TC-06 | `"2026-13-01"` | `ValueError` | - |
| TC-07 | `"non-una-data"` | `ValueError` | - |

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
| :---- | :------- | :---------- | :---- | :---------- | :------- | :-------- | :----- | :----------- | :------- | :------ |
|  |  |  |  |  |  |  |  |  |  |  |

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
| :---- | :----- | :----- | :--- | :------- | :------ |
|  |  |  |  |  |  |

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
| TC-01 | `user1` | `"nuovo.nome"` | `"Mario"` | `"Rossi"` | `True` | `FileStorage(filename="av.png")` | `User` aggiornato | `user1` esistente |
| TC-02 | `user1` | `None` | `"SoloNome"` | `None` | `None` | `None` | `User` (solo nome cambiato) | `user1` esistente |
| TC-03 | `user1` | `"user2.preso"` | `None` | `None` | `None` | `None` | `ValidationError` | `user1`, `user2` esistenti |
| TC-04 | `user1` | `None` | `None` | `None` | `None` | `None` | `User` (nessun cambiamento) | `user1` esistente |
| TC-05 | `user1` | `"user.originale"` | `None` | `None` | `None` | `None` | `User` (successo, stesso nick) | `user1` esistente |
| TC-06 | `user1` | `""` | `None` | `None` | `None` | `None` | `ValidationError` | `user1` esistente |
| TC-07 | `user1` | `None` | `None` | `None` | `False` | `FileStorage(filename="new.jpg")` | `User` (notifiche/foto cambiate) | `user1` esistente |
| TC-08 | `user1` | `"   "` | `None` | `None` | `None` | `None` | `ValidationError` | `user1` esistente |