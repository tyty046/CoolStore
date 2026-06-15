from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from goods.models import Category, Goods
from django.core.paginator import Paginator


# Create your views here.
def catalog_home(request):
    root_categories = Category.objects.filter(
        parent_category__isnull=True,
        show_on_main=True
    ).prefetch_related('children')
    return render(request, 'goods/home.html', {'categories': root_categories})

def search_view(request):
    query = request.GET.get('q', '').strip()
    goods_results = []
    category_results = []
    if query:
        goods_results = Goods.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query),
            is_active=True
        ).order_by('-created_at')
        category_results = Category.objects.filter(name__icontains=query)
    return render(request, 'goods/search.html', {
        'query': query,
        'goods_results': goods_results,
        'category_results': category_results,
    })

def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)
    # Берём товары, которые принадлежат этой категории
    goods_list = Goods.objects.filter(category=category).order_by('-id')
    paginator = Paginator(goods_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'goods/products.html', {'page_obj': page_obj, 'category': category})
def product_detail(request, slug):
    product = get_object_or_404(Goods, slug=slug, is_active=True)
    return render(request, 'goods/product_detail.html', {'product': product})