from django.db.models import Min
from django.http import HttpResponse, JsonResponse, Http404
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LogoutView
from django.contrib import messages
from django.db.models import Q

from .models import Product, Customer, Cart, Wishlist
from .forms import CustomerRegistrationForm, CustomerProfileForm

# ─── Static Pages ────────────────────────────────────────────────────────────────
def home(request):
    return render(request, "app/home.html")

def about(request):
    return render(request, "app/about.html")

def contact(request):
    return render(request, "app/contact.html")

def category_list(request):
    return HttpResponse("This is the Category List Page")

# ─── Product Category & Detail ─────────────────────────────────────────────────
class CategoryView(View):
    def get(self, request, val):
        products = Product.objects.filter(category=val)
        titles = products.values('title').annotate(min_id=Min('id'))
        return render(request, "app/category.html", {
            'product':   products,
            'val':       val,
            'title':     titles,
        })

class ProductDetailView(View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        in_wishlist = False
        if request.user.is_authenticated:
            in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()
        return render(request, "app/productdetail.html", {'product': product, 'in_wishlist': in_wishlist})

# ─── Registration ───────────────────────────────────────────────────────────────
class CustomerRegistrationView(View):
    def get(self, request):
        form = CustomerRegistrationForm()
        return render(request, "app/customerregistration.html", {'form': form})

    def post(self, request):
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "🎉 Registered successfully!")
            return redirect('login')
        messages.error(request, "Please fix the errors below.")
        return render(request, "app/customerregistration.html", {'form': form})

# ─── Profile & Address ────────────────────────────────────────────────────────
class ProfileView(LoginRequiredMixin, View):
    def get(self, request):
        primary   = Customer.objects.filter(user=request.user).first()
        all_addrs = Customer.objects.filter(user=request.user)
        form      = CustomerProfileForm()
        return render(request, "app/profile.html", {
            'customer':  primary,
            'addresses': all_addrs,
            'form':      form,
        })

    def post(self, request):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            addr = form.save(commit=False)
            addr.user = request.user
            addr.save()
            messages.success(request, "✅ Address added.")
            return redirect('profile')
        messages.error(request, "Invalid input.")
        return self.get(request)

@login_required
def edit_profile(request):
    customer = Customer.objects.filter(user=request.user).first()
    form     = CustomerProfileForm(request.POST or None, instance=customer)
    if request.method == 'POST' and form.is_valid():
        cust = form.save(commit=False)
        cust.user = request.user
        cust.save()
        messages.success(request, "✅ Profile updated.")
        return redirect('profile')
    return render(request, "app/edit_profile.html", {'form': form})

@login_required
def add_address(request):
    form = CustomerProfileForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        addr = form.save(commit=False)
        addr.user = request.user
        addr.save()
        messages.success(request, "✅ Address added.")
        return redirect('profile')
    return render(request, "app/add_address.html", {'form': form})

@login_required
def edit_address(request, id):
    address = get_object_or_404(Customer, id=id, user=request.user)
    form = CustomerProfileForm(request.POST or None, instance=address)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "✅ Address updated.")
        return redirect('profile')
    return render(request, "app/edit_address.html", {'form': form})

# ─── Logout ───────────────────────────────────────────────────────────────────
class CustomLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        messages.success(request, "👋 Logged out successfully.")
        return super().dispatch(request, *args, **kwargs)

# ─── Cart ─────────────────────────────────────────────────────────────────────
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f"✅ Added “{product.title}” to cart.")
    return redirect('show_cart')

@login_required
def show_cart(request):
    items = Cart.objects.filter(user=request.user)
    amount = sum(item.total_cost for item in items)
    shipping = 40 if items else 0
    total = amount + shipping
    return render(request, "app/cart.html", {
        'cart_items': items,
        'amount': amount,
        'totalamount': total,
    })

@login_required
def remove_cart_item(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    item.delete()
    messages.success(request, "🗑️ Removed from cart.")
    return redirect('show_cart')

# ─── Checkout ─────────────────────────────────────────────────────────────────
@login_required
def checkout(request):
    user = request.user
    items = Cart.objects.filter(user=user)
    subtotal = sum(ci.quantity * ci.product.discounted_price for ci in items)
    shipping = 40 if items else 0
    total = subtotal + shipping
    addresses = Customer.objects.filter(user=user)
    return render(request, "app/checkout.html", {
        'cart_items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'addresses': addresses,
    })

# ─── Quantity AJAX ────────────────────────────────────────────────────────────
@login_required
def increase_quantity(request):
    cart_id = request.GET.get('cart_id')
    if not cart_id:
        raise Http404
    ci = get_object_or_404(Cart, id=cart_id, user=request.user)
    ci.quantity += 1
    ci.save()
    return JsonResponse({'quantity': ci.quantity, 'total_cost': ci.total_cost})

@login_required
def decrease_quantity(request):
    cart_id = request.GET.get('cart_id')
    if not cart_id:
        raise Http404
    ci = get_object_or_404(Cart, id=cart_id, user=request.user)
    if ci.quantity > 1:
        ci.quantity -= 1
        ci.save()
    return JsonResponse({'quantity': ci.quantity, 'total_cost': ci.total_cost})

# ─── Wishlist ─────────────────────────────────────────────────────────────────
@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    messages.success(request, f"💖 {product.title} added to your wishlist.")
    return redirect('wishlist')

@login_required
def remove_from_wishlist(request, product_id):
    Wishlist.objects.filter(user=request.user, product_id=product_id).delete()
    messages.success(request, "❌ Removed from wishlist.")
    return redirect('wishlist')

@login_required
def wishlist_view(request):
    items = Wishlist.objects.filter(user=request.user)
    return render(request, 'app/wishlist.html', {'wishlist_items': items})




def search_view(request):
    query = request.GET.get("q", "").strip()
    
    if query:
        products = Product.objects.filter(
            Q(title__icontains=query)
        ).distinct()
    else:
        products = Product.objects.none()  # No results if query is blank

    return render(request, "app/search.html", {
        "query": query,
        "products": products
    })