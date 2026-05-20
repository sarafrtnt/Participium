"""
Funzioni helper condivise dai test e2e.
NON sono fixture pytest — vanno importate direttamente nei file di test.
"""
from participium.core.security import hash_password, generate_token
from participium.models.enums import Role, ReportStatus, NotificationType
from participium.models.category import Category
from participium.models.user import User
from participium.models.report import Report, ReportPhoto, ReportStatusHistory
from participium.models.token import EmailVerificationToken
from participium.models.notification import Notification
from participium.core.utils import utcnow
from datetime import timedelta
 
 
def _make_category(session, name="Roads and Urban Furniture", is_active=True) -> Category:
    cat = Category(name=name, is_active=is_active)
    session.add(cat)
    session.flush()
    return cat
 
 
def _make_user(
    session,
    *,
    username="citizen",
    email="citizen@example.com",
    password="Password1!",
    role=Role.CITIZEN,
    category_id=None,
    is_active=True,
    is_email_verified=True,
) -> User:
    user = User(
        username=username,
        first_name="Test",
        last_name="User",
        email=email,
        password_hash=hash_password(password),
        role=role,
        category_id=category_id,
        is_active=is_active,
        is_email_verified=is_email_verified,
        email_notifications_enabled=True,
    )
    session.add(user)
    session.flush()
    return user
 
 
def _make_report(
    session,
    *,
    reporter_id: int,
    category_id: int,
    status=ReportStatus.PENDING_APPROVAL,
    is_anonymous=False,
    title="Test Report",
) -> Report:
    report = Report(
        title=title,
        description="Test description.",
        latitude=45.0,
        longitude=7.6,
        is_anonymous=is_anonymous,
        status=status,
        reporter_id=reporter_id,
        category_id=category_id,
    )
    session.add(report)
    session.flush()
    session.add(
        ReportStatusHistory(
            report_id=report.id,
            previous_status=None,
            new_status=status,
            note="Created for test.",
            changed_by_id=reporter_id,
        )
    )
    session.flush()
    return report
 
 
def _add_photo(session, report_id: int) -> ReportPhoto:
    photo = ReportPhoto(
        report_id=report_id,
        file_path="test-photo.jpg",
        original_filename="test-photo.jpg",
        content_type="image/jpeg",
    )
    session.add(photo)
    session.flush()
    return photo
 
 
def _make_token(session, user_id: int, *, expired=False, used=False) -> EmailVerificationToken:
    delta = timedelta(hours=-1) if expired else timedelta(hours=48)
    token = EmailVerificationToken(
        user_id=user_id,
        token=generate_token(),
        expires_at=utcnow() + delta,
        is_used=used,
    )
    session.add(token)
    session.flush()
    return token
 
 
def _add_notification(session, user_id: int, report_id=None) -> Notification:
    notif = Notification(
        user_id=user_id,
        report_id=report_id,
        type=NotificationType.STATUS_CHANGE,
        title="Test notification",
        body="Something happened.",
        is_read=False,
    )
    session.add(notif)
    session.flush()
    return notif
 
 
def login(client, email: str, password: str):
    return client.post(
        "/api/v1/auth/login",
        json={"identifier": email, "password": password},
    )
 
 
def register(client, *, username="newuser", email="new@example.com", password="Password1!"):
    return client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "first_name": "New",
            "last_name": "User",
            "email": email,
            "password": password,
        },
    )
 