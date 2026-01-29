from django.urls import path

from apps.views import ProductApiListView, ProductAPIRetrieveUpdateDestroyAPIView, \
    UserListView, OrderListView, ProductImageApiListCreateView, \
    CategoryCreateListView, RegionListView, DistrictListView, UserCheckPhoneAPIView, UserRegisterAPIView, \
    UserUpdateAPIView, UserUpdatePasswordUpdateAPIView, AddressCreateAPIView, CardProductListAPIView

urlpatterns = [
    # products
    path('products', ProductApiListView.as_view()),
    path('productImages', ProductImageApiListCreateView.as_view()),
    path('product/<int:pk>', ProductAPIRetrieveUpdateDestroyAPIView.as_view()),
    path('categories', CategoryCreateListView.as_view()),
    path('orders', OrderListView.as_view()),

    # address
    path('regions/', RegionListView.as_view()),
    path('districs/', DistrictListView.as_view()),
    path('add-address/', AddressCreateAPIView.as_view()),

    # users
    # path('user/<int:pk>', UserProductAPIRetrieveUpdateDestroyAPIView.as_view()),
    path('users', UserListView.as_view()),
    path('user/exist/<int:phone>', UserCheckPhoneAPIView.as_view()),
    # path('user/register', UserRegisterAPIView.as_view()),
    path('user/update/<int:pk>', UserUpdateAPIView.as_view()),
    path('user/changepassword', UserUpdatePasswordUpdateAPIView.as_view()),
    path('user/cards', CardProductListAPIView.as_view()),
]
