from .models import Cart


def cart_counter(request):
    if not request.user.is_authenticated:
        return {"cart_count": 0}
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return {"cart_count": cart.total_items}
