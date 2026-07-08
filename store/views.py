from django.shortcuts import render, get_object_or_404, redirect
from .models import  Product, Order, OrderItem
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.http import HttpResponse
from .forms import RegisterForm

# Create your views here.
def home(request):
        products = Product.objects.all()
        return render(request,"home.html", {"products":products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request,"product.html", {"product": product})

def register(request):
        if request.method == 'POST':
            form = RegisterForm(request.POST)

            if form.is_valid():
                user = form.save(commit=False)

                user.set_password(form.cleaned_data['password'])

                user.save()

            return redirect('login')
        
        else:
            form = RegisterForm()

        return render(request, 'register.html', {'form': form})

def add_to_cart(request, pk):
    cart = request.session.get('cart', {})
    pk = str(pk)
    if pk in cart:
        cart[pk] +=1
    else:
        cart[pk] =1
    request.session['cart'] = cart
    return redirect('view_cart')

def remove_from_cart(request, pk):
    cart = request.session.get('cart', {})
    pk = str(pk)
    if pk in cart:
        del cart[pk]
    request.session['cart'] = cart
    return redirect('view_cart')

def view_cart(request):

    cart = request.session.get('cart', {})

    cart_items = []

    for product_id, quantity in cart.items():

        product = Product.objects.get(id=product_id)

        cart_items.append({
            'product': product,
            'quantity': quantity
        })
    return render(request,'cart.html',{'cart_items': cart_items})

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)
                return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form}
    )

def user_logout(request):
    logout(request)
    return redirect('home')

def place_order(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('view_cart')
    order = Order.objects.create(user=request.user)
    for product_id, quantity in cart.item():
        product = Product.objects.get(id=product_id)
        OrderItem.objects.create(oredr=order, product=product, quantity=quantity)
    request.session['cart'] = {}

    return render(request, 'order_success.html', {'order': order})