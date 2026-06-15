import json
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.db import transaction, IntegrityError
from goods.models import Category

class Command(BaseCommand):
    help = 'Загружает категории из JSON-файла, удаляя указанные ID и делая их детей корневыми'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Путь к JSON-файлу')

    @transaction.atomic
    def handle(self, *args, **options):
        file_path = options['json_file']
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Категории, которые нужно удалить (не создавать), а их детей сделать корневыми
        remove_ids = {'9756', '9975'}  # строки, потому что external_id у нас CharField

        # Очистка (опционально) – раскомментируйте, если нужно удалить все старые категории
        Category.objects.all().delete()

        for root_item in data:
            self._create_category(root_item, parent=None, remove_ids=remove_ids)

        self.stdout.write(self.style.SUCCESS('Категории успешно загружены'))

    def _create_category(self, node, parent=None, remove_ids=None):
        external_id = str(node.get('id'))
        name = node.get('name')
        if not external_id or not name:
            return

        if remove_ids and external_id in remove_ids:
            for child_node in node.get('childrens', []):
                self._create_category(child_node, parent=None, remove_ids=remove_ids)
            return

        # Генерация уникального имени и слага (как было)
        unique_name = name
        name_counter = 1
        while Category.objects.filter(name=unique_name).exists():
            unique_name = f"{name} ({name_counter})"
            name_counter += 1

        base_slug = slugify(unique_name)
        if not base_slug:
            base_slug = "category"
        slug = base_slug
        slug_counter = 1
        while Category.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{slug_counter}"
            slug_counter += 1

        # Получаем или создаём категорию, но НЕ трогаем show_on_main при обновлении
        category, created = Category.objects.get_or_create(
            external_id=external_id,
            defaults={
                'name': unique_name,
                'slug': slug,
                'parent_category': parent,
                'show_on_main': True  # только для новых
            }
        )
        if not created:
            # Обновляем только нужные поля, не меняя show_on_main
            category.name = unique_name
            category.slug = slug
            category.parent_category = parent
            category.save(update_fields=['name', 'slug', 'parent_category'])

        # Рекурсия по детям
        for child_node in node.get('childrens', []):
            self._create_category(child_node, parent=category, remove_ids=remove_ids)