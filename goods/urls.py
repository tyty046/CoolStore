from django.urls import path
from  . import views
from django.conf import settings
urlpatterns = [
    # Страница со списком корневых категорий
    path('', views.catalog_home, name='catalog'),

    # Страница товаров конкретной категории (подкатегории)
    path('catalog/<slug:slug>/', views.category_products, name='category_products'),

    # Детальная страница товара (опционально, если реализована)
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('search/', views.search_view, name='search'),
]

