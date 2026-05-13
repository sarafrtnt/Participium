from __future__ import annotations

from datetime import datetime
from unittest.mock import Mock

from participium.core.serialization import ( _media_url, _serialize_party, _serialize_reporter,
    _viewer_follows_report,serialize_category,serialize_message,serialize_notification,serialize_photo,
    serialize_report_detail,serialize_report_summary,serialize_user,)

from participium.models.enums import NotificationType, ReportStatus, Role


def make_user(
    *,
    user_id: int = 1,
    role: Role = Role.CITIZEN,
    first_name: str = "Mario",
    last_name: str = "Rossi",
    username: str = "mario",
    category_id: int | None = None, ) -> Mock:
    
    user = Mock()
    user.id = user_id
    user.first_name = first_name
    user.last_name = last_name
    user.username = username
    user.email = "user@example.com"
    user.role = role
    user.category_id = category_id

    user.is_active = True
    user.is_email_verified = True
    user.email_notifications_enabled = True

    user.profile_picture_path = "avatar.png"
    user.created_at = None

    return user


def make_category() -> Mock:
    category = Mock()

    category.id = 1
    category.name = "Roads"
    category.is_active = True
    category.created_at = None

    return category


def make_report(
    *,
    status: ReportStatus = ReportStatus.RESOLVED,
    reporter: Mock | None = None,
    anonymous: bool = False,) -> Mock:
    report = Mock()

    report.id = 100
    report.title = "Broken streetlight"
    report.description = "Description"
    report.category = make_category()
    report.status = status
    report.rejection_reason = None
    report.is_anonymous = anonymous
    report.reporter = reporter
    report.reporter_id = reporter.id if reporter else None
    report.category_id = 1
    report.latitude = 10.0
    report.longitude = 20.0
    report.photos = []
    report.followers = []
    report.created_at = datetime(2024, 1, 1)
    report.updated_at = datetime(2024, 1, 2)
    report.status_history = []
    report.messages = []

    return report


def test_serialize_category() -> None:
    result = serialize_category(make_category())

    assert result["name"] == "Roads"


def test_serialize_user() -> None:
    user = make_user()
    user.category = make_category()

    result = serialize_user(user)

    assert result["role"] == "citizen"
    assert result["profile_picture_url"] == "/static/uploads/avatar.png"


def test_serialize_notification() -> None:
    notification = Mock()

    notification.id = 1
    notification.type = NotificationType.MESSAGE
    notification.title = "Title"
    notification.body = "Body"
    notification.report_id = 10
    notification.is_read = False
    notification.created_at = None

    result = serialize_notification(notification)

    assert result["type"] == "message"


def test_serialize_message() -> None:
    message = Mock()

    message.id = 1
    message.report_id = 10
    message.body = "Hello"
    message.sender = make_user()
    message.recipient = make_user(user_id=2)
    message.created_at = None

    result = serialize_message(message)

    assert result["sender"]["display_name"] == "Mario Rossi"


def test_serialize_photo() -> None:
    photo = Mock()

    photo.id = 1
    photo.file_path = "photo.jpg"
    photo.original_filename = "photo.jpg"
    photo.content_type = "image/jpeg"

    result = serialize_photo(photo)

    assert result["url"] == "/static/uploads/photo.jpg"


def test_media_url() -> None:
    assert _media_url(None) is None
    assert _media_url("") is None
    assert _media_url("avatar.png") == "/static/uploads/avatar.png"


def test_serialize_party_deleted_user() -> None:
    result = _serialize_party(None)

    assert result["display_name"] == "Deleted User"


def test_serialize_party_user() -> None:
    result = _serialize_party(make_user())

    assert result["display_name"] == "Mario Rossi"


def test_serialize_reporter_deleted_reporter() -> None:
    report = make_report(reporter=None)

    result = _serialize_reporter(report)

    assert result["display_name"] == "Deleted Citizen"


def test_serialize_reporter_non_anonymous() -> None:
    report = make_report(reporter=make_user())

    result = _serialize_reporter(report)

    assert result["display_name"] == "Mario Rossi"


def test_serialize_reporter_anonymous_without_viewer() -> None:
    report = make_report(
        reporter=make_user(),
        anonymous=True,
    )

    result = _serialize_reporter(report)

    assert result["display_name"] == "Anonymous Citizen"


def test_serialize_reporter_admin_can_see_identity() -> None:
    report = make_report(
        reporter=make_user(),
        anonymous=True,
    )

    viewer = make_user(role=Role.ADMIN)

    result = _serialize_reporter(report, viewer)

    assert result["display_name"] == "Mario Rossi"


def test_serialize_reporter_operator_same_category() -> None:
    report = make_report(
        reporter=make_user(),
        anonymous=True,
    )

    viewer = make_user(
        user_id=99,
        role=Role.OPERATOR,
        category_id=1,
    )

    result = _serialize_reporter(report, viewer)

    assert result["display_name"] == "Mario Rossi"


def test_serialize_reporter_owner_can_see_identity() -> None:
    reporter = make_user(user_id=1)

    report = make_report(
        reporter=reporter,
        anonymous=True,
    )

    viewer = make_user(user_id=1)

    result = _serialize_reporter(report, viewer)

    assert result["display_name"] == "Mario Rossi"


def test_serialize_reporter_hides_identity() -> None:
    report = make_report(
        reporter=make_user(),
        anonymous=True,
    )

    viewer = make_user(user_id=999)

    result = _serialize_reporter(report, viewer)

    assert result["display_name"] == "Anonymous Citizen"


def test_viewer_follows_report() -> None:
    viewer = make_user(user_id=10)

    follower = Mock()
    follower.user_id = 10

    report = make_report()
    report.followers = [follower]

    assert _viewer_follows_report(report, viewer) is True


def test_viewer_does_not_follow_report() -> None:
    viewer = make_user(user_id=10)

    follower = Mock()
    follower.user_id = 99

    report = make_report()
    report.followers = [follower]

    assert _viewer_follows_report(report, viewer) is False


def test_viewer_follows_report_without_viewer() -> None:
    assert _viewer_follows_report(make_report()) is False


def test_serialize_report_summary() -> None:
    report = make_report(reporter=make_user())

    photo = Mock()

    photo.id = 1
    photo.file_path = "photo.jpg"
    photo.original_filename = "photo.jpg"
    photo.content_type = "image/jpeg"

    report.photos = [photo]

    follower = Mock()
    follower.user_id = 99

    report.followers = [follower]

    viewer = make_user(user_id=99, role=Role.ADMIN)

    result = serialize_report_summary(report, viewer)

    assert result["followers_count"] == 1
    assert result["is_followed_by_current_user"] is True


def test_serialize_report_summary_without_dates() -> None:
    report = make_report()

    report.created_at = None
    report.updated_at = None

    result = serialize_report_summary(report)

    assert result["created_at"] is None
    assert result["updated_at"] is None


def test_serialize_report_detail_without_messages() -> None:
    report = make_report(reporter=make_user())

    history_item = Mock()
    history_item.id = 1
    history_item.previous_status = None
    history_item.new_status = ReportStatus.RESOLVED
    history_item.note = "Resolved"
    history_item.changed_by = make_user(role=Role.OPERATOR)
    history_item.created_at = datetime(2024, 1, 2)

    report.status_history = [history_item]
    result = serialize_report_detail(
        report,
        include_messages=False,
    )

    assert result["can_access_messages"] is False
    assert "messages" not in result


def test_serialize_report_detail_with_messages() -> None:
    report = make_report(reporter=make_user())

    message = Mock()

    message.id = 1
    message.report_id = 100
    message.body = "Hello"
    message.sender = make_user()
    message.recipient = make_user(user_id=2)
    message.created_at = datetime(2024, 1, 5)

    report.messages = [message]

    history_item = Mock()
    history_item.id = 1
    history_item.previous_status = ReportStatus.ASSIGNED
    history_item.new_status = ReportStatus.RESOLVED
    history_item.note = "Resolved"
    history_item.changed_by = make_user()
    history_item.created_at = datetime(2024, 1, 2)

    report.status_history = [history_item]
    result = serialize_report_detail(report, include_messages=True,)

    assert result["can_access_messages"] is True
    assert len(result["messages"]) == 1
    assert result["status_history"][0]["previous_status"] == "assigned"
