from django.contrib.auth.models import AbstractUser
from django.db.models import CharField, TextChoices, Model, OneToOneField, CASCADE
from django.db.models.fields import DateField, BigIntegerField

from apps.managers import CustomUserManager
from apps.models.utils import uz_phone_validator


class User(AbstractUser):
    objects = CustomUserManager()

    class Type(TextChoices):
        ADMIN = 'admin', 'Admin'
        USER = 'user', 'User'
        SELLER = 'seller', 'Seller'
        MANAGER = 'manager', 'Manager'

    username = None
    phone = CharField(max_length=15, validators=[uz_phone_validator], unique=True)
    type = CharField(max_length=25, choices=Type.choices, default=Type.USER)
    birth_date = DateField(null=True, blank=True)
    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = []

    def save(self, *, force_insert=False, force_update=False, using=None, update_fields=None):
        is_new = self._state.adding
        super().save(force_insert=force_insert, force_update=force_update, using=using, update_fields=update_fields)
        if is_new:
            self.first_name = f"user-{self.id}"
            self.save(update_fields=["first_name"])



class UserBalance(Model):
    user = OneToOneField('apps.User', CASCADE, related_name='user_balance')
    balance = BigIntegerField(default=0)
