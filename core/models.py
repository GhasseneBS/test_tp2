from django.contrib.auth.models import User
from django.db import models


# Notre modèle d'utilisateur
class BookUser(models.Model):
    # Le modèle User built-in for authentification
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # On n'hérite pas du modèle en le super-chargeant:
    # On créerait un super objet avec plein de rôle
    #
    # Là, il y a le Django User pour gérer l'authentification
    # Et noter BookUser pour gérer toutes les informations qu'on veut
    # enregistrer sur l'utilisateur
    is_company = models.BooleanField(default=False)

    @property
    def name(self):
        return self.user.username

    @property
    def email(self):
        return self.user.email


class Theater(models.Model):
    name = models.CharField(max_length=200)
    address = models.CharField(max_length=255)
    owner = models.ForeignKey(
        BookUser,
        on_delete=models.CASCADE,
        related_name="theaters",
    )
    provider = models.CharField(max_length=50, default="mk2")


class Movie(models.Model):
    title = models.CharField(max_length=200)


class Screening(models.Model):
    theater = models.ForeignKey(
        Theater,
        on_delete=models.CASCADE,
        related_name="screenings",
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="screenings",
    )
    starts_at = models.DateTimeField()
