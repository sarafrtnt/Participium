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
| TC-01 | `"2026-04-19T11:42:00"` | `datetime("2026-04-19T11:42:00")` | - |
| TC-02 | `""` | `None` | - |
| TC-03 | `None` | `None` | - |
| TC-04 | `"19-04-2026"` | `ValueError` | - |
| TC-05 | `"2026-13-01"` | `ValueError` | - |
| TC-06 | `"2023-02-29"` | `ValueError` | - |
| TC-07 | `"2026-04-31"` | `ValueError` | - |
| TC-08 | `"1500-13-01"` | `ValueError` | - |
| TC-09 | `"2026.04.19"` | `ValueError` | - |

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
| TC-01 | `None`  | `SYSTEM` | `"Creazione Account"` | `"Creazione account avvenuta"`  | `None` | `None` | - |
| TC-02 | `User` | `STATUS_CHANGE` | `"Aggiornamento Stato"` | `"Stato segnalazione aggiornato"` | `Report` | `Notification` | Esiste `User` e `Report` |
| TC-03 | `User` | `MESSAGE` | `"Nuovo Messaggio"` | `"Aggiornamento conversazione operatore"` | `None` | `Notification` | Esiste `User` |
| TC-04 | `User` | `MESSAGE` | `""` | `"Aggiornamento conversazione operatore"` | `None` | `Notification` | Esiste User |
| TC-05 | `User` | `MESSAGE` | `"Nuovo Messaggio"` | `""` | `None` | `Notification` | Esiste `User` |

Ho aggiunto ulteriori test per soddisfare la coverage della funzione, in particolare la seguente parte di funzione:

```python
if user.email_notifications_enabled:
    try:
        self.email_gateway.send(user.email, title, body)
    except Exception:
        logger.exception("Email notification delivery failed for user_id=%s", user.id)
```

| TC-ID | email_enabled | simulate_error | Expected | Fixture |
| :---- | :---- | :---- | :---- | :----- |
| TC-06 | `True` | `False` | `True` | - |
| TC-07 | `False` | `False` | `False` | - |
| TC-08 | `True` | `True` | `True` | - |

## 10 `participium.services.user_service.UserService.update_profile`

Suggested test file: `test_update_profile.py`

Prototype: `update_profile(user: User, username: str | None = None, first_name: str | None = None, last_name: str | None = None, email_notifications_enabled: bool | None = None, profile_picture: FileStorage | None = None) -> User`

| TC-ID | user | username | first_name | last_name | email_notifications_enabled | profile_picture | Expected | Fixture |
| :---- | :--- | :------- | :--------- | :-------- | :-------------------------- | :-------------- | :------- | :------ |
|  |  |  |  |  |  |  |  |  |
