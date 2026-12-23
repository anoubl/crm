from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("connexion/", views.CRMLoginView.as_view(), name="login"),
    path("deconnexion/", views.logout_view, name="logout"),
    path("", views.home, name="home"),
    path("administration/comptes/", views.UserListView.as_view(), name="user_list"),
    path("administration/comptes/nouveau/", views.UserCreateView.as_view(), name="user_create"),
    path("administration/comptes/<int:pk>/", views.UserDetailView.as_view(), name="user_detail"),
    path("administration/comptes/<int:pk>/modifier/", views.UserUpdateView.as_view(), name="user_update"),
    path("administration/comptes/<int:pk>/role/", views.UserRoleUpdateView.as_view(), name="user_role"),
    path(
        "administration/comptes/<int:pk>/desactiver/",
        views.UserDeactivateView.as_view(),
        name="user_deactivate",
    ),
]
