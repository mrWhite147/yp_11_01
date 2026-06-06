from django.shortcuts import render, get_object_or_404
from .models import Product, Category


def index(request):
    query = request.GET.get('q')
    category_id = request.GET.get('category')

    products = Product.objects.all()
    categories = Category.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if category_id:
        products = products.filter(category_id=category_id)

    context = {
        'products': products,
        'categories': categories,
        'query': query
    }
    return render(request, 'yp_ell/index.html', context)


def product_detail(request, pk):

    product = get_object_or_404(Product, pk=pk)

    context = {
        'product': product
    }
    return render(request, 'yp_ell/product_detail.html', context)