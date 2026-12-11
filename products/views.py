
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Order, OrderItem,Wishlist,Review
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator

def home(request):
    return render(request, 'products/home.html')


def product_list(request):
    search = request.GET.get('search')
    category = request.GET.get('category')

    products = Product.objects.all()

    if search:
        products = products.filter(Product_name__icontains=search)

    if category:
        products = products.filter(category=category)
    sort = request.GET.get('sort')

    if sort == 'low':
        products = products.order_by('price')

    elif sort == 'high':
        products = products.order_by('-price')

    elif sort == 'az':
        products = products.order_by('Product_name')

    elif sort == 'za':
        products = products.order_by('-Product_name')

    categories = Product.objects.values_list(
        'category', flat=True
    ).distinct()
    paginator = Paginator(products, 4)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    cart = request.session.get('cart', {})

    for product in page_obj:
        product.cart_quantity = cart.get(str(product.id), 0)

        product.reviews_list = Review.objects.filter(
            product=product
        ).order_by('-created_at')
    return render(request, 'products/product_list.html', {
        'products': page_obj,
        'page_obj': page_obj,
        'search': search,
        'categories': categories,
        'selected_category': category
    })


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})
    product_id = str(product.id)

    if product_id not in cart:
        cart[product_id] = 1

    request.session['cart'] = cart

    return redirect('product_list')


def view_cart(request):
    cart = request.session.get('cart', {})
    products = Product.objects.filter(id__in=cart.keys())

    cart_items = []
    grand_total = 0

    for product in products:
        quantity = cart[str(product.id)]
        total = product.price * quantity
        grand_total += total

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'total': total
        })

    return render(request, 'products/cart.html', {
        'cart_items': cart_items,
        'grand_total': grand_total
    })


def update_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        product_id = str(product_id)
        action = request.POST.get('action')

        if action == 'increase':
            cart[product_id] = cart.get(product_id, 0) + 1

        elif action == 'decrease':
            if product_id in cart:
                cart[product_id] -= 1

                if cart[product_id] <= 0:
                    del cart[product_id]

        request.session['cart'] = cart

    return redirect('product_list')


def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('product_list')

    products = Product.objects.filter(id__in=cart.keys())
    grand_total = 0

    for product in products:
        grand_total += product.price * cart[str(product.id)]

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        email = request.POST.get('email')
        address = request.POST.get('address')

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            customer_name=customer_name,
            email=email,
            address=address,
            total_amount=grand_total
        )

        for product in products:
            quantity = cart[str(product.id)]

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )

        request.session['cart'] = {}

        return render(request, 'products/order_success.html', {
            'order': order
        })

    return render(request, 'products/checkout.html', {
        'grand_total': grand_total
    })


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('product_list')
    else:
        form = UserCreationForm()

    return render(request, 'products/register.html', {
        'form': form
    })


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('product_list')
    else:
        form = AuthenticationForm()

    return render(request, 'products/login.html', {
        'form': form
    })


def user_logout(request):
    logout(request)
    return redirect('product_list')


@login_required
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'products/my_orders.html', {
        'orders': orders
    })


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, 'products/order_detail.html', {
        'order': order
    })
@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )

    return redirect('product_list')
@login_required
def my_wishlist(request):
    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related('product')

    return render(request, 'products/wishlist.html', {
        'wishlist_items': wishlist_items
    })
@login_required
def remove_from_wishlist(request, wishlist_id):
    wishlist_item = get_object_or_404(
        Wishlist,
        id=wishlist_id,
        user=request.user
    )

    if request.method == 'POST':
        wishlist_item.delete()

    return redirect('my_wishlist')
@login_required
def wishlist_add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})

    product_id = str(product.id)

    cart[product_id] = cart.get(product_id, 0) + 1

    request.session['cart'] = cart

    return redirect('my_wishlist')

@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()

        if rating and rating.isdigit():
            rating = int(rating)

            if 1 <= rating <= 5 and comment:
                Review.objects.create(
                    user=request.user,
                    product=product,
                    rating=rating,
                    comment=comment
                )

    return redirect('product_list')
def view_reviews(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    reviews = Review.objects.filter(
        product=product
    ).order_by('-created_at')

    return render(request, 'products/reviews.html', {
        'product': product,
        'reviews': reviews
    })