from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("dashboard/", views.dashboard, name="dashboard_page"),
    path("search/", views.search, name="search"),
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("channels/create/", views.create_channel, name="create_channel"),
    path("videos/upload/", views.upload_video, name="upload_video"),
    path("channels/<int:channel_id>/", views.channel_page, name="channel_page"),
    path("channels/<int:channel_id>/subscribe/", views.subscribe, name="subscribe"),
    path(
        "channels/<int:channel_id>/unsubscribe/",
        views.unsubscribe,
        name="unsubscribe",
    ),
]
