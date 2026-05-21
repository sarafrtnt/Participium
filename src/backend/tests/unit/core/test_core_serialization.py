from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace

from participium.core.serialization import (
    serialize_category,
    serialize_message,
    serialize_notification,
    serialize_photo,
    serialize_report_detail,
    serialize_report_summary,
    serialize_user,
)
from participium.models.enums import NotificationType, ReportStatus, Role


# Helpers

def make_category(
    *,
    category_id: int = 1,
    name: str = "Roads",
    is_active: bool = True,
    created_at=None,
):
    return SimpleNamespace(
        id=category_id,
        name=name,
        is_active=is_active,
        created_at=created_at,
    )


def make_user(
    *,
    user_id: int = 1,
    role: Role = Role.CITIZEN,
    first_name: str = "Mario",
    last_name: str = "Rossi",
    username: str = "mario",
    email: str = "mario@example.com",
    category_id: int | None = None,
    category=None,
    profile_picture_path: str | None = "avatar.png",
    created_at=None,
):
    return SimpleNamespace(
        id=user_id,
        username=username,
        first_name=first_name,
        last_name=last_name,
        email=email,
        role=role,
        category_id=category_id,
        category=category,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
        profile_picture_path=profile_picture_path,
        created_at=created_at,
    )


def make_photo(
    *,
    photo_id: int = 1,
    file_path: str | None = "photo.jpg",
    original_filename: str = "photo.jpg",
    content_type: str = "image/jpeg",
):
    return SimpleNamespace(
        id=photo_id,
        file_path=file_path,
        original_filename=original_filename,
        content_type=content_type,
    )


def make_follower(user_id: int):
    return SimpleNamespace(user_id=user_id)


def make_message(
    *,
    message_id: int = 1,
    report_id: int = 100,
    body: str = "Hello",
    sender=None,
    recipient=None,
    created_at=None,
):
    return SimpleNamespace(
        id=message_id,
        report_id=report_id,
        body=body,
        sender=sender,
        recipient=recipient,
        created_at=created_at,
    )


def make_status_history_item(
    *,
    item_id: int = 1,
    previous_status=None,
    new_status=ReportStatus.RESOLVED,
    note: str | None = "Resolved",
    changed_by=None,
    created_at=None,
):
    return SimpleNamespace(
        id=item_id,
        previous_status=previous_status,
        new_status=new_status,
        note=note,
        changed_by=changed_by,
        created_at=created_at,
    )


def make_report(
    *,
    report_id: int = 100,
    status: ReportStatus = ReportStatus.RESOLVED,
    reporter=None,
    is_anonymous: bool = False,
    category=None,
    category_id: int = 1,
    photos=None,
    followers=None,
    status_history=None,
    messages=None,
    created_at=None,
    updated_at=None,
):
    return SimpleNamespace(
        id=report_id,
        title="Broken streetlight",
        description="Description",
        category=category or make_category(category_id=category_id),
        status=status,
        rejection_reason=None,
        is_anonymous=is_anonymous,
        reporter=reporter,
        reporter_id=reporter.id if reporter else None,
        category_id=category_id,
        latitude=10.0,
        longitude=20.0,
        photos=photos or [],
        followers=followers or [],
        created_at=created_at,
        updated_at=updated_at,
        status_history=status_history or [],
        messages=messages or [],
    )


# serialize_category

def test_serialize_category_with_created_at():
    created_at = datetime(2024, 1, 1, 10, 30)
    category = make_category(created_at=created_at)

    result = serialize_category(category)

    assert result == {
        "id": 1,
        "name": "Roads",
        "is_active": True,
        "created_at": "2024-01-01T10:30:00",
    }


def test_serialize_category_created_at_none():
    category = make_category(created_at=None)

    result = serialize_category(category)

    assert result["created_at"] is None


# serialize_user

def test_serialize_user_all_fields_with_category_and_picture():
    created_at = datetime(2024, 1, 1, 9, 0)
    category = make_category()
    user = make_user(
        category_id=1,
        category=category,
        profile_picture_path="avatar.png",
        created_at=created_at,
    )

    result = serialize_user(user)

    assert result["id"] == 1
    assert result["username"] == "mario"
    assert result["first_name"] == "Mario"
    assert result["last_name"] == "Rossi"
    assert result["email"] == "mario@example.com"
    assert result["role"] == Role.CITIZEN.value
    assert result["category_id"] == 1
    assert result["category"]["name"] == "Roads"
    assert result["is_active"] is True
    assert result["is_email_verified"] is True
    assert result["email_notifications_enabled"] is True
    assert result["profile_picture_path"] == "avatar.png"
    assert result["profile_picture_url"] == "/static/uploads/avatar.png"
    assert result["created_at"] == "2024-01-01T09:00:00"


def test_serialize_user_without_category_and_picture():
    user = make_user(
        category=None,
        profile_picture_path=None,
        created_at=None,
    )

    result = serialize_user(user)

    assert result["category"] is None
    assert result["profile_picture_url"] is None
    assert result["created_at"] is None


# serialize_notification

def test_serialize_notification_all_fields():
    notification = SimpleNamespace(
        id=1,
        type=NotificationType.MESSAGE,
        title="Title",
        body="Body",
        report_id=10,
        is_read=False,
        created_at=datetime(2024, 1, 2, 12, 0),
    )

    result = serialize_notification(notification)

    assert result == {
        "id": 1,
        "type": NotificationType.MESSAGE.value,
        "title": "Title",
        "body": "Body",
        "report_id": 10,
        "is_read": False,
        "created_at": "2024-01-02T12:00:00",
    }


def test_serialize_notification_created_at_none():
    notification = SimpleNamespace(
        id=1,
        type=NotificationType.MESSAGE,
        title="Title",
        body="Body",
        report_id=None,
        is_read=True,
        created_at=None,
    )

    result = serialize_notification(notification)

    assert result["created_at"] is None
    assert result["report_id"] is None
    assert result["is_read"] is True


# serialize_message

def test_serialize_message_with_sender_and_recipient():
    sender = make_user(user_id=1, first_name="Mario", last_name="Rossi")
    recipient = make_user(user_id=2, first_name="Luca", last_name="Verdi")
    message = make_message(
        sender=sender,
        recipient=recipient,
        created_at=datetime(2024, 1, 3, 8, 15),
    )

    result = serialize_message(message)

    assert result["id"] == 1
    assert result["report_id"] == 100
    assert result["body"] == "Hello"
    assert result["sender"] == {
        "id": 1,
        "display_name": "Mario Rossi",
        "role": Role.CITIZEN.value,
    }
    assert result["recipient"] == {
        "id": 2,
        "display_name": "Luca Verdi",
        "role": Role.CITIZEN.value,
    }
    assert result["created_at"] == "2024-01-03T08:15:00"


def test_serialize_message_with_deleted_sender():
    recipient = make_user(user_id=2)
    message = make_message(
        sender=None,
        recipient=recipient,
        created_at=None,
    )

    result = serialize_message(message)

    assert result["sender"] == {
        "id": None,
        "display_name": "Deleted User",
        "role": None,
    }
    assert result["created_at"] is None


# serialize_photo

def test_serialize_photo_with_file_path():
    photo = make_photo(file_path="photo.jpg")

    result = serialize_photo(photo)

    assert result == {
        "id": 1,
        "file_path": "photo.jpg",
        "url": "/static/uploads/photo.jpg",
        "original_filename": "photo.jpg",
        "content_type": "image/jpeg",
    }


def test_serialize_photo_without_file_path():
    photo = make_photo(file_path=None)

    result = serialize_photo(photo)

    assert result["url"] is None


# serialize_report_summary

def test_serialize_report_summary_public_non_anonymous_without_viewer():
    reporter = make_user(user_id=1)
    report = make_report(
        status=ReportStatus.RESOLVED,
        reporter=reporter,
        is_anonymous=False,
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 2),
    )

    result = serialize_report_summary(report)

    assert result["id"] == 100
    assert result["title"] == "Broken streetlight"
    assert result["category"]["name"] == "Roads"
    assert result["status"] == ReportStatus.RESOLVED.value
    assert result["reporter"]["display_name"] == "Mario Rossi"
    assert result["is_public"] is True
    assert result["created_at"] == "2024-01-01T00:00:00"
    assert result["updated_at"] == "2024-01-02T00:00:00"


def test_serialize_report_summary_anonymous_without_viewer_hides_reporter():
    reporter = make_user(user_id=1)
    report = make_report(
        reporter=reporter,
        is_anonymous=True,
    )

    result = serialize_report_summary(report, viewer=None)

    assert result["reporter"] == {
        "display_name": "Anonymous Citizen",
        "id": None,
    }


def test_serialize_report_summary_anonymous_admin_sees_reporter():
    reporter = make_user(user_id=1)
    viewer = make_user(user_id=99, role=Role.ADMIN)
    report = make_report(
        reporter=reporter,
        is_anonymous=True,
    )

    result = serialize_report_summary(report, viewer=viewer)

    assert result["reporter"]["display_name"] == "Mario Rossi"


def test_serialize_report_summary_anonymous_operator_same_category_sees_reporter():
    reporter = make_user(user_id=1)
    viewer = make_user(user_id=99, role=Role.OPERATOR, category_id=1)
    report = make_report(
        reporter=reporter,
        is_anonymous=True,
        category_id=1,
    )

    result = serialize_report_summary(report, viewer=viewer)

    assert result["reporter"]["display_name"] == "Mario Rossi"


def test_serialize_report_summary_anonymous_other_citizen_cannot_see_reporter():
    reporter = make_user(user_id=1)
    viewer = make_user(user_id=99, role=Role.CITIZEN)
    report = make_report(
        reporter=reporter,
        is_anonymous=True,
    )

    result = serialize_report_summary(report, viewer=viewer)

    assert result["reporter"] == {
        "display_name": "Anonymous Citizen",
        "id": None,
    }


def test_serialize_report_summary_anonymous_owner_sees_reporter():
    reporter = make_user(user_id=1)
    viewer = make_user(user_id=1, role=Role.CITIZEN)
    report = make_report(
        reporter=reporter,
        is_anonymous=True,
    )

    result = serialize_report_summary(report, viewer=viewer)

    assert result["reporter"]["display_name"] == "Mario Rossi"


def test_serialize_report_summary_deleted_reporter():
    report = make_report(reporter=None)

    result = serialize_report_summary(report)

    assert result["reporter"] == {
        "display_name": "Deleted Citizen",
        "id": None,
    }


def test_serialize_report_summary_followed_by_current_user():
    viewer = make_user(user_id=99)
    report = make_report(
        reporter=make_user(user_id=1),
        followers=[make_follower(user_id=99)],
    )

    result = serialize_report_summary(report, viewer=viewer)

    assert result["followers_count"] == 1
    assert result["is_followed_by_current_user"] is True


def test_serialize_report_summary_not_followed_without_viewer():
    report = make_report(
        reporter=make_user(user_id=1),
        followers=[make_follower(user_id=99)],
    )

    result = serialize_report_summary(report, viewer=None)

    assert result["is_followed_by_current_user"] is False


def test_serialize_report_summary_non_public_status():
    report = make_report(
        reporter=make_user(user_id=1),
        status=ReportStatus.PENDING_APPROVAL,
    )

    result = serialize_report_summary(report)

    assert result["is_public"] is False


def test_serialize_report_summary_with_photos_and_without_dates():
    report = make_report(
        reporter=make_user(user_id=1),
        photos=[make_photo(photo_id=1), make_photo(photo_id=2)],
        created_at=None,
        updated_at=None,
    )

    result = serialize_report_summary(report)

    assert len(result["photos"]) == 2
    assert result["created_at"] is None
    assert result["updated_at"] is None


# serialize_report_detail

def test_serialize_report_detail_without_messages():
    report = make_report(
        reporter=make_user(user_id=1),
        status_history=[
            make_status_history_item(
                item_id=1,
                previous_status=None,
                new_status=ReportStatus.ASSIGNED,
                changed_by=make_user(user_id=2, role=Role.OPERATOR),
                created_at=datetime(2024, 1, 2),
            )
        ],
    )

    result = serialize_report_detail(report, include_messages=False)

    assert result["can_access_messages"] is False
    assert "messages" not in result
    assert len(result["status_history"]) == 1
    assert result["status_history"][0]["previous_status"] is None
    assert result["status_history"][0]["new_status"] == ReportStatus.ASSIGNED.value


def test_serialize_report_detail_with_messages_sorted_by_created_at():
    first_message = make_message(
        message_id=1,
        sender=make_user(user_id=1),
        recipient=make_user(user_id=2),
        created_at=datetime(2024, 1, 1),
    )
    second_message = make_message(
        message_id=2,
        sender=make_user(user_id=2),
        recipient=make_user(user_id=1),
        created_at=datetime(2024, 1, 2),
    )

    first_history = make_status_history_item(
        item_id=1,
        previous_status=None,
        new_status=ReportStatus.ASSIGNED,
        changed_by=make_user(user_id=2),
        created_at=datetime(2024, 1, 1),
    )
    second_history = make_status_history_item(
        item_id=2,
        previous_status=ReportStatus.ASSIGNED,
        new_status=ReportStatus.RESOLVED,
        changed_by=make_user(user_id=2),
        created_at=datetime(2024, 1, 2),
    )

    report = make_report(
        reporter=make_user(user_id=1),
        messages=[second_message, first_message],
        status_history=[second_history, first_history],
    )

    result = serialize_report_detail(report, include_messages=True)

    assert result["can_access_messages"] is True
    assert [message["id"] for message in result["messages"]] == [1, 2]
    assert [item["id"] for item in result["status_history"]] == [1, 2]
    assert result["status_history"][1]["previous_status"] == ReportStatus.ASSIGNED.value