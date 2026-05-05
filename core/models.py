from django.db import models
from django.contrib.auth.models import User


class Channel(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Video(models.Model):
    PRIORITY_CHOICES = [
        ("HIGH", "HIGH"),
        ("MEDIUM", "MEDIUM"),
        ("LOW", "LOW"),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES)
    channel = models.ForeignKey(Channel, on_delete=models.CASCADE, related_name="videos")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Subscription(models.Model):
    PRIORITY_CHOICES = [
        ("HIGH", "HIGH"),
        ("MEDIUM", "MEDIUM"),
        ("LOW", "LOW"),
    ]
    NOTIFICATION_CHOICES = [
        ("EMAIL", "EMAIL"),
        ("SMS", "SMS"),
        ("APP", "APP"),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="channel_subscriptions"
    )
    channel = models.ForeignKey(Channel, on_delete=models.CASCADE, related_name="subscriptions")
    preferred_category = models.CharField(max_length=100, default="AI")
    preferred_priority = models.CharField(
        max_length=10, choices=PRIORITY_CHOICES, default="MEDIUM"
    )
    notification_type = models.CharField(
        max_length=10, choices=NOTIFICATION_CHOICES, default="APP"
    )

    class Meta:
        unique_together = ("user", "channel")

    def __str__(self):
        return f"{self.user.username} -> {self.channel.name}"


class Notification(models.Model):
    TYPE_CHOICES = [
        ("SMS", "SMS"),
        ("EMAIL", "EMAIL"),
        ("APP", "APP"),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="notifications"
    )
    message = models.TextField()
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.type}"
