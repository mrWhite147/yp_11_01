from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib.auth.models import User, Group
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Product, Category, Brand, Order, OrderItem, Review, CustomerProfile, PromoCode, Supplier
from .forms import (
    OrderCreateForm, UserUpdateForm, ProfileUpdateForm, AdminReviewForm, SupplierForm,
    ProductForm, CategoryForm, BrandForm, ReviewForm, OrderStatusForm,
    AdminOrderCreateForm, AdminOrderItemForm, PromoCodeForm
)

def is_admin_or_manager(user):
    return user.is_active and (user.is_superuser or user.groups.filter(name='Managers').exists())

def index(request):
    query = request.GET.get('q')
    category_id = request.GET.get('category')
    brand_id = request.GET.get('brand')

    products = Product.objects.all()
    categories = Category.objects.all()
    brands = Brand.objects.all()

    if query:
        products = products.filter(name__icontains=query)
    if category_id:
        products = products.filter(category_id=category_id)
    if brand_id:
        products = products.filter(brand_id=brand_id)

    return render(request, 'index.html', {
        'products': products,
        'categories': categories,
        'brands': brands,
        'query': query
    })

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.all().order_by('-created_at')

    if request.method == 'POST':
        if request.user.is_authenticated:
            form = ReviewForm(request.POST)
            if form.is_valid():
                review = form.save(commit=False)
                review.product = product
                review.user = request.user
                review.save()
                return redirect('product_detail', pk=product.pk)
        else:
            return redirect('login')
    else:
        form = ReviewForm()

    return render(request, 'product_detail.html', {
        'product': product,
        'reviews': reviews,
        'form': form
    })

def cart_detail(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0

    for p_id, item in cart.items():
        product = get_object_or_404(Product, id=p_id)
        current_price = product.get_discounted_price()

        item_total = current_price * item['quantity']
        total_price += item_total

        cart_items.append({
            'product': product,
            'quantity': item['quantity'],
            'total': item_total,
            'price_at_moment': current_price
        })

    return render(request, 'cart.html', {'cart_items': cart_items, 'total_price': total_price})

def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    p_id = str(product_id)
    cart[p_id] = {'quantity': cart.get(p_id, {'quantity': 0})['quantity'] + 1}
    request.session['cart'] = cart
    return redirect('cart_detail')

def update_cart(request, product_id, action):
    cart = request.session.get('cart', {})
    p_id = str(product_id)
    if p_id in cart:
        if action == 'add':
            cart[p_id]['quantity'] += 1
        elif action == 'remove':
            cart[p_id]['quantity'] -= 1
            if cart[p_id]['quantity'] < 1: del cart[p_id]
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('cart_detail')

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session['cart'] = cart
    return redirect('cart_detail')

@login_required
def order_create(request):
    cart = request.session.get('cart', {})
    if not cart: return redirect('home')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()

            total = 0
            for p_id, data in cart.items():
                product = get_object_or_404(Product, id=p_id)
                qty = data['quantity']

                purchase_price = product.get_discounted_price()
                total += purchase_price * qty

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    price=purchase_price,
                    quantity=qty
                )

                if product.stock >= qty:
                    product.stock -= qty
                else:
                    product.stock = 0
                product.save()

            order.total_amount = total
            order.save()

            request.session['cart'] = {}
            return render(request, 'order_success.html', {'order': order})
    else:
        form = OrderCreateForm()
    return render(request, 'order_create.html', {'form': form})

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'order_list.html', {'orders': orders})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            group, created = Group.objects.get_or_create(name='user')
            user.groups.add(group)
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

@login_required
def profile_view(request):
    profile, created = CustomerProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, instance=profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)
    return render(request, 'profile.html', {'u_form': u_form, 'p_form': p_form})

@user_passes_test(is_admin_or_manager)
def admin_dashboard(request):
    return render(request, 'admin_panel/dashboard.html', {
        'p_count': Product.objects.count(),
        'o_count': Order.objects.count(),
        'u_count': User.objects.count(),
        'c_count': Category.objects.count(),
        'r_count': Review.objects.count(),
        'b_count': Brand.objects.count(),
        'pr_count': PromoCode.objects.count(),
        's_count': Supplier.objects.count()
    })

@user_passes_test(is_admin_or_manager)
def admin_products(request):
    products = Product.objects.all().order_by('-id')
    return render(request, 'admin_panel/products.html', {'products': products})

@user_passes_test(is_admin_or_manager)
def admin_product_upsert(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('admin_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'admin_panel/product_form.html', {'form': form, 'product': product})

@user_passes_test(is_admin_or_manager)
def admin_product_delete(request, pk):
    get_object_or_404(Product, pk=pk).delete()
    return redirect('admin_products')

@user_passes_test(is_admin_or_manager)
def admin_categories(request):
    items = Category.objects.all()
    return render(request, 'admin_panel/categories.html', {'items': items})

@user_passes_test(is_admin_or_manager)
def admin_category_upsert(request, pk=None):
    obj = get_object_or_404(Category, pk=pk) if pk else None
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return redirect('admin_categories')
    else:
        form = CategoryForm(instance=obj)
    return render(request, 'admin_panel/generic_form.html', {'form': form, 'title': 'категорию'})

@user_passes_test(is_admin_or_manager)
def admin_category_delete(request, pk):
    get_object_or_404(Category, pk=pk).delete()
    return redirect('admin_categories')

@user_passes_test(is_admin_or_manager)
def admin_brands(request):
    items = Brand.objects.all()
    return render(request, 'admin_panel/brands.html', {'items': items})

@user_passes_test(is_admin_or_manager)
def admin_brand_upsert(request, pk=None):
    obj = get_object_or_404(Brand, pk=pk) if pk else None
    if request.method == 'POST':
        form = BrandForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return redirect('admin_brands')
    else:
        form = BrandForm(instance=obj)
    return render(request, 'admin_panel/generic_form.html', {'form': form, 'title': 'бренд'})

@user_passes_test(is_admin_or_manager)
def admin_brand_delete(request, pk):
    get_object_or_404(Brand, pk=pk).delete()
    return redirect('admin_brands')

@user_passes_test(is_admin_or_manager)
def admin_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'admin_panel/orders.html', {'orders': orders})

@user_passes_test(is_admin_or_manager)
def admin_order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'admin_panel/order_detail.html', {'order': order})

@user_passes_test(is_admin_or_manager)
def admin_order_create(request):
    if request.method == 'POST':
        form = AdminOrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save()
            return redirect('admin_order_detail', pk=order.pk)
    else:
        form = AdminOrderCreateForm()
    return render(request, 'admin_panel/generic_form.html', {'form': form, 'title': 'заказ'})

@user_passes_test(is_admin_or_manager)
def admin_order_update(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            return redirect('admin_orders')
    else:
        form = OrderStatusForm(instance=order)
    return render(request, 'admin_panel/generic_form.html', {'form': form, 'title': 'заказ'})

@user_passes_test(is_admin_or_manager)
def admin_order_delete(request, pk):
    get_object_or_404(Order, pk=pk).delete()
    return redirect('admin_orders')

@user_passes_test(is_admin_or_manager)
def admin_order_item_add(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        form = AdminOrderItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.order = order
            item.save()
            order.total_amount += (item.price * item.quantity)
            order.save()
            return redirect('admin_order_detail', pk=order.pk)
    else:
        form = AdminOrderItemForm()
    return render(request, 'admin_panel/generic_form.html', {'form': form, 'title': f'товар в заказ №{order.id}'})

@user_passes_test(is_admin_or_manager)
def admin_reviews(request):
    reviews = Review.objects.all().order_by('-created_at')
    return render(request, 'admin_panel/reviews.html', {'reviews': reviews})

@user_passes_test(is_admin_or_manager)
def admin_review_upsert(request, pk=None):
    obj = get_object_or_404(Review, pk=pk) if pk else None
    if request.method == 'POST':
        form = AdminReviewForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return redirect('admin_reviews')
    else:
        form = AdminReviewForm(instance=obj)
    return render(request, 'admin_panel/generic_form.html', {'form': form, 'title': 'отзыв'})

@user_passes_test(is_admin_or_manager)
def admin_review_delete(request, pk):
    get_object_or_404(Review, pk=pk).delete()
    return redirect('admin_reviews')

@user_passes_test(is_admin_or_manager)
def admin_suppliers(request):
    items = Supplier.objects.all()
    return render(request, 'admin_panel/suppliers.html', {'items': items})

@user_passes_test(is_admin_or_manager)
def admin_supplier_upsert(request, pk=None):
    obj = get_object_or_404(Supplier, pk=pk) if pk else None
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return redirect('admin_suppliers')
    else:
        form = SupplierForm(instance=obj)
    return render(request, 'admin_panel/generic_form.html', {'form': form, 'title': 'поставщика'})

@user_passes_test(is_admin_or_manager)
def admin_supplier_delete(request, pk):
    get_object_or_404(Supplier, pk=pk).delete()
    return redirect('admin_suppliers')

@user_passes_test(is_admin_or_manager)
def admin_promocodes(request):
    items = PromoCode.objects.all()
    return render(request, 'admin_panel/promocodes.html', {'items': items})

@user_passes_test(is_admin_or_manager)
def admin_promocode_upsert(request, pk=None):
    obj = get_object_or_404(PromoCode, pk=pk) if pk else None
    if request.method == 'POST':
        form = PromoCodeForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return redirect('admin_promocodes')
    else:
        form = PromoCodeForm(instance=obj)
    return render(request, 'admin_panel/generic_form.html', {'form': form, 'title': 'промокод'})