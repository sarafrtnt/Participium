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
| TC-01 | Pending Approval | Pending Approval | True | * |
| TC-02 | Pending Approval | Assigned | True |  |
| TC-03 | Pending Approval | Rejected | True |  |
| TC-04 | Pending Approval | In Progress | Exception |  |
| TC-05 | Pending Approval | Resolved | Exception |  |
| TC-06 | Assigned | Assigned | True |  |
| TC-07 | Assigned | In Progress | True |  |
| TC-08 | Assigned | Suspended | True |  |
| TC-09 | Assigned | Pending Approval | Exception |  |
| TC-10 | Assigned | Resolved | True |  |
| TC-11 | In Progress | In Progress | True |  |
| TC-12 | In Progress | Suspended | True |  |
| TC-13 | In Progress | Resolved | True |  |
| TC-14 | In Progress | Assigned | Exception |  |
| TC-15 | In Progress | Rejected | Exception |  |
| TC-16 | In Progress | Pending Approval | Exception |  |
| TC-17 | Pending Approval | Suspended | Exception |  |
| TC-18 | Assigned | Rejected | Exception |  |
| TC-19 | Suspended | Suspended | True |  |
| TC-20 | Suspended | In Progress | True |  |
| TC-21 | Suspended | Resolved | True |  |
| TC-22 | Suspended | Assigned | Exception |  |
| TC-23 | Suspended | Rejected | Exception |  |
| TC-24 | Suspended | Pending Approval | Exception |  |
| TC-25 | Rejected | Rejected | True |  |
| TC-26 | Rejected | In Progress | Exception |  |
| TC-27 | Rejected | Resolved | Exception |  |
| TC-28 | Rejected | Assigned | Exception |  |
| TC-29 | Rejected | Suspended | Exception |  |
| TC-30 | Rejected | Pending Approval | Exception |  |
| TC-31 | Resolved | Resolved | True |  |
| TC-32 | Resolved | In Progress | Exception |  |
| TC-33 | Resolved | Rejected | Exception |  |
| TC-34 | Resolved | Assigned | Exception |  |
| TC-35 | Resolved | Suspended | Exception |  |
| TC-36 | Resolved | Pending Approval | Exception |  |
| TC-37 | None | None | Exception |  |

N.B. per tutti i casi la fixture comprende l'esistenza di un report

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
| TC-01 | "corretta" | hash(esempiopassw)  | True | Funzione di hash |
| TC-02 | "passerrata" | hash(esempiopassw)  | False | Funzione di hash  |
| TC-03 | "corretta"   | "INVALID"      | False     |  |
| TC-04 | ""       | "INVALID"      | False     |  |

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
