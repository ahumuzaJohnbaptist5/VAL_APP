from django.urls import path

from .views import PublicSettingsView, SettingsView, PublicTeamView, AdminTeamView, AdminTeamDetailView

urlpatterns = [
    path('', SettingsView.as_view(), name='settings'),
    path('public/', PublicSettingsView.as_view(), name='public-settings'),
    path('team/', PublicTeamView.as_view(), name='public-team'),
    path('team/manage/', AdminTeamView.as_view(), name='admin-team'),
    path('team/manage/<int:pk>/', AdminTeamDetailView.as_view(), name='admin-team-detail'),
]
