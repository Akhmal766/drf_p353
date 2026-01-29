from django.contrib import admin

from apps.models import Product, User


# Register your models here.
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    pass

