from io import BytesIO

from PIL.Image import Image
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import InMemoryUploadedFile, TemporaryUploadedFile
from django.core.mail import send_mail
from django.core.validators import FileExtensionValidator
from django.db.models import Model, ImageField
from django.db.models.fields import CharField, EmailField, BooleanField
from django.db.models.fields import SlugField, DateTimeField
from django.utils import timezone
from django.utils.text import slugify

from apps.managers import CustomUserManager
from apps.models.utils import upload_to_image, upload_image_size_5mb_validator


class SlugBaseModel(Model):
    slug = SlugField(max_length=30, unique=True, editable=False)

    class Meta:
        abstract = True

    def save(self, *, force_insert=False, force_update=False, using=None, update_fields=None):
        if self._state.adding:
            if hasattr(self, 'name'):
                self.slug = slugify(self.name)
            if hasattr(self, 'title'):
                self.slug = slugify(self.title)
        super().save(force_insert=force_insert, force_update=force_update, using=using, update_fields=update_fields)


class CreatedBaseModel(Model):
    updated_at = DateTimeField(auto_now=True)
    created_at = DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class ImageBaseModel(Model):
    image = ImageField(blank=True, null=True, upload_to=upload_to_image,
                       validators=[FileExtensionValidator(['jpg', 'png', 'jpeg', 'webp'], ),
                                   upload_image_size_5mb_validator], help_text='Only jpg, jpeg and webp are allowed.', )

    class Meta:
        abstract = True

    def convert_img_to_webp(self):
        is_new_upload = isinstance(self.image.file, (InMemoryUploadedFile, TemporaryUploadedFile))

        if self._state.adding or is_new_upload:
            image = Image.open(self.image)
            image = image.convert('RGB')
            buffered = BytesIO()
            image.save(buffered, format='WEBP', quality=90)
            buffered.seek(0)

            self.image = ContentFile(buffered.read(), name=f"{self.image.name.split('.')[0]}.webp")
            buffered.close()

    def save(self, *, force_insert=False, force_update=False, using=None, update_fields=None):
        if self.image:
            self.convert_img_to_webp()

        super().save(force_insert=force_insert, force_update=force_update, using=using, update_fields=update_fields)

#
# class CustomAbstractUser(AbstractUser):
#     username_validator = UnicodeUsernameValidator()
#
#     username = None
#     first_name = CharField("first name", max_length=150, blank=True)
#     last_name = CharField("last name", max_length=150, blank=True)
#     email = EmailField("email address", blank=True)
#     is_staff = BooleanField(
#         "staff status",
#         default=False,
#         help_text="Designates whether the user can log into this admin site."
#     )
#     is_active = BooleanField(
#         "active",
#         default=True,
#         help_text=
#             "Designates whether this user should be treated as active. "
#             "Unselect this instead of deleting accounts."
#
#     )
#     date_joined = DateTimeField("date joined", default=timezone.now)
#
#     objects = CustomUserManager()
#
#     EMAIL_FIELD = "email"
#     USERNAME_FIELD = "username"
#     REQUIRED_FIELDS = ["email"]
#
#     class Meta:
#         verbose_name = "user"
#         verbose_name_plural = "users"
#         abstract = True
#
#     def clean(self):
#         super().clean()
#         self.email = self.__class__.objects.normalize_email(self.email)
#
#     def get_full_name(self):
#         """
#         Return the first_name plus the last_name, with a space in between.
#         """
#         full_name = "%s %s" % (self.first_name, self.last_name)
#         return full_name.strip()
#
#     def get_short_name(self):
#         """Return the short name for the user."""
#         return self.first_name
#
#     def email_user(self, subject, message, from_email=None, **kwargs):
#         """Send an email to this user."""
#         send_mail(subject, message, from_email, [self.email], **kwargs)
