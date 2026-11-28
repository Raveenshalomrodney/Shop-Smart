from django.contrib import admin

from .models import Activity, CartItem, Category, Order, OrderItem, Product, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "emoji")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "mrp", "rating", "stock")
    list_filter = ("category",)
    search_fields = ("name", "voice_keywords")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "status", "paid", "created_at")
    list_editable = ("status",)
    list_filter = ("status",)
    inlines = [OrderItemInline]


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "action", "created_at")
    list_filter = ("action",)


admin.site.register(CartItem)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "created_at")
    list_filter = ("rating",)
