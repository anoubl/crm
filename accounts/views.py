from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import CreateView, DetailView, ListView, UpdateView, View

from contacts.models import Contact, StatutProspect, TypeContact

from .forms import CRMAuthenticationForm, UserCreateForm, UserRoleForm, UserUpdateForm
from .mixins import AdminRequiredMixin
from .models import CustomUser, Role


class CRMLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = CRMAuthenticationForm
    redirect_authenticated_user = True


@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "Vous êtes déconnecté.")
        return redirect("accounts:login")
    return redirect("accounts:home")


@login_required
def home(request):
    context = {"screen_id": "E-ACC-02"}
    user = request.user
    if user.est_admin:
        context["user_count"] = CustomUser.objects.count()
        context["active_users"] = CustomUser.objects.filter(is_active=True).count()
        context["inactive_users"] = CustomUser.objects.filter(is_active=False).count()
    else:
        actifs = Contact.objects.filter(est_archive=False)
        context["client_count"] = actifs.filter(type_contact=TypeContact.CLIENT).count()
        context["prospect_count"] = actifs.filter(type_contact=TypeContact.PROSPECT).count()
        context["archived_count"] = Contact.objects.filter(est_archive=True).count()
        context["open_prospects"] = actifs.filter(
            type_contact=TypeContact.PROSPECT,
        ).exclude(statut_prospect__in=[StatutProspect.GAGNE, StatutProspect.PERDU]).count()
        context["recent_contacts"] = actifs.select_related("commercial_responsable")[:6]
    return render(request, "accounts/home.html", context)


def permission_denied_view(request, exception=None):
    return render(request, "403.html", status=403)


class UserListView(AdminRequiredMixin, ListView):
    model = CustomUser
    template_name = "accounts/user_list.html"
    context_object_name = "users"
    paginate_by = 12

    def get_queryset(self):
        queryset = CustomUser.objects.all()
        query = self.request.GET.get("q", "").strip()
        role = self.request.GET.get("role", "").strip()
        statut = self.request.GET.get("statut", "").strip()
        if query:
            queryset = queryset.filter(
                Q(username__icontains=query)
                | Q(first_name__icontains=query)
                | Q(last_name__icontains=query)
                | Q(email__icontains=query)
            )
        if role in Role.values:
            queryset = queryset.filter(role=role)
        if statut == "actif":
            queryset = queryset.filter(is_active=True)
        elif statut == "inactif":
            queryset = queryset.filter(is_active=False)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-ADM-01"
        context["roles"] = Role.choices
        context["q"] = self.request.GET.get("q", "")
        context["role_filter"] = self.request.GET.get("role", "")
        context["statut_filter"] = self.request.GET.get("statut", "")
        return context


class UserDetailView(AdminRequiredMixin, DetailView):
    model = CustomUser
    template_name = "accounts/user_detail.html"
    context_object_name = "account"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-ADM-02"
        return context


class UserCreateView(AdminRequiredMixin, CreateView):
    model = CustomUser
    form_class = UserCreateForm
    template_name = "accounts/user_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-ADM-03"
        context["page_title"] = "Créer un compte"
        context["submit_label"] = "Créer le compte"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Le compte a été créé.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.get_absolute_url()


class UserUpdateView(AdminRequiredMixin, UpdateView):
    model = CustomUser
    form_class = UserUpdateForm
    template_name = "accounts/user_form.html"
    context_object_name = "account"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-ADM-04"
        context["page_title"] = "Modifier un compte"
        context["submit_label"] = "Enregistrer"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Le compte a été mis à jour.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.get_absolute_url()


class UserRoleUpdateView(AdminRequiredMixin, UpdateView):
    model = CustomUser
    form_class = UserRoleForm
    template_name = "accounts/user_role.html"
    context_object_name = "account"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["current_user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["screen_id"] = "E-ADM-05"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Le rôle et le statut du compte ont été mis à jour.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.get_absolute_url()


class UserDeactivateView(AdminRequiredMixin, View):
    template_name = "accounts/user_deactivate.html"

    def get_account(self):
        return get_object_or_404(CustomUser, pk=self.kwargs["pk"])

    def get(self, request, pk):
        account = self.get_account()
        if account.pk == request.user.pk:
            messages.error(request, "Vous ne pouvez pas désactiver votre propre compte.")
            return redirect(account)
        return render(
            request,
            self.template_name,
            {"account": account, "screen_id": "E-ADM-05"},
        )

    def post(self, request, pk):
        account = self.get_account()
        if account.pk == request.user.pk:
            messages.error(request, "Vous ne pouvez pas désactiver votre propre compte.")
            return redirect(account)
        activate = request.POST.get("action") == "activate"
        account.is_active = activate
        account.save(update_fields=["is_active"])
        if activate:
            messages.success(request, f"Le compte {account.username} a été réactivé.")
        else:
            messages.success(request, f"Le compte {account.username} a été désactivé.")
        return redirect(account)
