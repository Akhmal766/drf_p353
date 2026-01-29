from datetime import timedelta

from django.db.models import Count, Q
from django.db.models.enums import IntegerChoices
from django.db.models.functions import Length
from django.utils.timezone import now
from django_filters import FilterSet, NumberFilter, ChoiceFilter, BooleanFilter

from apps.models import User, Order, ProductImage, Product


class UserFilterSet(FilterSet):
    number = NumberFilter(method='number_order_filter', label=" buyurtmalar ...dan ko'plar")

    class Meta:
        model = User
        fields = []

    def number_order_filter(self, queryset, name, value):
        return queryset.filter().annotate(
            count=Count('orders', filter=Q(orders__status=Order.Status.DELIVERED))).filter(
            count__gte=value)

    # def last_login_filter(self, queryset, name, value):
    #     return queryset.filter(last_login__data=value)


class OrderFilterSet(FilterSet):
    class PeriodChoice(IntegerChoices):
        ONE_DAY = 1, '1 kun'
        THREE_DAY = 3, '3 kun'
        ONE_WEEK = 7, '1 hafta'

    period = ChoiceFilter(choices=PeriodChoice.choices, field_name='period_filter')

    def period_filter(self, queryset, name, value):
        return queryset.filter(created_at__date__gte=now() - timedelta(days=int(value)))

    class Meta:
        model = Order
        fields = []


class ProductImageFilterSet(FilterSet):
    class Meta:
        model = ProductImage
        fields = ['product_id']


class ProductFilterSet(FilterSet):
    sum_category = NumberFilter(method='is_sum_category_filter')
    number = NumberFilter(method='number_image_filter', label="rasmlari ...dan ko'plar productlar")
    is_image = BooleanFilter(method='is_image_filter')

    class Meta:
        model = Product
        fields = []

    def is_sum_category_filter(self, queryset, filed_name, value):
        return queryset.annotate(name_len=Length('category__name')).filter(name_len=value)

    def number_image_filter(self, queryset, filed_name, value):
        return queryset.annotate(images_count=Count('images')).filter(images_count=value)

    def is_image_filter(self, queryset, filed_name, value):
        if value is True:
            return queryset.filter(images__isnull=False).order_by('id').distinct()

        return queryset
