from django.shortcuts import render, get_object_or_404

from goods.models import Category, Goods
from django.core.paginator import Paginator


# Create your views here.
def home(request):
    root_categories = Category.objects.filter(parent_category__isnull=True).prefetch_related('children')
    return render(request, 'goods/home.html', {'categories': root_categories})

def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)
    # Берём товары, которые принадлежат этой категории
    goods_list = Goods.objects.filter(category=category).order_by('-id')
    paginator = Paginator(goods_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'goods/home.html', {'page_obj': page_obj, 'category': category})