"""Validateurs partagés (règles de format du cahier des charges)."""

from django.core.exceptions import ValidationError


def validate_alpha_name(value):
    """Lettres Unicode, espaces, apostrophes et traits d'union."""
    cleaned = (value or "").strip()
    if not cleaned or not any(char.isalpha() for char in cleaned):
        raise ValidationError("Ce champ ne doit contenir que des lettres.")
    if not all(char.isalpha() or char in " '-" for char in cleaned):
        raise ValidationError("Ce champ ne doit contenir que des lettres.")


def validate_alnum_text(value):
    """Lettres, chiffres et ponctuation courante (adresse, entreprise, objet)."""
    if value is None or str(value).strip() == "":
        return
    cleaned = str(value).strip()
    extras = " '-.,/&()°+"
    if not any(char.isalnum() for char in cleaned):
        raise ValidationError("Ce champ doit être alphanumérique.")
    if not all(char.isalnum() or char in extras for char in cleaned):
        raise ValidationError("Ce champ doit être alphanumérique.")


def validate_numeric_phone(value):
    if value is None or str(value).strip() == "":
        return
    if not str(value).strip().isdigit():
        raise ValidationError("Le téléphone doit contenir uniquement des chiffres.")


def validate_username_alnum(value):
    if not value or not str(value).isalnum():
        raise ValidationError("Le login doit être alphanumérique, sans espace ni caractère spécial.")
