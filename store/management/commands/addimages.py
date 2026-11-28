import os

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import Product

FOLDER = os.path.join(settings.BASE_DIR, "store", "static", "store", "products")
EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


class Command(BaseCommand):
    help = "Links product photos from store/static/store/products/ to products by file name"

    def add_arguments(self, parser):
        parser.add_argument("--list", action="store_true",
                            help="Show the file name each product expects")

    def handle(self, *args, **options):
        if options["list"]:
            self.stdout.write("Name your photo files like this (any of .jpg .jpeg .png .webp):")
            for product in Product.objects.order_by("category__name", "name"):
                self.stdout.write(f"  {slugify(product.name)}.jpg   ->   {product.name}")
            return

        if not os.path.isdir(FOLDER):
            self.stdout.write(f"Folder not found: {FOLDER}")
            return

        files = {}
        for name in os.listdir(FOLDER):
            base, ext = os.path.splitext(name)
            if ext.lower() in EXTENSIONS:
                files[slugify(base)] = name

        linked = 0
        for product in Product.objects.all():
            key = slugify(product.name)
            if key in files:
                product.image_url = "/static/store/products/" + files[key]
                product.save()
                linked += 1
        self.stdout.write(self.style.SUCCESS(f"Linked {linked} product photos."))
