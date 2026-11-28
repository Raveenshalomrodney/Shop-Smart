from django.conf import settings
from django.db import models

STATUS_STEPS = ["Placed", "Packed", "Shipped", "Out for delivery", "Delivered"]


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    emoji = models.CharField(max_length=8, default="🛍️")

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    mrp = models.DecimalField(max_digits=8, decimal_places=2, default=0, help_text="Original price (for discount display)")
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)
    reviews = models.PositiveIntegerField(default=0)
    stock = models.PositiveIntegerField(default=10)
    emoji = models.CharField(max_length=8, default="🛍️")
    image_url = models.CharField(
        max_length=300, blank=True,
        help_text="Optional photo: a web link (https://...) or a file path like /static/store/products/rice.jpg. If empty, the emoji is shown.",
    )
    voice_keywords = models.CharField(
        max_length=300,
        blank=True,
        help_text="Comma-separated names used by voice search and chatbot, e.g. milk, doodh",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def discount_percent(self):
        if self.mrp and self.mrp > self.price:
            return int(round((self.mrp - self.price) / self.mrp * 100))
        return 0

    @property
    def stars(self):
        full = max(0, min(5, int(round(float(self.rating)))))
        return "★" * full + "☆" * (5 - full)

    def __str__(self):
        return self.name


class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart_items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("user", "product")

    @property
    def subtotal(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.user} - {self.product} x {self.quantity}"


class Order(models.Model):
    STATUS_CHOICES = [(s, s) for s in STATUS_STEPS]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    payment_method = models.CharField(max_length=50)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="Placed")
    paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.product} x {self.quantity}"


class Activity(models.Model):
    ACTIONS = [("view", "View"), ("cart", "Add to cart"), ("purchase", "Purchase")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    action = models.CharField(max_length=10, choices=ACTIONS)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "activities"

    def __str__(self):
        return f"{self.user} {self.action} {self.product}"


class Review(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="product_reviews")
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "product")
        ordering = ["-created_at"]

    @property
    def stars(self):
        full = max(0, min(5, int(self.rating)))
        return "★" * full + "☆" * (5 - full)

    def __str__(self):
        return f"{self.user} reviewed {self.product}"
