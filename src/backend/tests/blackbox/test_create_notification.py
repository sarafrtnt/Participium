from __future__ import annotations
from mailbox import Message
from participium.models.enums import NotificationType, ReportStatus
from participium.models.notification import Notification
from participium.models.report import Report, ReportFollower, ReportPhoto, ReportStatusHistory
from participium.models.user import User

from participium.services.notification_service import NotificationService

USER_RECEIVER_1 = User(
    id=1,
    username="maria.rossi",
    first_name="Maria",
    last_name="Rossi",
    email="maria.rossi@example.com",
    password_hash="HASHED_PASSWORD_101",
    is_active=True,
    is_email_verified=True,
)

USER_RECEIVER_2 = User(
    id=2,
    username="marco.verdi",
    first_name="Marco",
    last_name="Verdi",
    email="marco.verdi@example.com",
    password_hash="HASHED_PASSWORD_102",
    is_active=True,
    is_email_verified=False,
)

ACTIVE_REPORT = Report(
    id = 1,
    title = "Strada inagibile",
    description = "Strada inagibile per via di una buca",
    latitude = 45.063329059636985,
    longitude =  7.66190021526449,
    is_anonymous = False,
    status = ReportStatus.PENDING_APPROVAL, 
    rejection_reason = None,
    reporter_id = 1,
    category_id =  2,
    reporter = USER_RECEIVER_1,
    category = "Roads and Urban Furniture",
    photos =  list["ReportPhoto"],
    status_history =  list["ReportStatusHistory"],
    followers = list["ReportFollower"], 
    messages= list["Message"],
)

STATUS_CHANGE_NOTIFICATION = Notification(
    id =  1,
    user_id = 1,
    report_id = 1,
    type = NotificationType.STATUS_CHANGE, 
    title = "Aggiornamento Stato",
    body = "Stato segnalazione aggiornato",
    is_read = False,
    user = USER_RECEIVER_1,
    report = ACTIVE_REPORT,
)

MESSAGE_NOTIFICATION = Notification(
    id = 2,
    user_id = 2,
    report_id = None, 
    type = NotificationType.MESSAGE,
    title = "Nuovo Messaggio",
    body = "Aggiornamento conversazione operatore",
    is_read = False,
    user = USER_RECEIVER_2,
    report = None,
)

@pytest.mark.parametrize("user, n_type, title, body, report, expected", [
    (USER_RECEIVER_1, NotificationType.STATUS_CHANGE, "Aggiornamento Stato", "Stato segnalazione aggiornato", ACTIVE_REPORT, STATUS_CHANGE_NOTIFICATION),
    (USER_RECEIVER_2, NotificationType.MESSAGE, "Nuovo Messaggio", "Aggiornamento conversazione operatore", None, MESSAGE_NOTIFICATION),
    (None, NotificationType.SYSTEM, "Creazione Account", "Creazione account avvenuta", None, None),
    (USER_RECEIVER_2, NotificationType.MESSAGE, "", "Aggiornamento conversazione operatore", None, "???"),
    (USER_RECEIVER_2, NotificationType.MESSAGE, "Nuovo Messaggio", "", None, "???"),
])

def test_create_notification_logic(user, notification_type, title, body, report, expected):
    
    assert isinstance(user, User)
    assert isinstance(report, Report)
    assert isinstance(notification_type, NotificationType)

    result = NotificationService.create_notification(
        user = user,
        notification_type = notification_type,
        title = title,
        body = body,
        report = report,
    )
    
    if expected is None:
        assert result is None
    else: 
        assert result == expected