from django.db.models import ForeignKey, CASCADE, Model
from django.db.models.fields import CharField

from apps.models.base import ImageBaseModel, SlugBaseModel, CreatedBaseModel


class Seller(SlugBaseModel, CreatedBaseModel):
    name = CharField(max_length=255)
    owner = ForeignKey('apps.User', CASCADE)
    address = CharField(max_length=255)


class Manufacturer(SlugBaseModel, CreatedBaseModel, ImageBaseModel):
    name = CharField(max_length=255)

    def __str__(self):
        return self.name


class ManufactureCategory(Model):
    manufacturer = ForeignKey('apps.Manufacturer', CASCADE, to_field="slug")
    category = ForeignKey('apps.Category', CASCADE, to_field="slug")
