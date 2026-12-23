from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import CustomUser, Role
from contacts.models import Contact, Interaction, StatutProspect, TypeContact, TypeInteraction


USERS = [
    {
        "username": "admin",
        "password": "Admin123!",
        "first_name": "Alice",
        "last_name": "Martin",
        "email": "alice.martin@crm.local",
        "role": Role.ADMIN,
        "is_staff": True,
        "is_superuser": True,
    },
    {
        "username": "commercial",
        "password": "Commercial123!",
        "first_name": "Camille",
        "last_name": "Bernard",
        "email": "camille.bernard@crm.local",
        "role": Role.COMMERCIAL,
        "is_staff": False,
        "is_superuser": False,
    },
    {
        "username": "responsable",
        "password": "Responsable123!",
        "first_name": "Romain",
        "last_name": "Lefevre",
        "email": "romain.lefevre@crm.local",
        "role": Role.RESPONSABLE,
        "is_staff": False,
        "is_superuser": False,
    },
]


class Command(BaseCommand):
    help = "Crée les comptes de test et un jeu de contacts et d'interactions."

    def handle(self, *args, **options):
        users = {}
        for payload in USERS:
            user, created = CustomUser.objects.get_or_create(
                username=payload["username"],
                defaults={
                    "first_name": payload["first_name"],
                    "last_name": payload["last_name"],
                    "email": payload["email"],
                    "role": payload["role"],
                    "is_staff": payload["is_staff"],
                    "is_superuser": payload["is_superuser"],
                    "is_active": True,
                },
            )
            user.first_name = payload["first_name"]
            user.last_name = payload["last_name"]
            user.email = payload["email"]
            user.role = payload["role"]
            user.is_staff = payload["is_staff"]
            user.is_superuser = payload["is_superuser"]
            user.is_active = True
            user.set_password(payload["password"])
            user.save()
            users[payload["username"]] = user
            action = "créé" if created else "mis à jour"
            self.stdout.write(f"Compte {user.username} {action}.")

        commercial = users["commercial"]
        responsable = users["responsable"]
        now = timezone.now()

        contacts_data = [
            {
                "email": "sophie.durand@exemple.fr",
                "defaults": {
                    "type_contact": TypeContact.CLIENT,
                    "nom": "Durand",
                    "prenom": "Sophie",
                    "entreprise": "Atelier Nord",
                    "telephone": "0611223344",
                    "adresse": "12 rue des Lilas, Lyon",
                    "commercial_responsable": commercial,
                    "est_archive": False,
                },
            },
            {
                "email": "marc.petit@exemple.fr",
                "defaults": {
                    "type_contact": TypeContact.CLIENT,
                    "nom": "Petit",
                    "prenom": "Marc",
                    "entreprise": "Petit Conseil",
                    "telephone": "0622334455",
                    "adresse": "8 avenue Victor Hugo, Paris",
                    "commercial_responsable": responsable,
                    "est_archive": False,
                },
            },
            {
                "email": "lea.moreau@exemple.fr",
                "defaults": {
                    "type_contact": TypeContact.PROSPECT,
                    "nom": "Moreau",
                    "prenom": "Lea",
                    "entreprise": "Moreau Digital",
                    "telephone": "0633445566",
                    "adresse": "3 place Bellecour, Lyon",
                    "commercial_responsable": commercial,
                    "statut_prospect": StatutProspect.NOUVEAU,
                    "est_archive": False,
                },
            },
            {
                "email": "hugo.lambert@exemple.fr",
                "defaults": {
                    "type_contact": TypeContact.PROSPECT,
                    "nom": "Lambert",
                    "prenom": "Hugo",
                    "entreprise": "Lambert Industrie",
                    "telephone": "0644556677",
                    "adresse": "45 rue Nationale, Lille",
                    "commercial_responsable": commercial,
                    "statut_prospect": StatutProspect.QUALIFIE,
                    "est_archive": False,
                },
            },
            {
                "email": "nina.garcia@exemple.fr",
                "defaults": {
                    "type_contact": TypeContact.PROSPECT,
                    "nom": "Garcia",
                    "prenom": "Nina",
                    "entreprise": "Garcia Studio",
                    "telephone": "0655667788",
                    "adresse": "19 cours Mirabeau, Aix",
                    "commercial_responsable": responsable,
                    "statut_prospect": StatutProspect.NEGOCIATION,
                    "est_archive": False,
                },
            },
            {
                "email": "paul.renard@exemple.fr",
                "defaults": {
                    "type_contact": TypeContact.CLIENT,
                    "nom": "Renard",
                    "prenom": "Paul",
                    "entreprise": "Renard et Fils",
                    "telephone": "0666778899",
                    "adresse": "2 quai Saint-Pierre, Nantes",
                    "commercial_responsable": commercial,
                    "est_archive": True,
                },
            },
        ]

        contacts = {}
        for item in contacts_data:
            contact, created = Contact.objects.get_or_create(
                email=item["email"],
                defaults=item["defaults"],
            )
            if not created:
                for field, value in item["defaults"].items():
                    setattr(contact, field, value)
                contact.save()
            contacts[item["email"]] = contact
            action = "créé" if created else "mis à jour"
            self.stdout.write(f"Contact {contact} {action}.")

        interactions = [
            {
                "contact": contacts["sophie.durand@exemple.fr"],
                "type_interaction": TypeInteraction.APPEL,
                "date_heure": now - timedelta(days=6, hours=2),
                "objet": "Appel de suivi commande",
                "description": "La cliente confirme la réception et demande un devis complémentaire.",
                "auteur": commercial,
            },
            {
                "contact": contacts["sophie.durand@exemple.fr"],
                "type_interaction": TypeInteraction.EMAIL,
                "date_heure": now - timedelta(days=2, hours=1),
                "objet": "Envoi du devis complementaire",
                "description": "Devis transmis par e-mail, en attente de validation.",
                "auteur": commercial,
            },
            {
                "contact": contacts["hugo.lambert@exemple.fr"],
                "type_interaction": TypeInteraction.REUNION,
                "date_heure": now - timedelta(days=4),
                "objet": "Presentation de l offre",
                "description": "Réunion de qualification avec le directeur achats.",
                "auteur": commercial,
            },
            {
                "contact": contacts["nina.garcia@exemple.fr"],
                "type_interaction": TypeInteraction.APPEL,
                "date_heure": now - timedelta(days=1, hours=3),
                "objet": "Point negociation tarifaire",
                "description": "Discussion sur le volume et les conditions de paiement.",
                "auteur": responsable,
            },
            {
                "contact": contacts["paul.renard@exemple.fr"],
                "type_interaction": TypeInteraction.EMAIL,
                "date_heure": now - timedelta(days=20),
                "objet": "Cloture de la relation",
                "description": "Historique conservé après archivage du contact.",
                "auteur": commercial,
            },
        ]

        for payload in interactions:
            Interaction.objects.update_or_create(
                contact=payload["contact"],
                objet=payload["objet"],
                defaults=payload,
            )

        self.stdout.write(self.style.SUCCESS("Jeu de données CRM prêt."))
        self.stdout.write("Comptes de test :")
        self.stdout.write("  admin / Admin123!")
        self.stdout.write("  commercial / Commercial123!")
        self.stdout.write("  responsable / Responsable123!")
