from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import chatbot, recommender, voice
from .forms import BANKS, CheckoutForm
from .models import STATUS_STEPS, Activity, CartItem, Category, Order, OrderItem, Product, Review


# ---------- helpers ----------

def add_item(user, product, qty=1):
    """Add a product to the user's cart and record the activity."""
    item, created = CartItem.objects.get_or_create(
        user=user, product=product, defaults={"quantity": qty}
    )
    if not created:
        item.quantity = min(item.quantity + qty, 50)
        item.save()
    Activity.objects.create(user=user, product=product, action="cart")


def go_back(request, default="store:home"):
    target = request.POST.get("next", "")
    if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        return redirect(target)
    return redirect(default)


def read_quantity(request, default=1):
    try:
        return int(request.POST.get("quantity", default))
    except (TypeError, ValueError):
        return default


# ---------- shop pages ----------

def home(request):
    categories = Category.objects.all()
    products = Product.objects.select_related("category").order_by("category__name", "name")

    selected = request.GET.get("category", "")
    query = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "")
    sort_map = {"price_asc": "price", "price_desc": "-price", "rating": "-rating"}

    if sort in sort_map:
        products = products.order_by(sort_map[sort])
    if selected:
        products = products.filter(category__slug=selected)
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(voice_keywords__icontains=query)
        )

    filtering = bool(selected or query)
    recommended, trending, deals = [], [], []
    if not filtering:
        if request.user.is_authenticated:
            recommended = recommender.recommend_for_user(request.user, 4)
        trending = recommender.popular(4)
        pool = list(Product.objects.select_related("category"))
        deals = sorted([p for p in pool if p.discount_percent >= 30],
                       key=lambda p: -p.discount_percent)[:4]

    context = {
        "categories": categories,
        "products": products,
        "selected": selected,
        "query": query,
        "filtering": filtering,
        "recommended": recommended,
        "trending": trending,
        "deals": deals,
        "sort": sort,
    }
    return render(request, "store/home.html", context)


def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related("category"), pk=pk)
    if request.user.is_authenticated:
        Activity.objects.create(user=request.user, product=product, action="view")
    related = recommender.also_bought(product, 4)
    review_list = product.product_reviews.select_related("user")[:10]
    return render(request, "store/product_detail.html",
                  {"product": product, "related": related, "review_list": review_list})


@login_required
@require_POST
def add_review(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        rating = int(request.POST.get("rating", 5))
    except (TypeError, ValueError):
        rating = 5
    rating = max(1, min(5, rating))
    comment = request.POST.get("comment", "").strip()[:500]
    Review.objects.update_or_create(
        user=request.user, product=product, defaults={"rating": rating, "comment": comment}
    )
    messages.success(request, "Thank you! Your review has been posted.")
    return redirect("store:product_detail", pk=product.pk)


# ---------- accounts ----------

def register(request):
    if request.user.is_authenticated:
        return redirect("store:home")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to ShopSmart! Your account has been created.")
        return redirect("store:home")
    return render(request, "store/register.html", {"form": form})


# ---------- cart ----------

@login_required
def cart(request):
    items = list(CartItem.objects.filter(user=request.user).select_related("product", "product__category"))
    total = sum(i.subtotal for i in items)
    return render(request, "store/cart.html", {"items": items, "total": total})


@login_required
@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    qty = max(1, min(read_quantity(request), 20))
    add_item(request.user, product, qty)
    messages.success(request, f"Added {qty} x {product.name} to your cart.")
    return go_back(request)


@login_required
@require_POST
def cart_update(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    qty = read_quantity(request)
    if qty <= 0:
        item.delete()
        messages.info(request, "Item removed from your cart.")
    else:
        item.quantity = min(qty, 50)
        item.save()
        messages.success(request, "Cart updated.")
    return redirect("store:cart")


@login_required
@require_POST
def cart_remove(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    item.delete()
    messages.info(request, "Item removed from your cart.")
    return redirect("store:cart")


# ---------- checkout and orders ----------

@login_required
def checkout(request):
    items = list(CartItem.objects.filter(user=request.user).select_related("product"))
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("store:cart")
    total = sum(i.subtotal for i in items)

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            method = data["payment_method"]
            if method == "UPI":
                payment_label, paid = f"UPI (demo) - {data['upi_id'].strip()}", True
            elif method == "CARD":
                payment_label, paid = f"Card (demo) ending {data['card_number'][-4:]}", True
            elif method == "NET":
                payment_label, paid = f"Net Banking (demo) - {dict(BANKS)[data['bank']]}", True
            else:
                payment_label, paid = "Cash on Delivery", False
            full_address = f"{data['address']}, {data['city']} - {data['pincode']}"
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    full_name=data["full_name"],
                    phone=data["phone"],
                    address=full_address,
                    payment_method=payment_label,
                    paid=paid,
                    total=total,
                )
                for item in items:
                    OrderItem.objects.create(
                        order=order, product=item.product,
                        quantity=item.quantity, price=item.product.price,
                    )
                    item.product.stock = max(0, item.product.stock - item.quantity)
                    item.product.save()
                    Activity.objects.create(user=request.user, product=item.product, action="purchase")
                CartItem.objects.filter(user=request.user).delete()
            messages.success(request, f"Order #{order.pk} placed successfully. Thank you!")
            return redirect("store:order_detail", pk=order.pk)
    else:
        form = CheckoutForm(initial={"full_name": request.user.get_full_name() or request.user.username})

    return render(request, "store/checkout.html", {"form": form, "items": items, "total": total})


@login_required
def orders(request):
    order_list = Order.objects.filter(user=request.user).prefetch_related("items__product")
    return render(request, "store/orders.html", {"orders": order_list})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items__product"), pk=pk, user=request.user)
    index = STATUS_STEPS.index(order.status) if order.status in STATUS_STEPS else 0
    steps = [{"name": s, "done": i <= index} for i, s in enumerate(STATUS_STEPS)]
    return render(request, "store/order_detail.html", {"order": order, "steps": steps})


# ---------- voice shopping ----------

@login_required
def voice_page(request):
    return render(request, "store/voice.html")


@login_required
@require_POST
def voice_add(request):
    text = request.POST.get("text", "").strip()
    added, unsure, missing = [], [], []
    if text:
        for r in voice.parse_order(text, Product.objects.all()):
            if r["product"] is not None and r["score"] >= 0.8:
                add_item(request.user, r["product"], r["qty"])
                added.append(f'{r["qty"]} x {r["product"].name}')
            elif r["product"] is not None and r["score"] >= 0.6:
                unsure.append(r["product"].name)
            else:
                missing.append(r["query"])

    parts = []
    if added:
        parts.append("Added " + ", ".join(added) + " to your cart.")
    if unsure:
        parts.append("Did you mean " + " or ".join(unsure) + "? Please say it again.")
    if missing:
        parts.append("I could not find " + ", ".join(missing) + ".")
    if not parts:
        parts.append("I did not catch that. Please try again.")

    count = sum(CartItem.objects.filter(user=request.user).values_list("quantity", flat=True))
    return JsonResponse({
        "added": added, "unsure": unsure, "missing": missing,
        "message": " ".join(parts), "cart_count": count,
    })


# ---------- chatbot ----------

@require_POST
def chatbot_api(request):
    message = request.POST.get("message", "")
    return JsonResponse(chatbot.reply(message, request.user))
