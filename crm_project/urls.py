from django.contrib import admin
from django.urls import include, path

from accounts.views import permission_denied_view

urlpatterns = [
    path("", include("accounts.urls")),
    path("contacts/", include("contacts.urls")),
    path("admin/", admin.site.urls),
]

handler403 = permission_denied_view

admin.site.site_header = "CRM — administration technique"
admin.site.site_title = "CRM"
admin.site.index_title = "Référentiel technique"
