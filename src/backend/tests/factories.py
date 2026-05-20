from participium.models.user import User
from participium.models.category import Category
from participium.models.report import Report
from participium.models.enums import Role, ReportStatus
 
 
def make_category(id=1, name="Roads", is_active=True):
    c = Category(name=name, is_active=is_active)
    c.id = id
    return c
 
 
def make_user(id=1, role=Role.CITIZEN, category_id=None, is_active=True, is_email_verified=True):
    u = User(
        username=f"user{id}",
        first_name="Test",
        last_name="User",
        email=f"user{id}@example.com",
        password_hash="hash",
        role=role,
        category_id=category_id,
        is_active=is_active,
        is_email_verified=is_email_verified,
        email_notifications_enabled=True,
    )
    u.id = id
    return u
 
 
def make_report(id=1, status=ReportStatus.PENDING_APPROVAL, reporter_id=1,
                category_id=1, is_anonymous=False):
    r = Report(
        title="Test report",
        description="Desc",
        latitude=45.0,
        longitude=7.6,
        is_anonymous=is_anonymous,
        status=status,
        reporter_id=reporter_id,
        category_id=category_id,
    )
    r.id = id
    r.photos = []
    r.status_history = []
    r.followers = []
    r.messages = []
    r.category = make_category(id=category_id)
    r.reporter = make_user(id=reporter_id) if reporter_id else None
    return r