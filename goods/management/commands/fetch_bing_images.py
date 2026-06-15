import re
import time
import requests
from typing import Optional
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from goods.models import Goods
from ddgs import DDGS

def simplify_query(text: str) -> str:
    """Умное упрощение запроса."""
    text = text.replace("Персональный компьютер", "ПК")
    text = re.sub(r'\{.*?\}', '', text)
    text = re.sub(r'\b\d+x\d+GB\b', '', text)
    text = re.sub(r'\b\d+GB\b', '', text)
    text = re.sub(r'\b\d+TB\b', '', text)
    text = re.sub(r'[A-Za-z0-9_]+USB[0-9.]+', '', text)
    text = re.sub(r'/\w+/\w*/?', '', text)
    text = re.sub(r'[A-Z_]+_\w+', '', text)
    words = text.split()
    filtered = []
    for w in words:
        if w in ('с', 'на', 'и', 'или', 'RTL', 'Socket', 'LGA', 'ATX', 'mATX', 'PCI-E', 'SATA', 'ATA', 'GLAN'):
            continue
        if re.match(r'^\d+$', w) and len(w) < 5:
            continue
        if w in ('x16', 'x8', 'x4'):
            continue
        filtered.append(w)
    result = ' '.join(filtered[:5])
    if len(result.split()) < 2:
        simple = re.sub(r'[{}[\]/,]', '', text)
        result = ' '.join(simple.split()[:4])
    return result.strip()

class Command(BaseCommand):
    help = 'Скачивает изображения для товаров через DuckDuckGo'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=0, help='Ограничить количество товаров')
        parser.add_argument('--delay', type=float, default=1.0, help='Задержка между запросами (сек)')
        parser.add_argument('--no-simplify', action='store_true', help='Не упрощать запрос')
        parser.add_argument('--verbose', action='store_true', help='Показывать запрос')
        parser.add_argument('--clear-images', action='store_true', help='Удалить все изображения товаров перед загрузкой')
        parser.add_argument('--keep-files', action='store_true', help='При --clear-images удалять только записи в БД, но не файлы')

    def handle(self, *args, **options):
        limit = options['limit']
        delay = options['delay']
        no_simplify = options['no_simplify']
        verbose = options['verbose']
        clear_images = options['clear_images']
        keep_files = options['keep_files']

        if clear_images:
            self.stdout.write('Очистка изображений товаров...')
            products_with_images = Goods.objects.exclude(image='')
            count = products_with_images.count()
            for product in products_with_images:
                # Удаляем файл, если не указано keep_files
                if not keep_files and product.image:
                    # Удаляем файл из хранилища
                    product.image.delete(save=False)
                # Очищаем поле image
                product.image = None
                product.save(update_fields=['image'])
            self.stdout.write(self.style.SUCCESS(f'Удалено изображений: {count}'))

        products = Goods.objects.filter(image='')
        if limit:
            products = products[:limit]

        total = products.count()
        if not total:
            self.stdout.write(self.style.SUCCESS('Нет товаров без изображений.'))
            return

        self.stdout.write(f'Найдено товаров без фото: {total}. Начинаем загрузку...')
        success = 0
        failed = 0

        for idx, product in enumerate(products, 1):
            self.stdout.write(f'[{idx}/{total}] Обработка: "{product.name}"')
            query = product.name if no_simplify else simplify_query(product.name)
            if verbose and query != product.name:
                self.stdout.write(f'    Запрос: "{query}"')
            if self._download_image_for_product(product, query):
                success += 1
                self.stdout.write(self.style.SUCCESS('  ✅ Фото добавлено'))
            else:
                failed += 1
                self.stdout.write(self.style.ERROR('  ❌ Фото не найдено'))
            time.sleep(delay)

        self.stdout.write(self.style.SUCCESS(f'Готово! Успешно: {success}, не удалось: {failed}'))

    def _download_image_for_product(self, product: Goods, query: str) -> bool:
        try:
            image_url = self._search_image_url(query)
            if not image_url:
                return False
            return self._save_image_from_url(product, image_url)
        except Exception as e:
            self.stdout.write(f'    Ошибка: {e}')
            return False

    @staticmethod
    def _search_image_url(query: str) -> Optional[str]:
        with DDGS() as ddgs:
            results = ddgs.images(query, max_results=1)
            for result in results:
                return result.get('image')
        return None

    @staticmethod
    def _save_image_from_url(product: Goods, url: str) -> bool:
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            response = requests.get(url, timeout=15, headers=headers)
            response.raise_for_status()
            if not response.headers.get('content-type', '').startswith('image/'):
                return False
            filename = f'ddgs_{product.sku}.jpg'
            product.image.save(filename, ContentFile(response.content), save=True)
            return True
        except Exception as e:
            print(f'    Ошибка скачивания: {e}')
            return False