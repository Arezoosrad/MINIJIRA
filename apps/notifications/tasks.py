from datetime import timedelta

from asgiref.sync import async_to_sync
from celery import shared_task
from channels.layers import get_channel_layer
from django.utils import timezone

from apps.notifications.models import Notification


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def create_notification_task(
    self,
    recipient_id,
    notification_type,
    title,
    message,
    actor_id=None,
    content_type_id=None,
    object_id=None,
    metadata=None,
):
    """
    Create a notification asynchronously and broadcast it
    to the recipient through WebSocket.
    """

    notification = Notification.objects.create(
        recipient_id=recipient_id,
        actor_id=actor_id,
        notification_type=notification_type,
        title=title,
        message=message,
        content_type_id=content_type_id,
        object_id=str(object_id) if object_id else None,
        metadata=metadata or {},
    )

    channel_layer = get_channel_layer()

    async_to_sync(channel_layer.group_send)(
        f"user_{recipient_id}",
        {
            "type": "notification_message",
            "data": {
                "id": str(notification.id),
                "notification_type": notification.notification_type,
                "title": notification.title,
                "message": notification.message,
                "is_read": notification.is_read,
                "created_at": notification.created_at.isoformat(),
            },
        },
    )

    return {
        "notification_id": str(notification.id),
        "recipient_id": str(recipient_id),
        "notification_type": notification_type,
    }


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def mark_old_notifications_read(self, days=30):
    """
    Mark old unread notifications as read.

    Useful as a periodic maintenance task.
    """

    cutoff = timezone.now() - timedelta(days=days)

    updated_count = (
        Notification.objects
        .filter(
            created_at__lt=cutoff,
            is_read=False,
        )
        .update(
            is_read=True,
            read_at=timezone.now(),
        )
    )

    return {
        "updated_count": updated_count,
        "days": days,
    }


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def delete_old_read_notifications(self, days=90):
    """
    Permanently remove old notifications that have already been read.

    This prevents unlimited growth of the notifications table.
    """

    cutoff = timezone.now() - timedelta(days=days)

    deleted_count, _ = (
        Notification.objects
        .filter(
            created_at__lt=cutoff,
            is_read=True,
        )
        .delete()
    )

    return {
        "deleted_count": deleted_count,
        "days": days,
    }


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def cleanup_duplicate_notifications(self):
    """
    Remove duplicated unread notifications for the same recipient,
    type and target.

    Keeps the newest notification.
    """

    duplicates = (
        Notification.objects
        .filter(is_read=False)
        .values(
            "recipient_id",
            "notification_type",
            "content_type_id",
            "object_id",
        )
        .annotate()
    )

    deleted_count = 0

    for group in duplicates:
        filters = {
            "recipient_id": group["recipient_id"],
            "notification_type": group["notification_type"],
            "content_type_id": group["content_type_id"],
            "object_id": group["object_id"],
            "is_read": False,
        }

        notifications = (
            Notification.objects
            .filter(**filters)
            .order_by("-created_at")
        )

        ids_to_delete = list(
            notifications.values_list(
                "id",
                flat=True,
            )[1:]
        )

        if ids_to_delete:
            deleted, _ = (
                Notification.objects
                .filter(id__in=ids_to_delete)
                .delete()
            )

            deleted_count += deleted

    return {
        "deleted_count": deleted_count,
    }