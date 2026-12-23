from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import CreateView, DetailView, FormView, ListView, UpdateView, View

from accounts.mixins import CommercialOrResponsableMixin, CommercialRequiredMixin

from .forms import (
    ClientCreateForm,
    ContactUpdateForm,
    InteractionForm,
    ProspectCreateForm,
    ProspectStatusForm,
)
from .models import Contact, StatutProspect, TypeContact


class ContactListView(CommercialOrResponsableMixin, ListView):
    model = Contact
    template_name = "contacts/list.html"
    context_object_name = "contacts"
    paginate_by = 10

    def get_queryset(self):
        queryset = (
            Contact.objects.filter(est_archive=False)
            .select_related("commercial_responsable")
            .order_by("nom", "prenom")
        )
        query = self.request.GET.get("q", "").strip()
        type_contact = self.request.GET.get("type", "").strip()
        statut = self.request.GET.get("statut", "").strip()
        if query:
            queryset = queryset.filter(
                Q(nom__icontains=query)
                | Q(prenom__icontains=query)
                | Q(email__icontains=query)
                | Q(entreprise__icontains=query)
            )
        if type_contact in TypeContact.values:
            queryset = queryset.filter(type_contact=type_contact)
        if statut in StatutProspect.values:
            queryset = queryset.filter(type_contact=TypeContact.PROSPECT, statut_prospect=statut)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-CTC-01"
        context["q"] = self.request.GET.get("q", "")
        context["type_filter"] = self.request.GET.get("type", "")
        context["statut_filter"] = self.request.GET.get("statut", "")
        context["types"] = TypeContact.choices
        context["statuts"] = StatutProspect.choices
        return context


class ContactDetailView(CommercialOrResponsableMixin, DetailView):
    model = Contact
    template_name = "contacts/detail.html"
    context_object_name = "contact"

    def get_queryset(self):
        return Contact.objects.select_related("commercial_responsable")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-CTC-02"
        context["interactions"] = self.object.interactions.select_related("auteur")[:5]
        return context


class ClientCreateView(CommercialRequiredMixin, CreateView):
    model = Contact
    form_class = ClientCreateForm
    template_name = "contacts/form.html"

    def get_initial(self):
        return {"commercial_responsable": self.request.user}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-CTC-03"
        context["page_title"] = "Ajouter un client"
        context["page_lead"] = "Enregistrez les informations d'identification du client."
        context["submit_label"] = "Enregistrer le client"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Le client a été enregistré.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("contacts:detail", kwargs={"pk": self.object.pk})


class ProspectCreateView(CommercialRequiredMixin, CreateView):
    model = Contact
    form_class = ProspectCreateForm
    template_name = "contacts/form.html"

    def get_initial(self):
        return {"commercial_responsable": self.request.user}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-CTC-04"
        context["page_title"] = "Ajouter un prospect"
        context["page_lead"] = "Le prospect est créé avec le statut Nouveau."
        context["submit_label"] = "Enregistrer le prospect"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Le prospect a été enregistré.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("contacts:detail", kwargs={"pk": self.object.pk})


class ContactUpdateView(CommercialRequiredMixin, UpdateView):
    model = Contact
    form_class = ContactUpdateForm
    template_name = "contacts/form.html"
    context_object_name = "contact"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-CTC-05"
        context["page_title"] = "Modifier un contact"
        context["page_lead"] = "Mettez à jour les coordonnées. Le statut d'un prospect se modifie sur l'écran dédié."
        context["submit_label"] = "Enregistrer les modifications"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Le contact a été mis à jour.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("contacts:detail", kwargs={"pk": self.object.pk})


class ProspectStatusUpdateView(CommercialOrResponsableMixin, UpdateView):
    model = Contact
    form_class = ProspectStatusForm
    template_name = "contacts/status.html"
    context_object_name = "contact"

    def get_object(self, queryset=None):
        contact = super().get_object(queryset)
        if contact.type_contact != TypeContact.PROSPECT:
            raise PermissionDenied("Le suivi de statut est réservé aux prospects.")
        return contact

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-STA-01"
        context["statuts"] = StatutProspect.choices
        return context

    def form_valid(self, form):
        messages.success(self.request, "Le statut du prospect a été mis à jour.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("contacts:detail", kwargs={"pk": self.object.pk})


class InteractionHistoryView(CommercialOrResponsableMixin, DetailView):
    model = Contact
    template_name = "contacts/interactions.html"
    context_object_name = "contact"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-INT-01"
        context["interactions"] = (
            self.object.interactions.select_related("auteur").order_by("-date_heure", "-pk")
        )
        return context


class InteractionCreateView(CommercialRequiredMixin, FormView):
    template_name = "contacts/interaction_form.html"
    form_class = InteractionForm

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.contact = get_object_or_404(Contact, pk=kwargs["pk"])

    def get(self, request, *args, **kwargs):
        if self.contact.est_archive:
            raise PermissionDenied("Impossible d'ajouter une interaction à un contact archivé.")
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        if self.contact.est_archive:
            raise PermissionDenied("Impossible d'ajouter une interaction à un contact archivé.")
        return super().post(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["contact"] = self.contact
        kwargs["auteur"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-INT-02"
        context["contact"] = self.contact
        return context

    def form_valid(self, form):
        interaction = form.save(commit=False)
        interaction.contact = self.contact
        interaction.auteur = self.request.user
        interaction.full_clean()
        interaction.save()
        messages.success(self.request, "L'interaction a été enregistrée.")
        return redirect("contacts:interactions", pk=self.contact.pk)


class ArchivedContactListView(CommercialOrResponsableMixin, ListView):
    model = Contact
    template_name = "contacts/archive_list.html"
    context_object_name = "contacts"
    paginate_by = 10

    def get_queryset(self):
        queryset = (
            Contact.objects.filter(est_archive=True)
            .select_related("commercial_responsable")
            .order_by("nom", "prenom")
        )
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(nom__icontains=query)
                | Q(prenom__icontains=query)
                | Q(email__icontains=query)
                | Q(entreprise__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-ARC-02"
        context["q"] = self.request.GET.get("q", "")
        return context


class ContactArchiveView(CommercialRequiredMixin, View):
    def get_contact(self):
        return get_object_or_404(Contact, pk=self.kwargs["pk"], est_archive=False)

    def get(self, request, pk):
        from django.shortcuts import render

        contact = self.get_contact()
        return render(
            request,
            "contacts/archive_confirm.html",
            {"contact": contact, "screen_id": "E-ARC-01"},
        )

    def post(self, request, pk):
        contact = self.get_contact()
        contact.archiver()
        messages.success(
            request,
            "Le contact a été archivé. Ses informations et son historique sont conservés.",
        )
        return redirect("contacts:archive_list")


class ContactRestoreView(CommercialRequiredMixin, View):
    def get_contact(self):
        return get_object_or_404(Contact, pk=self.kwargs["pk"], est_archive=True)

    def get(self, request, pk):
        from django.shortcuts import render

        contact = self.get_contact()
        return render(
            request,
            "contacts/restore_confirm.html",
            {"contact": contact, "screen_id": "E-ARC-03"},
        )

    def post(self, request, pk):
        contact = self.get_contact()
        contact.restaurer()
        messages.success(request, "Le contact a été restauré dans la liste active.")
        return redirect("contacts:detail", pk=contact.pk)
