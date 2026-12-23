from django import forms
from django.utils import timezone

from accounts.models import CustomUser, Role
from crm_project.form_utils import BootstrapFormMixin

from .models import Contact, Interaction, StatutProspect, TypeContact, TypeInteraction


def commerciaux_actifs():
    return CustomUser.objects.filter(
        is_active=True,
        role__in=[Role.COMMERCIAL, Role.RESPONSABLE],
    ).order_by("last_name", "first_name")


class ContactBaseForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Contact
        fields = (
            "nom",
            "prenom",
            "entreprise",
            "email",
            "telephone",
            "adresse",
            "commercial_responsable",
        )
        labels = {
            "nom": "Nom",
            "prenom": "Prénom",
            "entreprise": "Entreprise",
            "email": "E-mail",
            "telephone": "Téléphone",
            "adresse": "Adresse",
            "commercial_responsable": "Commercial responsable",
        }
        widgets = {
            "email": forms.EmailInput(attrs={"placeholder": "prenom.nom@exemple.fr"}),
            "telephone": forms.TextInput(attrs={"placeholder": "0612345678", "inputmode": "numeric"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["commercial_responsable"].queryset = commerciaux_actifs()
        self.fields["commercial_responsable"].required = True
        self.fields["entreprise"].required = False
        self.fields["telephone"].required = False
        self.fields["adresse"].required = False

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if not email:
            raise forms.ValidationError("L'adresse e-mail est obligatoire.")
        return email

    def clean_telephone(self):
        telephone = (self.cleaned_data.get("telephone") or "").strip()
        if telephone and not telephone.isdigit():
            raise forms.ValidationError("Le téléphone doit contenir uniquement des chiffres.")
        return telephone


class ClientCreateForm(ContactBaseForm):
    def save(self, commit=True):
        contact = super().save(commit=False)
        contact.type_contact = TypeContact.CLIENT
        contact.statut_prospect = None
        contact.est_archive = False
        if commit:
            contact.save()
        return contact


class ProspectCreateForm(ContactBaseForm):
    def save(self, commit=True):
        contact = super().save(commit=False)
        contact.type_contact = TypeContact.PROSPECT
        contact.statut_prospect = StatutProspect.NOUVEAU
        contact.est_archive = False
        if commit:
            contact.save()
        return contact


class ContactUpdateForm(ContactBaseForm):
    """Modification des coordonnées. Le type et le statut se gèrent ailleurs."""


class ProspectStatusForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Contact
        fields = ("statut_prospect",)
        labels = {"statut_prospect": "Statut du prospect"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["statut_prospect"].choices = StatutProspect.choices
        self.fields["statut_prospect"].required = True

    def clean_statut_prospect(self):
        statut = self.cleaned_data.get("statut_prospect")
        if statut not in StatutProspect.values:
            raise forms.ValidationError("Le statut doit correspondre à une étape définie du processus commercial.")
        return statut


class InteractionForm(BootstrapFormMixin, forms.ModelForm):
    date_heure = forms.DateTimeField(
        label="Date et heure",
        input_formats=["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
    )

    class Meta:
        model = Interaction
        fields = ("type_interaction", "date_heure", "objet", "description")
        labels = {
            "type_interaction": "Type d'interaction",
            "objet": "Objet",
            "description": "Compte rendu",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, contact=None, auteur=None, **kwargs):
        self.contact = contact
        self.auteur = auteur
        super().__init__(*args, **kwargs)
        if self.contact is not None:
            self.instance.contact = self.contact
        if self.auteur is not None:
            self.instance.auteur = self.auteur
        self.fields["type_interaction"].choices = [("", "---------")] + list(TypeInteraction.choices)
        self.fields["type_interaction"].required = True
        self.fields["objet"].required = True
        self.fields["description"].required = False
        if not self.is_bound and not self.initial.get("date_heure"):
            self.fields["date_heure"].initial = timezone.localtime().strftime("%Y-%m-%dT%H:%M")

    def clean_objet(self):
        objet = (self.cleaned_data.get("objet") or "").strip()
        if not objet:
            raise forms.ValidationError("L'objet est obligatoire.")
        return objet

    def clean(self):
        cleaned = super().clean()
        if self.contact is None or not self.contact.pk:
            raise forms.ValidationError("L'interaction doit être liée à un contact existant.")
        return cleaned
