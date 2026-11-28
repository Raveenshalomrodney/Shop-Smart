from .models import CartItem, Category


def cart_count(request):
    count = 0
    if request.user.is_authenticated:
        count = sum(CartItem.objects.filter(user=request.user).values_list("quantity", flat=True))
    return {"cart_count": count, "nav_categories": Category.objects.all()}
