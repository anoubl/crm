from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.password_validation import validate_password

from crm_project.form_utils import BootstrapFormMixin

from .models import CustomUser, Role


class CRMAuthenticationForm(BootstrapFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Login"
        self.fields["password"].label = "Mot de passe"
        self.fields["username"].widget.attrs["autofocus"] = True
        self.fields["username"].widget.attrs["placeholder"] = "Votre login"
        self.error_messages["invalid_login"] = (
            "Login ou mot de passe incorrect, ou compte désactivé."
        )


class UserCreateForm(BootstrapFormMixin, UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ("username", "first_name", "last_name", "email", "role", "is_active")
        labels = {
            "username": "Login",
            "first_name": "Prénom",
            "last_name": "Nom",
            "email": "E-mail",
            "role": "Rôle",
            "is_active": "Compte actif",
        }
        widgets = {
            "email": forms.EmailInput(attrs={"placeholder": "prenom.nom@exemple.fr"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Mot de passe"
        self.fields["password2"].label = "Confirmation du mot de passe"
        self.fields["role"].choices = Role.choices
        self.fields["is_active"].initial = True
        self.order_fields(
            ["username", "first_name", "last_name", "email", "role", "is_active", "password1", "password2"]
        )

    def clean_email(self):
        return (self.cleaned_data.get("email") or "").strip().lower()


class UserUpdateForm(BootstrapFormMixin, forms.ModelForm):
    password1 = forms.CharField(
        label="Nouveau mot de passe",
        required=False,
        widget=forms.PasswordInput,
        help_text="Laissez vide pour conserver le mot de passe actuel.",
    )
    password2 = forms.CharField(
        label="Confirmation du mot de passe",
        required=False,
        widget=forms.PasswordInput,
    )

    class Meta:
        model = CustomUser
        fields = ("username", "first_name", "last_name", "email")
        labels = {
            "username": "Login",
            "first_name": "Prénom",
            "last_name": "Nom",
            "email": "E-mail",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.order_fields(["username", "first_name", "last_name", "email", "password1", "password2"])

    def clean_email(self):
        return (self.cleaned_data.get("email") or "").strip().lower()

    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get("password1") or ""
        password2 = cleaned.get("password2") or ""
        if password1 or password2:
            if password1 != password2:
                self.add_error("password2", "Les deux mots de passe ne correspondent pas.")
            else:
                validate_password(password1, self.instance)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password1")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user


class UserRoleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("role", "is_active")
        labels = {
            "role": "Rôle",
            "is_active": "Compte actif",
        }
        help_texts = {
            "is_active": "Un compte désactivé ne peut plus se connecter. Aucune donnée métier n'est supprimée.",
        }

    def __init__(self, *args, current_user=None, **kwargs):
        self.current_user = current_user
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = Role.choices

    def clean_role(self):
        role = self.cleaned_data["role"]
        if self.current_user and self.instance.pk == self.current_user.pk and role != Role.ADMIN:
            raise forms.ValidationError(
                "Vous ne pouvez pas retirer votre propre rôle d'administrateur."
            )
        return role

    def clean_is_active(self):
        is_active = self.cleaned_data["is_active"]
        if self.current_user and self.instance.pk == self.current_user.pk and not is_active:
            raise forms.ValidationError("Vous ne pouvez pas désactiver votre propre compte.")
        return is_active
