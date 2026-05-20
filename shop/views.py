from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Product
from .models import Product, Order
from django.contrib.auth.decorators import login_required


def home(request):
    query = request.GET.get('q')
    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()
    return render(request, 'home.html', {
        'products': products
    })

def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1
    request.session['cart'] = cart
    return redirect('cart')

def cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    for key, value in cart.items():
        product = Product.objects.get(id=key)
        subtotal = product.price * value
        total += subtotal
        cart_items.append({
            'product': product,
            'quantity': value,
            'subtotal': subtotal
        })

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
    request.session['cart'] = cart
    return redirect('cart')

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    for key, value in cart.items():
        product = Product.objects.get(id=key)
        subtotal = product.price * value
        total += subtotal
        cart_items.append({
            'product': product,
            'quantity': value,
            'subtotal': subtotal
        })
    if request.method == 'POST':
        address = request.POST['address']
        for item in cart_items:
            Order.objects.create(
                user=request.user,
                product=item['product'],
                quantity=item['quantity'],
                total_price=item['subtotal'],
                address=address
            )

        request.session['cart'] = {}
        return render(request, 'success.html')

    return render(request, 'checkout.html',
                  {
                      'cart_items': cart_items,
                      'total': total
                  })

def increase_quantity(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        cart[str(product_id)] += 1
    request.session['cart'] = cart
    return redirect('cart')

def decrease_quantity(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        cart[str(product_id)] -= 1
        if cart[str(product_id)] <= 0:
            del cart[str(product_id)]
    request.session['cart'] = cart
    return redirect('cart')

def signup(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('signup')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, 'Account created successfully')
        return redirect('login')

    return render(request, 'signup.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'login.html')

def user_logout(request):
    logout(request)

    return redirect('home')

def product_detail(request, product_id):
    product = Product.objects.get(id= product_id)
    return render(request, 'product_detail.html', {'product': product})

@login_required
def orders(request):
    user_orders = Order.objects.filter(user=request.user).order_by('-order_date')

    return render(request, 'orders.html', {'orders': user_orders})