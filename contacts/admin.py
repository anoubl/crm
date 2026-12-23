from django.contrib import admin

from .models import Contact, Interaction


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("prenom", "nom", "type_contact", "email", "statut_prospect", "est_archive")
    list_filter = ("type_contact", "statut_prospect", "est_archive")
    search_fields = ("nom", "prenom", "email", "entreprise")


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ("objet", "type_interaction", "contact", "auteur", "date_heure")
    list_filter = ("type_interaction",)
    search_fields = ("objet", "contact__nom", "contact__prenom")
