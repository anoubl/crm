from django.contrib.auth.models import AbstractUser, UserManager
from django.core.exceptions import ValidationError
from django.db import models

from crm_project.validators import validate_alpha_name, validate_username_alnum


class Role(models.TextChoices):
    ADMIN = "ADMIN", "Administrateur"
    COMMERCIAL = "COMMERCIAL", "Commercial"
    RESPONSABLE = "RESPONSABLE", "Responsable commercial"


class CustomUserManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", Role.ADMIN)
        extra_fields.setdefault("first_name", "Admin")
        extra_fields.setdefault("last_name", "Systeme")
        extra_fields.setdefault("is_active", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Le superutilisateur doit avoir is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Le superutilisateur doit avoir is_superuser=True.")
        return self._create_user(username, email, password, **extra_fields)


class CustomUser(AbstractUser):
    """Utilisateur du CRM. Le mot de passe est stocké haché par Django."""

    username = models.CharField(
        "login",
        max_length=150,
        unique=True,
        validators=[validate_username_alnum],
        error_messages={"unique": "Ce login est déjà utilisé."},
    )
    first_name = models.CharField(
        "prénom",
        max_length=150,
        validators=[validate_alpha_name],
    )
    last_name = models.CharField(
        "nom",
        max_length=150,
        validators=[validate_alpha_name],
    )
    email = models.EmailField(
        "e-mail",
        unique=True,
        error_messages={"unique": "Cette adresse e-mail est déjà utilisée."},
    )
    role = models.CharField("rôle", max_length=20, choices=Role.choices)
    is_active = models.BooleanField("compte actif", default=True)

    REQUIRED_FIELDS = ["email", "first_name", "last_name", "role"]

    objects = CustomUserManager()

    class Meta:
        verbose_name = "utilisateur"
        verbose_name_plural = "utilisateurs"
        ordering = ["last_name", "first_name", "username"]
        constraints = [
            models.CheckConstraint(
                name="customuser_role_valide",
                condition=models.Q(role__in=Role.values),
            )
        ]

    def clean(self):
        super().clean()
        self.username = (self.username or "").strip()
        self.first_name = (self.first_name or "").strip()
        self.last_name = (self.last_name or "").strip()
        self.email = (self.email or "").strip().lower()
        if not self.first_name or not self.last_name:
            raise ValidationError("Le nom et le prénom sont obligatoires.")
        if not self.email:
            raise ValidationError({"email": "L'adresse e-mail est obligatoire."})
        if not self.role:
            raise ValidationError({"role": "Le rôle est obligatoire."})

    def save(self, *args, **kwargs):
        self.email = (self.email or "").strip().lower()
        super().save(*args, **kwargs)

    @property
    def est_admin(self):
        return self.role == Role.ADMIN

    @property
    def est_commercial(self):
        return self.role == Role.COMMERCIAL

    @property
    def est_responsable(self):
        return self.role == Role.RESPONSABLE

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse("accounts:user_detail", kwargs={"pk": self.pk})
