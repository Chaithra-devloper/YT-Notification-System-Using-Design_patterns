from .models import Notification, Subscription


# Strategy Pattern
class EmailNotification:
    def send(self, user, message):
        print(f"Sending EMAIL to {user.username}: {message}")


# Strategy Pattern
class SMSNotification:
    def send(self, user, message):
        print(f"Sending SMS to {user.username}: {message}")


# Strategy Pattern
class AppNotification:
    def send(self, user, message):
        print(f"Sending APP notification to {user.username}: {message}")


# Factory Pattern
def get_notification_strategy(notification_type):
    if notification_type == "EMAIL":
        return EmailNotification()
    if notification_type == "SMS":
        return SMSNotification()
    return AppNotification()


def send_notification(subscription, video):
    user = subscription.user
    message = (
        f"{video.channel.name} uploaded {video.title}"
    )

    # Factory Pattern: choose strategy dynamically from notification type.
    strategy = get_notification_strategy(subscription.notification_type)

    # Strategy Pattern: send using the chosen strategy object.
    strategy.send(user, message)

    # Save notification to database so it appears in UI.
    Notification.objects.create(
        user=user,
        message=message,
        type=subscription.notification_type,
    )


def notify_users(video):
    # Observer Pattern Start:
    # Subscribers of the channel are the observers.
    # When a new video is uploaded, observers are notified.
    subscriptions = Subscription.objects.select_related("user").filter(channel=video.channel)

    for subscription in subscriptions:
        if (
            subscription.preferred_category == video.category
            and subscription.preferred_priority == video.priority
        ):
            send_notification(subscription, video)
    # Observer Pattern End
