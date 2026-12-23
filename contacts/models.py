from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from crm_project.validators import validate_alnum_text, validate_alpha_name, validate_numeric_phone


class TypeContact(models.TextChoices):
    CLIENT = "CLIENT", "Client"
    PROSPECT = "PROSPECT", "Prospect"


class StatutProspect(models.TextChoices):
    NOUVEAU = "NOUVEAU", "Nouveau"
    CONTACTE = "CONTACTE", "Contacté"
    QUALIFIE = "QUALIFIE", "Qualifié"
    NEGOCIATION = "NEGOCIATION", "Négociation"
    GAGNE = "GAGNE", "Gagné"
    PERDU = "PERDU", "Perdu"


class TypeInteraction(models.TextChoices):
    APPEL = "APPEL", "Appel"
    EMAIL = "EMAIL", "E-mail"
    REUNION = "REUNION", "Réunion"


class Contact(models.Model):
    type_contact = models.CharField("type", max_length=20, choices=TypeContact.choices)
    nom = models.CharField("nom", max_length=100, validators=[validate_alpha_name])
    prenom = models.CharField("prénom", max_length=100, validators=[validate_alpha_name])
    entreprise = models.CharField(
        "entreprise",
        max_length=150,
        blank=True,
        default="",
        validators=[validate_alnum_text],
    )
    email = models.EmailField("e-mail")
    telephone = models.CharField(
        "téléphone",
        max_length=20,
        blank=True,
        default="",
        validators=[validate_numeric_phone],
    )
    adresse = models.CharField(
        "adresse",
        max_length=255,
        blank=True,
        default="",
        validators=[validate_alnum_text],
    )
    date_creation = models.DateTimeField("date de création", auto_now_add=True)
    commercial_responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="commercial responsable",
        on_delete=models.PROTECT,
        related_name="contacts_geres",
    )
    est_archive = models.BooleanField("archivé", default=False)
    statut_prospect = models.CharField(
        "statut du prospect",
        max_length=20,
        choices=StatutProspect.choices,
        blank=True,
        null=True,
        default=None,
    )
    date_maj_statut = models.DateTimeField(
        "dernière mise à jour du statut",
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = "contact"
        verbose_name_plural = "contacts"
        ordering = ["nom", "prenom"]
        indexes = [
            models.Index(fields=["est_archive", "type_contact"]),
            models.Index(fields=["nom"]),
            models.Index(fields=["email"]),
        ]
        constraints = [
            models.CheckConstraint(
                name="contact_statut_coherent",
                condition=(
                    models.Q(type_contact=TypeContact.CLIENT, statut_prospect__isnull=True)
                    | models.Q(
                        type_contact=TypeContact.PROSPECT,
                        statut_prospect__in=StatutProspect.values,
                    )
                ),
            )
        ]

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def clean(self):
        super().clean()
        self.nom = (self.nom or "").strip()
        self.prenom = (self.prenom or "").strip()
        self.entreprise = (self.entreprise or "").strip()
        self.email = (self.email or "").strip().lower()
        self.telephone = (self.telephone or "").strip()
        self.adresse = (self.adresse or "").strip()
        if not self.nom or not self.prenom:
            raise ValidationError("Le nom et le prénom sont obligatoires.")
        if not self.email:
            raise ValidationError({"email": "L'adresse e-mail est obligatoire."})
        if not self.commercial_responsable_id:
            raise ValidationError(
                {"commercial_responsable": "Le commercial responsable est obligatoire."}
            )
        if self.type_contact == TypeContact.PROSPECT and not self.statut_prospect:
            self.statut_prospect = StatutProspect.NOUVEAU
        if self.type_contact == TypeContact.CLIENT:
            self.statut_prospect = None
        if self.type_contact == TypeContact.PROSPECT and self.statut_prospect not in StatutProspect.values:
            raise ValidationError({"statut_prospect": "Le statut du prospect est invalide."})

    def save(self, *args, **kwargs):
        previous_status = None
        if self.pk:
            previous_status = (
                Contact.objects.filter(pk=self.pk).values_list("statut_prospect", flat=True).first()
            )
        if self.type_contact == TypeContact.CLIENT:
            self.statut_prospect = None
            self.date_maj_statut = None
        else:
            if not self.statut_prospect:
                self.statut_prospect = StatutProspect.NOUVEAU
            if previous_status != self.statut_prospect or self.date_maj_statut is None:
                self.date_maj_statut = timezone.now()
        self.email = (self.email or "").strip().lower()
        super().save(*args, **kwargs)

    def archiver(self):
        self.est_archive = True
        self.save()

    def restaurer(self):
        self.est_archive = False
        self.save()

    @property
    def est_prospect(self):
        return self.type_contact == TypeContact.PROSPECT

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse("contacts:detail", kwargs={"pk": self.pk})


class Interaction(models.Model):
    type_interaction = models.CharField(
        "type",
        max_length=20,
        choices=TypeInteraction.choices,
    )
    date_heure = models.DateTimeField("date et heure")
    objet = models.CharField("objet", max_length=200, validators=[validate_alnum_text])
    description = models.TextField("compte rendu", blank=True, default="")
    contact = models.ForeignKey(
        Contact,
        verbose_name="contact",
        on_delete=models.PROTECT,
        related_name="interactions",
    )
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="auteur",
        on_delete=models.PROTECT,
        related_name="interactions_saisies",
    )

    class Meta:
        verbose_name = "interaction"
        verbose_name_plural = "interactions"
        ordering = ["-date_heure", "-pk"]
        constraints = [
            models.CheckConstraint(
                name="interaction_type_valide",
                condition=models.Q(type_interaction__in=TypeInteraction.values),
            )
        ]

    def __str__(self):
        return f"{self.get_type_interaction_display()} — {self.objet}"

    def clean(self):
        super().clean()
        self.objet = (self.objet or "").strip()
        self.description = (self.description or "").strip()
        if not self.objet:
            raise ValidationError({"objet": "L'objet est obligatoire."})
        if not self.date_heure:
            raise ValidationError({"date_heure": "La date et l'heure sont obligatoires."})
        if not self.type_interaction:
            raise ValidationError({"type_interaction": "Le type d'interaction est obligatoire."})
        if not self.contact_id:
            raise ValidationError("L'interaction doit être liée à un contact existant.")
        if not self.auteur_id:
            raise ValidationError("L'auteur est obligatoire.")
