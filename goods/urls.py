from django.urls import path
from  . import views
from django.conf import settings
urlpatterns = [
    path('',views.home,name='home'),
path('catalog/<slug:slug>/', views.category_products, name='category_products')  # добавьте эту строку
]

