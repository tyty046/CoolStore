from django.contrib import admin
from .models import *
from unfold.admin import ModelAdmin
from .models import Goods

# Register your models here.
from django.contrib import admin
from .models import Category

@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ['name', 'parent_category', 'show_on_main', 'external_id', 'id']
    list_filter = ['show_on_main', 'parent_category']
    search_fields = ['name', 'external_id']
    list_editable = ['show_on_main']
    list_per_page = 25
    ordering = ['parent_category__name', 'name']
    fieldsets = (
        ('Основное', {
            'fields': ('name', 'slug', 'external_id', 'parent_category', 'description')
        }),
        ('Отображение', {
            'fields': ('image', 'show_on_main'),
            'classes': ('collapse',),
        }),
    )
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ['parent_category']

@admin.register(Goods)
class GoodsAdmin(ModelAdmin):
    list_display = ['name', 'price', 'category', 'stock', 'is_active', 'is_new', 'is_bestseller']
    list_filter = ['category', 'is_active', 'is_new', 'is_bestseller', 'created_at']
    search_fields = ['name', 'sku', 'external_id']
    list_editable = ['price', 'stock', 'is_active', 'is_new', 'is_bestseller']
    list_per_page = 25
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ['category']
    fieldsets = (
        ('Идентификация', {
            'fields': ('external_id', 'sku', 'name', 'slug')
        }),
        ('Категория и цены', {
            'fields': ('category', 'price', 'old_price', 'stock')
        }),
        ('Описание', {
            'fields': ('short_description', 'description')
        }),
        ('Изображения', {
            'fields': ('image',),
            'description': 'Главное изображение. Дополнительные — во вкладке ниже.'
        }),
        ('Статусы', {
            'fields': ('is_active', 'is_new', 'is_bestseller'),
            'classes': ('collapse',),
        }),
        ('Характеристики (JSON)', {
            'fields': ('attributes',),
            'classes': ('collapse',),
        }),
        ('Метаданные', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = ['created_at', 'updated_at']


    # Действие для публикации выбранных товаров
    actions = ['make_active', 'make_inactive']

    @admin.action(description='Активировать выбранные товары')
    def make_active(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description='Деактивировать выбранные товары')
    def make_inactive(self, request, queryset):
        queryset.update(is_active=False)