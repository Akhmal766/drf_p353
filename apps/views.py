from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.generics import ListCreateAPIView, \
    RetrieveUpdateDestroyAPIView, ListAPIView, UpdateAPIView, CreateAPIView, DestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from rest_framework.views import APIView

from apps.filters import OrderFilterSet, ProductImageFilterSet, ProductFilterSet
from apps.models import Product, User, Order, ProductImage, Category, Region, District, Address, Favorite, CardItem, \
    Card
from apps.pagination import CustomCursorPagination
from apps.serializers import ProductModelSerializers, OrderSerializer, ProductImageSerializer, \
    CategorySerializer, RegionModelSerializer, DistrictModelSerializer, \
    UserSerializer, UserChangePasswordModelSerializer, UserUpdateSerializer, UserRegisterSerializer, \
    AddressCreateSerializer, FavoriteProductSerializer, CardSerializer, CardItemSerializer
from apps.tasks import register_sms


# Create your views here.
@extend_schema(tags=['category'])
class CategoryCreateListView(ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    throttle_classes = [AnonRateThrottle, UserRateThrottle]


@extend_schema(tags=['product'])
class ProductApiListView(ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductModelSerializers
    filter_backends = DjangoFilterBackend, OrderingFilter, SearchFilter
    filterset_class = ProductFilterSet
    search_fields = ('name', 'category__name')
    pagination_class = CustomCursorPagination
    ordering_fields = 'name', 'price',
    # filterset_fields = '__all__'


@extend_schema(tags=['product'])
class ProductAPIRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductModelSerializers

    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)


@extend_schema(tags=['Order'])
class OrderListView(ListAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    filterset_class = OrderFilterSet


@extend_schema(tags=['product'])
class ProductImageApiListCreateView(ListCreateAPIView):
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    filterset_class = ProductImageFilterSet


@extend_schema(tags=['address'])
class RegionListView(ListAPIView):
    queryset = Region.objects.all()
    serializer_class = RegionModelSerializer
    pagination_class = None


@extend_schema(tags=['address'])
class DistrictListView(ListAPIView):
    queryset = District.objects.all()
    serializer_class = DistrictModelSerializer
    pagination_class = None
    filterset_fields = 'region_id',
    permission_classes = [IsAuthenticated, ]


@extend_schema(tags=['address'])
class AddressCreateAPIView(CreateAPIView):
    queryset = Address.objects.all()
    serializer_class = AddressCreateSerializer
    # permission_classes = [IsAuthenticated, ]
    pagination_class = None


@extend_schema(tags=['user'])
class UserListView(ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None


@extend_schema(tags=['user'])
class UserCheckPhoneAPIView(APIView):
    def get(self, request, phone):
        is_exists = User.objects.filter(phone=phone).exists()
        if not is_exists:
            register_sms.enqueue(phone)

        return Response({'data': {'is_exists': is_exists}})


@extend_schema(tags=['user'])
class UserUpdatePasswordUpdateAPIView(UpdateAPIView):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated, ]
    serializer_class = UserChangePasswordModelSerializer


@extend_schema(tags=['user'])
class UserRegisterAPIView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer


@extend_schema(tags=['user'])
class UserUpdateAPIView(UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserUpdateSerializer
    permission_classes = [IsAuthenticated]


@extend_schema(tags=['product'])
class FavoriteProductListView(ListAPIView):
    queryset = Favorite.objects.all()
    serializer_class = FavoriteProductSerializer
    permission_classes = [IsAuthenticated]


@extend_schema(tags=['user'])
class CardItemProductListAPIView(ListAPIView):
    queryset = CardItem.objects.all()
    permission_classes = [IsAuthenticated]
    pagination_class = None
    serializer_class = CardItemSerializer


@extend_schema(tags=['user'])
class CardProductListAPIView(ListAPIView):
    queryset = Card.objects.all()
    serializer_class = CardSerializer
    permission_classes = [IsAuthenticated]

    # def get_object(self):
    #     return CardItem.objects.filter(card__owner = self.request.user)

@extend_schema(tags=['user'])
class CardItemDeleteAPIView(DestroyAPIView):
    queryset = CardItem.objects.all()
    serializer_class = CardItemSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None



@extend_schema(tags=['user'])
class CardItemUpdateAPIView(UpdateAPIView):
    queryset = CardItem.objects.all()
    serializer_class = CardItemSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

