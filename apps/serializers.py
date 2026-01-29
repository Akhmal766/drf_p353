from django.contrib.auth.hashers import make_password
from django.core.cache import cache
from rest_framework.exceptions import ValidationError
from rest_framework.fields import CharField, HiddenField, CurrentUserDefault, IntegerField
from rest_framework.serializers import ModelSerializer
from rest_framework_simplejwt.serializers import TokenObtainSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from apps.models import Product, User, Order, ProductImage, Category, Region, District, Seller, Address, Favorite, Card, \
    CardItem
from apps.models.utils import uz_phone_validator
from apps.tasks import register_key, generate_random_password, send_sms_code


class OrderSerializer(ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'


class CategorySerializer(ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class ProductImageSerializer(ModelSerializer):
    class Meta:
        model = ProductImage
        fields = '__all__'


class ProductModelSerializers(ModelSerializer):
    product_image = ProductImageSerializer(read_only=True, many=True)

    class Meta:
        model = Product
        fields = '__all__'


class RegionModelSerializer(ModelSerializer):
    class Meta:
        model = Region
        fields = '__all__'


class DistrictModelSerializer(ModelSerializer):
    class Meta:
        model = District
        # fields = '__all__'
        exclude = 'region',


class SellerModelSerializer(ModelSerializer):
    owner = HiddenField(default=CurrentUserDefault())

    class Meta:
        model = Seller
        fields = '__all__'


class UserRegisterSerializer(ModelSerializer):
    code = IntegerField(min_value=10_000, max_value=99_999, write_only=True)
    phone = CharField(max_length=25, validators=[uz_phone_validator])

    class Meta:
        model = User
        fields = ['phone', 'code']
        extra_kwargs = {'password': {'write_only': True}}

    def validate_phone(self, value):
        if User.objects.filter(phone=value).exists():
            raise ValidationError('Phone number already exist')
        return value

    def validate(self, attrs):
        phone = attrs.get('phone')
        code = attrs.get('code')
        cache_code = cache.get(register_key(phone))

        if code != cache_code:
            raise ValidationError("Wrong code")
        return attrs

    def create(self, validated_data):
        validated_data.pop('code', None)
        phone = validated_data.get('phone')
        password = generate_random_password()
        validated_data['password'] = make_password(password)
        text = f"Bu sizning parolingiz {password}"
        send_sms_code.enqueue(phone, text)
        self.user = super().create(validated_data)
        self.user.first_name = f"user-{self.user.id}"
        self.user.save(update_fields=['first_name'])
        return self.user

    def to_representation(self, instance):
        repr = super().to_representation(instance)
        refresh = RefreshToken.for_user(self.user)
        repr['refresh'] = str(refresh)
        repr['access'] = str(refresh.access_token)
        repr['data'] = UserSerializer(self.user).data
        return repr


class UserChangePasswordModelSerializer(ModelSerializer):
    old_password = CharField(max_length=255, write_only=True)
    confirm_password = CharField(max_length=255, write_only=True)

    class Meta:
        model = User
        fields = ['password', 'confirm_password', 'old_password']

    def validate(self, attrs: dict):
        for i in set(self.Meta.fields):
            if i not in attrs:
                raise ValidationError(f" {i} field is required")

        old_password = attrs.get('old_password')
        confirm_password = attrs.get('confirm_password')
        password = attrs.get('password')
        user = self.context['request'].user

        if not user.check_password(old_password):
            raise ValidationError('Old password is not correct')

        if password != confirm_password:
            raise ValidationError('Passwords do not match')

        attrs['password'] = make_password(password)
        return attrs

    def create(self, validated_data):
        validated_data.pop('password', None)
        validated_data.pop('confirm_password', None)
        return super().create(validated_data)


class UserSerializer(ModelSerializer):
    class Meta:
        model = User
        exclude = ['id', 'first_name', 'last_name', 'phone', 'birth_date', 'email']


class UserUpdateSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'birth_date']


class AddressCreateSerializer(ModelSerializer):
    user = HiddenField(default=CurrentUserDefault())

    class Meta:
        model = Address
        fields = ['region', 'district', 'house_number', 'apartment', 'floor', 'is_standard', 'user']

    def save(self, **kwargs):
        return Address.objects.exclude(id=kwargs['user'].id).update(is_standard=False)


class CustomTokenObtainSerializer(TokenObtainSerializer):
    token_class = RefreshToken

    def validate(self, attrs) -> dict[str, str]:
        data = super().validate(attrs)

        refresh = self.get_token(self.user)
        data['refresh'] = str(refresh)
        data['access'] = str(refresh.access_token)
        data['data'] = UserSerializer(self.user).data

        return data


class FavoriteProductSerializer(ModelSerializer):
    class Meta:
        model = Favorite
        fields = ['product', ]


class CartProductItemSerializer(ModelSerializer):
    class Meta:
        model = Product
        fields = 'name', 'price', 'discount'

    def to_representation(self, instance: Product):
        product_item = super().to_representation(instance)
        product_item['image'] = instance.images.first()
        product_item['seller_name'] = instance.seller.first_name
        return product_item


class CardItemSerializer(ModelSerializer):
    class Meta:
        model = CardItem
        fields = ['quantity']


def to_representation(self, instance):
    repr = super().to_representation(instance)
    product_dict = CartProductItemSerializer(instance.product).data
    return {**repr, **product_dict}


class CardSerializer(ModelSerializer):
    items = CardItemSerializer(read_only=True, many=True)

    class Meta:
        model = Card
        fields = ['items']
