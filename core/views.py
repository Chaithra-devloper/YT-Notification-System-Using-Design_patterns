from django.db.models import Q
from django.http import HttpResponseBadRequest
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from .models import Channel, Notification, Subscription, Video
from .services import notify_users


@login_required
def dashboard(request):
    # Read search text from query string.
    query = request.GET.get("q", "").strip()
    videos = Video.objects.select_related("channel").all().order_by("-created_at")

    if query:
        videos = videos.filter(Q(title__icontains=query) | Q(category__icontains=query))

    # Logged-in user's notifications shown on dashboard.
    notifications = Notification.objects.filter(user=request.user).order_by("-timestamp")

    context = {"videos": videos, "query": query, "notifications": notifications}
    return render(request, "dashboard.html", context)


def search(request):
    query = request.GET.get("q", "").strip()
    return redirect(f"/?q={query}")


def register(request):
    # Redirect logged-in users away from auth pages.
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        # Built-in registration form with validation.
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            # After successful registration, go to login page.
            return redirect("login")
    else:
        form = UserCreationForm()

    return render(request, "register.html", {"form": form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    error_message = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        # Built-in authentication check.
        user = authenticate(request, username=username, password=password)
        if user is not None:
            # Create session for authenticated user.
            login(request, user)
            return redirect("dashboard")
        error_message = "Invalid username or password."

    return render(request, "login.html", {"error_message": error_message})


@login_required
def user_logout(request):
    logout(request)
    return redirect("login")


@login_required
def create_channel(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if name:
            Channel.objects.get_or_create(name=name)
            return redirect("dashboard")

    return render(request, "create_channel.html")


@login_required
def upload_video(request):
    channels = Channel.objects.all().order_by("name")

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        category = request.POST.get("category", "").strip()
        priority = request.POST.get("priority", "MEDIUM")
        channel_id = request.POST.get("channel_id")

        if title and category and channel_id:
            channel = get_object_or_404(Channel, id=channel_id)
            video = Video.objects.create(
                title=title,
                category=category,
                priority=priority,
                channel=channel,
            )
            notify_users(video)
            return redirect("dashboard")

    return render(request, "upload_video.html", {"channels": channels})


@login_required
def channel_page(request, channel_id):
    channel = get_object_or_404(Channel, id=channel_id)
    videos = channel.videos.all().order_by("-created_at")
    subscription = Subscription.objects.filter(user=request.user, channel=channel).first()
    is_subscribed = subscription is not None

    context = {
        "channel": channel,
        "videos": videos,
        "subscription": subscription,
        "is_subscribed": is_subscribed,
    }
    return render(request, "channel.html", context)


@login_required
def subscribe(request, channel_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Invalid request method.")

    preferred_category = request.POST.get("preferred_category", "").strip()
    preferred_priority = request.POST.get("preferred_priority", "").strip()
    notification_type = request.POST.get("notification_type", "").strip()
    if not preferred_category or not preferred_priority or not notification_type:
        return HttpResponseBadRequest("Please provide all subscription preferences.")

    channel = get_object_or_404(Channel, id=channel_id)
    subscription, created = Subscription.objects.get_or_create(
        user=request.user,
        channel=channel,
        defaults={
            "preferred_category": preferred_category,
            "preferred_priority": preferred_priority,
            "notification_type": notification_type,
        },
    )
    if not created:
        subscription.preferred_category = preferred_category
        subscription.preferred_priority = preferred_priority
        subscription.notification_type = notification_type
        subscription.save()
    return redirect("channel_page", channel_id=channel.id)


@login_required
def unsubscribe(request, channel_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Invalid request method.")

    channel = get_object_or_404(Channel, id=channel_id)
    Subscription.objects.filter(user=request.user, channel=channel).delete()
    return redirect("channel_page", channel_id=channel.id)
