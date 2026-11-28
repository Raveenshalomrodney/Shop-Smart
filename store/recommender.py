"""Recommendation engine (plain Python, no extra libraries).

Two techniques are combined:
1. Collaborative filtering  - find other users who interacted with the same products
   as this user, and recommend what those users liked.
2. Content-based filtering  - recommend products from the same categories the user
   has shown interest in.
Activity is weighted: view = 1, add to cart = 3, purchase = 5.
"""
from collections import Counter

from .models import Activity, Product

WEIGHTS = {"view": 1, "cart": 3, "purchase": 5}


def _weight(action):
    return WEIGHTS.get(action, 1)


def _products_in_order(ids, n):
    """Return Product objects for the given ids, keeping the order of ids."""
    ids = list(ids)[:n]
    found = {p.id: p for p in Product.objects.filter(id__in=ids).select_related("category")}
    return [found[i] for i in ids if i in found]


def _fill(result, n, exclude_ids):
    """If fewer than n products, top up with popular/newest products."""
    if len(result) >= n:
        return result[:n]
    have = {p.id for p in result} | set(exclude_ids)
    extra = (
        Product.objects.exclude(id__in=have)
        .select_related("category")
        .order_by("-created_at")[: n - len(result)]
    )
    return result + list(extra)


def popular(n=4):
    """Most popular products overall, based on all users' activity."""
    scores = Counter()
    for product_id, action in Activity.objects.values_list("product_id", "action"):
        scores[product_id] += _weight(action)
    ids = [product_id for product_id, _ in scores.most_common(n)]
    return _fill(_products_in_order(ids, n), n, [])


def recommend_for_user(user, n=4):
    """Personalised 'Recommended for you' list."""
    mine = Counter()
    purchased = set()
    for product_id, action in Activity.objects.filter(user=user).values_list("product_id", "action"):
        mine[product_id] += _weight(action)
        if action == "purchase":
            purchased.add(product_id)

    if not mine:
        return popular(n)

    seen = set(mine)
    scores = Counter()

    # 1. Collaborative filtering: what did similar users interact with?
    similar_users = set(
        Activity.objects.filter(product_id__in=seen)
        .exclude(user=user)
        .values_list("user_id", flat=True)
    )
    if similar_users:
        rows = (
            Activity.objects.filter(user_id__in=similar_users)
            .exclude(product_id__in=seen)
            .values_list("product_id", "action")
        )
        for product_id, action in rows:
            scores[product_id] += _weight(action)

    # 2. Content-based: products from categories this user likes
    category_interest = Counter()
    for product in Product.objects.filter(id__in=seen):
        category_interest[product.category_id] += mine[product.id]
    for product in Product.objects.exclude(id__in=purchased):
        if product.category_id in category_interest:
            scores[product.id] += 1

    ids = [pid for pid, _ in scores.most_common() if pid not in purchased]
    return _fill(_products_in_order(ids, n), n, purchased)


def also_bought(product, n=4):
    """'Customers who bought this also bought...' for a product page."""
    users = set(
        Activity.objects.filter(product=product, action__in=["cart", "purchase"])
        .values_list("user_id", flat=True)
    )
    scores = Counter()
    if users:
        rows = (
            Activity.objects.filter(user_id__in=users)
            .exclude(product=product)
            .values_list("product_id", "action")
        )
        for product_id, action in rows:
            scores[product_id] += _weight(action)
    ids = [pid for pid, _ in scores.most_common(n)]
    result = _products_in_order(ids, n)

    if len(result) < n:  # top up with products from the same category
        have = {p.id for p in result} | {product.id}
        extra = (
            Product.objects.filter(category=product.category)
            .exclude(id__in=have)
            .select_related("category")[: n - len(result)]
        )
        result += list(extra)
    return result
