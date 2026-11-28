from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import Activity, Category, Order, OrderItem, Product, Review
from store.sample_data import CATEGORY_EMOJI, DATA, PATTERNS, REVIEWS


class Command(BaseCommand):
    help = "Adds sample products, demo users and demo activity"

    def handle(self, *args, **options):
        # Products
        for cat_name, items in DATA.items():
            category, _ = Category.objects.get_or_create(
                name=cat_name,
                defaults={"slug": slugify(cat_name), "emoji": CATEGORY_EMOJI.get(cat_name, "🛍️")},
            )
            for name, price, mrp, emoji, keywords, description, rating, reviews in items:
                Product.objects.get_or_create(
                    name=name,
                    defaults={
                        "category": category,
                        "price": price,
                        "mrp": mrp,
                        "rating": rating,
                        "reviews": reviews,
                        "emoji": emoji,
                        "voice_keywords": keywords,
                        "description": description,
                        "stock": 25,
                    },
                )
        products = {p.name: p for p in Product.objects.all()}

        # Admin account
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")

        # Demo customers with activity (used by the recommendation system)
        for username, actions in PATTERNS.items():
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password("customer123" if username == "customer" else "demo12345")
                user.save()
                for product_name, action in actions:
                    Activity.objects.create(user=user, product=products[product_name], action=action)

        # Sample customer reviews (social proof on product pages)
        for username, product_name, rating, comment in REVIEWS:
            Review.objects.get_or_create(
                user=User.objects.get(username=username),
                product=products[product_name],
                defaults={"rating": rating, "comment": comment},
            )

        # One past order for the demo customer (so the chatbot can report order status)
        customer = User.objects.get(username="customer")
        if not Order.objects.filter(user=customer).exists():
            order = Order.objects.create(
                user=customer, full_name="Demo Customer", phone="9876543210",
                address="12 Hazratganj, Lucknow", payment_method="Cash on Delivery",
                total=0, status="Shipped", paid=False,
            )
            total = 0
            for product_name, qty in [("Toor Dal 1 kg", 1), ("Sugar 1 kg", 2)]:
                p = products[product_name]
                OrderItem.objects.create(order=order, product=p, quantity=qty, price=p.price)
                total += p.price * qty
            order.total = total
            order.save()

        self.stdout.write(self.style.SUCCESS("Sample data added."))
        self.stdout.write("Admin login    : admin / admin123")
        self.stdout.write("Customer login : customer / customer123")
