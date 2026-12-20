from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.vacancy_list, name="vacancy_list"),
    path("vacancy/<int:pk>/", views.vacancy_detail, name="vacancy_detail"),
    path("vacancy/<int:pk>/save/", views.toggle_save, name="toggle_save"),
    path("saved/", views.saved_list, name="saved_list"),
    path("profile/", views.profile_edit, name="profile"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
