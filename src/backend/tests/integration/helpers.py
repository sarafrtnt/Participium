"""
Funzioni helper per i test di integrazione.
 
Inseriscono oggetti direttamente nel DB tramite la sessione SQLAlchemy.
Differenza con tests/factories.py:
  - factories.py  → oggetti in-memory senza DB (per unit test)
  - helpers.py    → oggetti persistiti nel DB (per integration test)
 
Ogni funzione chiama session.flush() (non commit) per ottenere l'id
assegnato dal DB lasciando al test il controllo sul commit.
"""
from __future__ import annotations
 
from datetime import datetime
from io import BytesIO
 
from werkzeug.datastructures import FileStorage
 
from participium.core.security import hash_password
from participium.models.category import Category
from participium.models.enums import ReportStatus, Role
from participium.models.report import Report, ReportFollower, ReportPhoto, ReportStatusHistory
from participium.models.user import User
 
 
def seed_category(
    session,
    name: str = "Roads",
    is_active: bool = True,
) -> Category:
    cat = Category(name=name, is_active=is_active)
    session.add(cat)
    session.flush()
    return cat
 
 
def seed_user(
    session,
    username: str = "mario.rossi",
    email: str = "mario@example.com",
    password: str = "secret123",
    role: Role = Role.CITIZEN,
    category_id: int | None = None,
    is_active: bool = True,
    is_email_verified: bool = True,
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
 
 
def seed_report(
    session,
    reporter_id: int,
    category_id: int,
    status: ReportStatus = ReportStatus.PENDING_APPROVAL,
    title: str = "Test Report",
    is_anonymous: bool = False,
    created_at: datetime | None = None,
) -> Report:
    report = Report(
        title=title,
        description="Test description.",
        latitude=45.07,
        longitude=7.68,
        is_anonymous=is_anonymous,
        status=status,
        reporter_id=reporter_id,
        category_id=category_id,
    )
    if created_at is not None:
        report.created_at = created_at
    session.add(report)
    session.flush()
    session.add(ReportStatusHistory(
        report_id=report.id,
        previous_status=None,
        new_status=status,
        note="Created for test.",
        changed_by_id=reporter_id,
    ))
    session.flush()
    return report
 
 
def seed_photo(
    session,
    report_id: int,
    file_path: str = "test.jpg",
) -> ReportPhoto:
    photo = ReportPhoto(
        report_id=report_id,
        file_path=file_path,
        original_filename=file_path,
        content_type="image/jpeg",
    )
    session.add(photo)
    session.flush()
    return photo
 
 
def seed_follower(
    session,
    report_id: int,
    user_id: int,
) -> ReportFollower:
    follower = ReportFollower(report_id=report_id, user_id=user_id)
    session.add(follower)
    session.flush()
    return follower
 
 
def make_file_storage(
    filename: str = "photo.jpg",
    content: bytes = b"fake-image",
) -> FileStorage:
    """Crea un FileStorage in-memory — usato nei test di service."""
    return FileStorage(
        stream=BytesIO(content),
        filename=filename,
        content_type="image/jpeg",
    )