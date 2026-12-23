"""Helpers de présentation des formulaires Django."""

from django import forms


class BootstrapFormMixin:
    """Ajoute les classes Bootstrap 5 et des messages obligatoires en français."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            field.error_messages.setdefault("required", "Ce champ est obligatoire.")
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "form-select")
            elif isinstance(widget, forms.Textarea):
                widget.attrs.setdefault("class", "form-control")
                widget.attrs.setdefault("rows", 4)
            else:
                widget.attrs.setdefault("class", "form-control")

    def required_css_class(self):
        return "required"
