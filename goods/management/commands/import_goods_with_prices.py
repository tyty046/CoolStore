import json
import re
from decimal import Decimal, InvalidOperation
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from goods.models import Category, Goods

def clean_price_value(value, multiplier=Decimal('1.14')):
    """Очищает цену от нечисловых символов, преобразует в Decimal и умножает на multiplier."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        price_str = str(value)
    else:
        price_str = str(value).strip()
    cleaned = re.sub(r'[^\d.,]', '', price_str)
    cleaned = cleaned.replace(',', '.')
    parts = cleaned.split('.')
    if len(parts) > 2:
        cleaned = parts[0] + '.' + ''.join(parts[1:])
    try:
        price_decimal = Decimal(cleaned)
        price_with_markup = price_decimal * multiplier
        return price_with_markup.quantize(Decimal('0.01'))
    except (InvalidOperation, ValueError):
        return None

def load_multi_json(file_path):
    """
    Загружает JSON из файла, который может содержать:
    - один объект
    - массив объектов
    - несколько объектов подряд без обёртки (невалидный JSON, но мы чиним)
    """
    with open(file_path, 'r', encoding='utf-8-sig') as f:
        content = f.read()
    try:
        data = json.loads(content)
        if isinstance(data, list):
            return data
        else:
            return [data]
    except json.JSONDecodeError:
        objects = []
        i = 0
        length = len(content)
        while i < length:
            if content[i] == '{':
                brace_count = 1
                j = i + 1
                while j < length and brace_count > 0:
                    if content[j] == '{':
                        brace_count += 1
                    elif content[j] == '}':
                        brace_count -= 1
                    j += 1
                if brace_count == 0:
                    obj_str = content[i:j]
                    try:
                        obj = json.loads(obj_str)
                        objects.append(obj)
                    except json.JSONDecodeError:
                        pass
                    i = j
                else:
                    i += 1
            else:
                i += 1
        return objects

def extract_products_from_json(obj):
    """Рекурсивно извлекает список товаров из JSON-объекта."""
    products = []
    if isinstance(obj, dict):
        if 'products' in obj and isinstance(obj['products'], list):
            products.extend(obj['products'])
        if 'data' in obj and isinstance(obj['data'], dict) and 'products' in obj['data']:
            products.extend(obj['data']['products'])
        if 'sku' in obj:
            products.append(obj)
        for value in obj.values():
            products.extend(extract_products_from_json(value))
    elif isinstance(obj, list):
        for item in obj:
            products.extend(extract_products_from_json(item))
    return products

class Command(BaseCommand):
    help = 'Импорт товаров из первого JSON (описание, категория, sku) и обновление цен из второго JSON с наценкой'

    def add_arguments(self, parser):
        parser.add_argument('goods_file', type=str, help='Путь к первому JSON-файлу с товарами')
        parser.add_argument('prices_file', type=str, help='Путь ко второму JSON-файлу с ценами (sku + price)')
        parser.add_argument('--default-price', type=float, default=0, help='Цена по умолчанию, если товар не найден в файле цен')
        parser.add_argument('--multiplier', type=float, default=1.14, help='Коэффициент наценки (по умолчанию 1.14)')
        parser.add_argument('--clear-goods', action='store_true', help='Очистить таблицу товаров перед импортом')
        parser.add_argument('--remove-no-price', action='store_true', help='Удалить товары, у которых цена осталась равной default-price (т.е. не обновлена)')

    @transaction.atomic
    def handle(self, *args, **options):
        goods_file = options['goods_file']
        prices_file = options['prices_file']
        default_price = Decimal(str(options['default_price']))
        multiplier = Decimal(str(options['multiplier']))
        clear_goods = options['clear_goods']
        remove_no_price = options['remove_no_price']

        if clear_goods:
            self.stdout.write('Очистка таблицы товаров...')
            Goods.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Таблица товаров очищена.'))

        # ----- ШАГ 1. Импорт / обновление товаров из первого JSON -----
        self.stdout.write('Чтение файла с товарами...')
        try:
            goods_data = load_multi_json(goods_file)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Ошибка чтения файла товаров: {e}'))
            return

        total_goods = 0
        created_goods = 0
        updated_goods = 0
        skipped_no_category = 0

        for item in goods_data:
            total_goods += 1
            part = item.get('part')
            sku_raw = item.get('sku')
            name = item.get('name')
            if not part or not sku_raw or not name:
                self.stdout.write(self.style.WARNING(f'Пропущен товар: отсутствует part, sku или name: {item}'))
                continue

            sku = str(sku_raw)
            external_id = str(part)

            category_ext_id = item.get('category')
            category = None
            if category_ext_id is not None:
                category = Category.objects.filter(external_id=str(category_ext_id)).first()
            if not category:
                self.stdout.write(self.style.WARNING(
                    f'Категория с external_id={category_ext_id} не найдена. Товар "{name}" (part={part}) пропущен.'
                ))
                skipped_no_category += 1
                continue

            base_slug = slugify(name)
            slug = base_slug
            counter = 1
            while Goods.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            defaults = {
                'name': name,
                'slug': slug,
                'category': category,
                'sku': sku,
                'price': default_price,
                'stock': 0,
                'description': '',
                'short_description': name[:100],
                'attributes': {
                    'barcodes': item.get('barcodes', '').split(',') if item.get('barcodes') else [],
                    'multiplicity': item.get('multiplicity'),
                    'volume': item.get('volume'),
                    'weight': item.get('weight'),
                    'warranty': item.get('warranty'),
                    'has_image': item.get('has_image', False),
                    'vendor': item.get('vendor', ''),
                    'part': part,
                },
                'is_active': True,
            }
            defaults['attributes'] = {k: v for k, v in defaults['attributes'].items() if v is not None and v != ''}

            goods, created = Goods.objects.update_or_create(
                external_id=external_id,
                defaults=defaults
            )
            if created:
                created_goods += 1
            else:
                updated_goods += 1

        self.stdout.write(self.style.SUCCESS(
            f'Товары: обработано {total_goods}, создано {created_goods}, обновлено {updated_goods}, '
            f'пропущено (нет категории) {skipped_no_category}'
        ))

        # ----- ШАГ 2. Обновление цен из второго JSON -----
        self.stdout.write('Чтение файла с ценами...')
        try:
            price_objects = load_multi_json(prices_file)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Ошибка чтения файла цен: {e}'))
            return

        all_products = []
        for obj in price_objects:
            all_products.extend(extract_products_from_json(obj))

        if not all_products:
            self.stdout.write(self.style.ERROR('Не удалось извлечь список товаров с ценами'))
            return

        price_updated = 0
        price_skipped = 0
        for item in all_products:
            sku = str(item.get('sku'))
            price_raw = item.get('price')
            if not sku or price_raw is None:
                price_skipped += 1
                continue

            cleaned_price = clean_price_value(price_raw, multiplier)
            if cleaned_price is None:
                self.stdout.write(self.style.WARNING(f'Не удалось обработать цену для sku {sku}: {price_raw}'))
                price_skipped += 1
                continue

            updated = Goods.objects.filter(sku=sku).update(price=cleaned_price)
            if updated:
                price_updated += updated
            else:
                price_skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f'Обновление цен: обновлено {price_updated} товаров, пропущено {price_skipped}'
        ))

        # ----- ШАГ 3. Удаление товаров без цены (если включено) -----
        if remove_no_price:
            self.stdout.write('Удаление товаров без цены (цена = default_price)...')
            # Удаляем товары, у которых цена осталась равной default_price (не обновлена)
            deleted_count, _ = Goods.objects.filter(price=default_price).delete()
            self.stdout.write(self.style.SUCCESS(f'Удалено товаров с ценой {default_price}: {deleted_count}'))
        else:
            self.stdout.write('Пропуск удаления товаров без цены (используйте --remove-no-price для активации)')