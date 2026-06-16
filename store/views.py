from decimal import Decimal
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CheckoutForm, ProfileForm, RegisterForm
from .models import Cart, CartItem, Category, Coupon, FoodItem, Order, OrderItem, Profile, Restaurant


def index(request):
    categories = Category.objects.all()[:6]
    foods = FoodItem.objects.filter(is_available=True).select_related("restaurant").order_by("-created_at")[:8]
    restaurants = Restaurant.objects.filter(is_open=True)[:4]
    return render(request, "store/index.html", {"categories": categories, "foods": foods, "restaurants": restaurants})


def menu(request):
    foods = FoodItem.objects.filter(is_available=True).select_related("category", "restaurant")
    categories = Category.objects.all()
    query = request.GET.get("q", "")
    category_id = request.GET.get("category", "")
    if query:
        foods = foods.filter(name__icontains=query)
    if category_id:
        foods = foods.filter(category_id=category_id)
    return render(request, "store/menu.html", {"foods": foods, "categories": categories, "query": query})


@login_required
def add_to_cart(request, food_id):
    food = get_object_or_404(FoodItem, id=food_id, is_available=True)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, food=food)
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f"{food.name} added to cart.")
    return redirect(request.META.get("HTTP_REFERER", "store:menu"))


@login_required
def cart(request):
    cart_obj, _ = Cart.objects.get_or_create(user=request.user)
    return render(request, "store/cart.html", {"cart": cart_obj})


@login_required
def increase_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.quantity += 1
    item.save()
    return redirect("store:cart")


@login_required
def decrease_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()
    return redirect("store:cart")


@login_required
def remove_cart_item(request, item_id):
    get_object_or_404(CartItem, id=item_id, cart__user=request.user).delete()
    return redirect("store:cart")


@login_required
def checkout(request):
    cart_obj, _ = Cart.objects.get_or_create(user=request.user)
    if not cart_obj.items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect("store:menu")

    initial = {
        "full_name": request.user.get_full_name() or request.user.username,
        "phone": getattr(request.user.profile, "phone", ""),
        "address": getattr(request.user.profile, "address", ""),
    }
    form = CheckoutForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        subtotal = Decimal(cart_obj.total_price)
        coupon = None
        discount = Decimal("0.00")
        code = form.cleaned_data.get("coupon_code")
        if code:
            coupon = Coupon.objects.filter(code__iexact=code, active=True).first()
            if coupon:
                discount = subtotal * Decimal(coupon.discount_percent) / Decimal("100")
            else:
                messages.error(request, "Invalid coupon code.")
                return render(request, "store/checkout.html", {"form": form, "cart": cart_obj})

        order = form.save(commit=False)
        order.user = request.user
        order.coupon = coupon
        order.discount_amount = discount
        order.total_amount = subtotal - discount
        order.save()

        for item in cart_obj.items.select_related("food"):
            OrderItem.objects.create(
                order=order,
                food=item.food,
                food_name=item.food.name,
                price=item.food.price,
                quantity=item.quantity,
            )
        cart_obj.items.all().delete()
        return redirect("store:order_success", order_id=order.id)

    return render(request, "store/checkout.html", {"form": form, "cart": cart_obj})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "store/order_success.html", {"order": order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "store/order_history.html", {"orders": orders})


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        Profile.objects.create(user=user)
        login(request, user)
        messages.success(request, "Registration successful.")
        return redirect("store:index")
    return render(request, "store/register.html", {"form": form})


@login_required
def profile(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=profile_obj, initial={
        "first_name": request.user.first_name,
        "last_name": request.user.last_name,
        "email": request.user.email,
    })
    if request.method == "POST" and form.is_valid():
        request.user.first_name = form.cleaned_data["first_name"]
        request.user.last_name = form.cleaned_data["last_name"]
        request.user.email = form.cleaned_data["email"]
        request.user.save()
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("store:profile")
    return render(request, "store/profile.html", {"form": form})


@staff_member_required
def admin_dashboard(request):
    revenue = Order.objects.exclude(status="Cancelled").aggregate(total=Sum("total_amount"))["total"] or 0
    popular_foods = FoodItem.objects.annotate(order_count=Count("orderitem")).order_by("-order_count")[:5]
    stats = {
        "total_users": User.objects.count(),
        "total_orders": Order.objects.count(),
        "total_revenue": revenue,
        "popular_foods": popular_foods,
        "recent_orders": Order.objects.order_by("-created_at")[:8],
    }
    return render(request, "store/admin_dashboard.html", stats)
