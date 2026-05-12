from __future__ import annotations

from datetime import datetime
from unittest.mock import Mock

from participium.models.enums import Role, ReportStatus
from participium.models.enums import Role, NotificationType, ReportStatus
from participium.core.serialization import (
    serialize_user,
    serialize_category,
    serialize_notification,
    serialize_message,
    serialize_photo,
    _media_url,
    _serialize_party,
    _serialize_reporter,
    _viewer_follows_report,
    serialize_report_summary,
    serialize_report_detail,
)

def test_serialize_category() -> None:
    category = Mock()

    category.id = 1
    category.name = "Roads"
    category.is_active = True
    category.created_at = datetime(2024, 1, 1)

    result = serialize_category(category)

    assert result["id"] == 1
    assert result["name"] == "Roads"
    assert result["is_active"] is True
    assert result["created_at"] == "2024-01-01T00:00:00"

def test_serialize_user() -> None:
    category = Mock()
    category.id = 5
    category.name = "Roads"
    category.is_active = True
    category.created_at = None

    user = Mock()

    user.id = 10
    user.username = "mario"
    user.first_name = "Mario"
    user.last_name = "Rossi"
    user.email = "mario@example.com"
    user.role = Role.CITIZEN
    user.category_id = 5
    user.category = category
    user.is_active = True
    user.is_email_verified = True
    user.email_notifications_enabled = True
    user.profile_picture_path = "avatar.png"
    user.created_at = None

    result = serialize_user(user)

    assert result["id"] == 10
    assert result["role"] == "citizen"
    assert result["profile_picture_url"] == "/static/uploads/avatar.png"

def test_serialize_notification() -> None:
    notification = Mock()

    notification.id = 1
    notification.type = NotificationType.MESSAGE
    notification.title = "Title"
    notification.body = "Body"
    notification.report_id = 20
    notification.is_read = False
    notification.created_at = None

    result = serialize_notification(notification)

    assert result["type"] == "message"
    assert result["title"] == "Title"

def test_serialize_message() -> None:
    sender = Mock()
    sender.id = 1
    sender.first_name = "Mario"
    sender.last_name = "Rossi"
    sender.username = "mario"
    sender.role = Role.CITIZEN

    recipient = Mock()
    recipient.id = 2
    recipient.first_name = "Luigi"
    recipient.last_name = "Verdi"
    recipient.username = "luigi"
    recipient.role = Role.OPERATOR

    message = Mock()

    message.id = 10
    message.report_id = 20
    message.body = "Hello"
    message.sender = sender
    message.recipient = recipient
    message.created_at = None

    result = serialize_message(message)

    assert result["body"] == "Hello"
    assert result["sender"]["display_name"] == "Mario Rossi"


def test_serialize_report_summary() -> None:
    category = Mock()
    category.id = 1
    category.name = "Roads"
    category.is_active = True
    category.created_at = None

    photo = Mock()
    photo.id = 10
    photo.file_path = "photo.jpg"
    photo.original_filename = "photo.jpg"
    photo.content_type = "image/jpeg"

    follower = Mock()
    follower.user_id = 99

    reporter = Mock()
    reporter.id = 50
    reporter.first_name = "Mario"
    reporter.last_name = "Rossi"
    reporter.username = "mario"
    reporter.role = Role.CITIZEN

    viewer = Mock()
    viewer.id = 99
    viewer.role = Role.ADMIN

    report = Mock()

    report.id = 100
    report.title = "Broken streetlight"
    report.description = "Lamp not working"
    report.category = category
    report.status = ReportStatus.RESOLVED
    report.rejection_reason = None
    report.is_anonymous = False
    report.reporter = reporter
    report.reporter_id = reporter.id
    report.category_id = 1
    report.latitude = 10.5
    report.longitude = 20.5
    report.photos = [photo]
    report.followers = [follower]
    report.created_at = datetime(2024, 1, 1)
    report.updated_at = datetime(2024, 1, 2)

    result = serialize_report_summary(report, viewer)

    assert result["id"] == 100
    assert result["title"] == "Broken streetlight"
    assert result["category"]["name"] == "Roads"
    assert result["status"] == ReportStatus.RESOLVED.value
    assert result["followers_count"] == 1
    assert result["is_followed_by_current_user"] is True
    assert result["photos"][0]["url"] == "/static/uploads/photo.jpg"
    assert result["created_at"] == "2024-01-01T00:00:00"
    assert result["updated_at"] == "2024-01-02T00:00:00"


def test_serialize_report_summary_without_dates_or_photos() -> None:
    category = Mock()
    category.id = 1
    category.name = "Roads"
    category.is_active = True
    category.created_at = None

    report = Mock()

    report.id = 1
    report.title = "Title"
    report.description = "Description"
    report.category = category
    report.status = ReportStatus.PENDING_APPROVAL
    report.rejection_reason = None
    report.is_anonymous = True
    report.reporter = None
    report.latitude = None
    report.longitude = None
    report.photos = []
    report.followers = []
    report.created_at = None
    report.updated_at = None

    result = serialize_report_summary(report)

    assert result["photos"] == []
    assert result["followers_count"] == 0
    assert result["created_at"] is None
    assert result["updated_at"] is None


def test_serialize_report_detail_without_messages() -> None:
    category = Mock()
    category.id = 1
    category.name = "Roads"
    category.is_active = True
    category.created_at = None

    reporter = Mock()
    reporter.id = 1
    reporter.first_name = "Mario"
    reporter.last_name = "Rossi"
    reporter.username = "mario"
    reporter.role = Role.CITIZEN

    changed_by = Mock()
    changed_by.id = 2
    changed_by.first_name = "Luigi"
    changed_by.last_name = "Verdi"
    changed_by.username = "luigi"
    changed_by.role = Role.OPERATOR

    history_item = Mock()
    history_item.id = 1
    history_item.previous_status = None
    history_item.new_status = ReportStatus.RESOLVED
    history_item.note = "Resolved"
    history_item.changed_by = changed_by
    history_item.created_at = datetime(2024, 1, 2)

    report = Mock()

    report.id = 100
    report.title = "Broken streetlight"
    report.description = "Description"
    report.category = category
    report.status = ReportStatus.RESOLVED
    report.rejection_reason = None
    report.is_anonymous = False
    report.reporter = reporter
    report.reporter_id = reporter.id
    report.category_id = 1
    report.latitude = 1.0
    report.longitude = 2.0
    report.photos = []
    report.followers = []
    report.created_at = datetime(2024, 1, 1)
    report.updated_at = datetime(2024, 1, 3)

    report.status_history = [history_item]
    report.messages = []

    result = serialize_report_detail(
        report,
        include_messages=False,
    )

    assert result["can_access_messages"] is False

    assert len(result["status_history"]) == 1

    assert result["status_history"][0]["previous_status"] is None

    assert "messages" not in result


def test_serialize_report_detail_with_messages() -> None:
    category = Mock()
    category.id = 1
    category.name = "Roads"
    category.is_active = True
    category.created_at = None

    sender = Mock()
    sender.id = 1
    sender.first_name = "Mario"
    sender.last_name = "Rossi"
    sender.username = "mario"
    sender.role = Role.CITIZEN

    recipient = Mock()
    recipient.id = 2
    recipient.first_name = "Luigi"
    recipient.last_name = "Verdi"
    recipient.username = "luigi"
    recipient.role = Role.OPERATOR

    message = Mock()
    message.id = 10
    message.report_id = 100
    message.body = "Hello"
    message.sender = sender
    message.recipient = recipient
    message.created_at = datetime(2024, 1, 5)

    history_item = Mock()
    history_item.id = 1
    history_item.previous_status = ReportStatus.ASSIGNED
    history_item.new_status = ReportStatus.RESOLVED
    history_item.note = "Resolved"
    history_item.changed_by = sender
    history_item.created_at = datetime(2024, 1, 2)

    report = Mock()

    report.id = 100
    report.title = "Broken streetlight"
    report.description = "Description"
    report.category = category
    report.status = ReportStatus.RESOLVED
    report.rejection_reason = None
    report.is_anonymous = False
    report.reporter = sender
    report.reporter_id = sender.id
    report.category_id = 1
    report.latitude = 1.0
    report.longitude = 2.0
    report.photos = []
    report.followers = []
    report.created_at = datetime(2024, 1, 1)
    report.updated_at = datetime(2024, 1, 3)

    report.status_history = [history_item]
    report.messages = [message]

    result = serialize_report_detail(
        report,
        include_messages=True,
    )

    assert result["can_access_messages"] is True

    assert len(result["messages"]) == 1

    assert result["messages"][0]["body"] == "Hello"

    assert result["status_history"][0]["previous_status"] == "assigned"


def test_serialize_photo() -> None:
    photo = Mock()

    photo.id = 1
    photo.file_path = "photo.jpg"
    photo.original_filename = "original.jpg"
    photo.content_type = "image/jpeg"

    result = serialize_photo(photo)

    assert result["url"] == "/static/uploads/photo.jpg"

def test_media_url_returns_none_for_empty_path() -> None:
    assert _media_url(None) is None
    assert _media_url("") is None

def test_media_url_builds_static_path() -> None:
    result = _media_url("avatar.png")

    assert result == "/static/uploads/avatar.png"

def test_serialize_party_deleted_user() -> None:
    result = _serialize_party(None)

    assert result["id"] is None
    assert result["display_name"] == "Deleted User"

def test_serialize_party_user() -> None:
    user = Mock()

    user.id = 1
    user.first_name = "Mario"
    user.last_name = "Rossi"
    user.username = "mario"
    user.role = Role.CITIZEN

    result = _serialize_party(user)

    assert result["display_name"] == "Mario Rossi"
    assert result["role"] == "citizen"

def test_serialize_party_user() -> None:
    user = Mock()

    user.id = 1
    user.first_name = "Mario"
    user.last_name = "Rossi"
    user.username = "mario"
    user.role = Role.CITIZEN

    result = _serialize_party(user)

    assert result["display_name"] == "Mario Rossi"
    assert result["role"] == "citizen"

def test_serialize_reporter_deleted_reporter() -> None:
    report = Mock()

    report.reporter = None

    result = _serialize_reporter(report)

    assert result["display_name"] == "Deleted Citizen"

def test_serialize_reporter_non_anonymous() -> None:
    reporter = Mock()

    reporter.id = 1
    reporter.first_name = "Mario"
    reporter.last_name = "Rossi"
    reporter.username = "mario"
    reporter.role = Role.CITIZEN

    report = Mock()

    report.reporter = reporter
    report.is_anonymous = False

    result = _serialize_reporter(report)

    assert result["display_name"] == "Mario Rossi"

def test_serialize_reporter_anonymous_without_viewer() -> None:
    report = Mock()

    report.reporter = Mock()
    report.is_anonymous = True

    result = _serialize_reporter(report)

    assert result["display_name"] == "Anonymous Citizen"

def test_serialize_reporter_admin_can_see_identity() -> None:
    reporter = Mock()

    reporter.id = 1
    reporter.first_name = "Mario"
    reporter.last_name = "Rossi"
    reporter.username = "mario"
    reporter.role = Role.CITIZEN

    viewer = Mock()
    viewer.role = Role.ADMIN

    report = Mock()
    report.reporter = reporter
    report.is_anonymous = True

    result = _serialize_reporter(report, viewer)

    assert result["display_name"] == "Mario Rossi"

def test_serialize_reporter_operator_same_category() -> None:
    reporter = Mock()

    reporter.id = 1
    reporter.first_name = "Mario"
    reporter.last_name = "Rossi"
    reporter.username = "mario"
    reporter.role = Role.CITIZEN

    viewer = Mock()
    viewer.role = Role.OPERATOR
    viewer.category_id = 5
    viewer.id = 99

    report = Mock()
    report.reporter = reporter
    report.is_anonymous = True
    report.category_id = 5
    report.reporter_id = 1

    result = _serialize_reporter(report, viewer)

    assert result["display_name"] == "Mario Rossi"

def test_serialize_reporter_owner_can_see_identity() -> None:
    reporter = Mock()

    reporter.id = 1
    reporter.first_name = "Mario"
    reporter.last_name = "Rossi"
    reporter.username = "mario"
    reporter.role = Role.CITIZEN

    viewer = Mock()
    viewer.id = 1
    viewer.role = Role.CITIZEN

    report = Mock()
    report.reporter = reporter
    report.is_anonymous = True
    report.reporter_id = 1

    result = _serialize_reporter(report, viewer)

    assert result["display_name"] == "Mario Rossi"

def test_serialize_reporter_hides_identity_for_other_users() -> None:
    viewer = Mock()

    viewer.id = 999
    viewer.role = Role.CITIZEN

    report = Mock()

    report.reporter = Mock()
    report.is_anonymous = True
    report.reporter_id = 1
    report.category_id = 5

    result = _serialize_reporter(report, viewer)

    assert result["display_name"] == "Anonymous Citizen"

def test_viewer_follows_report_returns_false_without_viewer() -> None:
    report = Mock()

    result = _viewer_follows_report(report)

    assert result is False

def test_viewer_follows_report_returns_true() -> None:
    follower = Mock()
    follower.user_id = 10

    viewer = Mock()
    viewer.id = 10

    report = Mock()
    report.followers = [follower]

    result = _viewer_follows_report(report, viewer)

    assert result is True

def test_viewer_follows_report_returns_false_when_not_following() -> None:
    follower = Mock()
    follower.user_id = 99

    viewer = Mock()
    viewer.id = 10

    report = Mock()
    report.followers = [follower]

    result = _viewer_follows_report(report, viewer)

    assert result is False

