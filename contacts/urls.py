from django.urls import path

from . import views

app_name = "contacts"

urlpatterns = [
    path("", views.ContactListView.as_view(), name="list"),
    path("nouveau/client/", views.ClientCreateView.as_view(), name="client_create"),
    path("nouveau/prospect/", views.ProspectCreateView.as_view(), name="prospect_create"),
    path("archives/", views.ArchivedContactListView.as_view(), name="archive_list"),
    path("<int:pk>/", views.ContactDetailView.as_view(), name="detail"),
    path("<int:pk>/modifier/", views.ContactUpdateView.as_view(), name="update"),
    path("<int:pk>/statut/", views.ProspectStatusUpdateView.as_view(), name="status"),
    path("<int:pk>/interactions/", views.InteractionHistoryView.as_view(), name="interactions"),
    path("<int:pk>/interactions/nouvelle/", views.InteractionCreateView.as_view(), name="interaction_create"),
    path("<int:pk>/archiver/", views.ContactArchiveView.as_view(), name="archive"),
    path("<int:pk>/restaurer/", views.ContactRestoreView.as_view(), name="restore"),
]
