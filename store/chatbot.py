"""Rule-based chatbot: detects the customer's intent from keywords and answers
using live data from the database (orders, cart, products)."""
from django.urls import reverse
from django.utils import timezone

from . import recommender
from .models import CartItem, Order, Product

STOPWORDS = {
    "the", "you", "have", "has", "any", "for", "and", "can", "show", "find", "get", "buy",
    "want", "need", "looking", "look", "price", "cost", "how", "much", "what", "which",
    "who", "does", "this", "that", "with", "about", "tell", "please", "there", "are", "is",
    "do", "hi", "hello", "hey", "some", "your", "our", "i", "me", "my", "a", "an", "of",
    "to", "in", "on", "it", "available", "stock", "sell", "selling",
}


def _words(text):
    return [w.strip(".,!?;:'\"()") for w in text.lower().split()]


def detect_intent(text):
    words = set(_words(text))
    words.discard("")
    if not words:
        return "empty"
    if words & {"thanks", "thank", "thankyou", "dhanyavad", "shukriya"}:
        return "thanks"
    if words & {"bye", "goodbye"}:
        return "bye"
    if "track" in words or "status" in words or (
        "order" in words and words & {"where", "my", "latest", "last", "orders"}
    ) or "orders" in words:
        return "order_status"
    if words & {"cart", "basket"}:
        return "cart"
    if words & {"recommend", "recommendation", "recommendations", "suggest", "suggestion",
                "suggestions", "trending", "popular"}:
        return "recommend"
    if words & {"payment", "pay", "upi", "cod", "card", "cash"}:
        return "payment"
    if words & {"return", "returns", "refund", "replace", "replacement", "cancel"}:
        return "returns"
    if words & {"delivery", "shipping", "deliver", "ship"}:
        return "delivery"
    if words & {"contact", "support", "phone", "email", "complaint"}:
        return "contact"
    if words & {"offer", "offers", "discount", "coupon", "sale"}:
        return "offers"
    if words & {"voice", "mic", "microphone", "speak"}:
        return "voice"
    if words & {"hi", "hello", "hey", "hii", "namaste", "hola"} and len(words) <= 3:
        return "greeting"
    if "help" in words and len(words) <= 3:
        return "help"
    return "product"


def _product_payload(products):
    return [
        {
            "name": p.name,
            "price": int(p.price),
            "emoji": p.emoji,
            "url": reverse("store:product_detail", args=[p.pk]),
        }
        for p in products
    ]


def _answer(text, products=None):
    return {"reply": text, "products": _product_payload(products or [])}


def _product_words(product):
    words = set(_words(product.name))
    for keyword in (product.voice_keywords or "").split(","):
        words.update(_words(keyword))
    return words


def reply(message, user):
    intent = detect_intent(message)

    if intent == "empty":
        return _answer("Please type your question and I will help you.")
    if intent == "thanks":
        return _answer("You're welcome! Happy shopping at ShopSmart.")
    if intent == "bye":
        return _answer("Goodbye! Come back soon.")
    if intent == "greeting":
        return _answer("Hello! I can track your order, show your cart, suggest products, "
                       "and answer questions about payment, delivery and returns. What do you need?")
    if intent == "help":
        return _answer("Try asking: 'Where is my order?', 'What is in my cart?', "
                       "'Suggest something', 'Price of rice', or 'Payment options'.")

    if intent == "order_status":
        if not user.is_authenticated:
            return _answer("Please log in first, then I can check your latest order.")
        order = Order.objects.filter(user=user).first()
        if order is None:
            return _answer("You have not placed any orders yet.")
        placed = timezone.localtime(order.created_at).strftime("%d %b %Y")
        return _answer(
            f"Your latest order #{order.pk} is '{order.status}'. "
            f"Total: Rs {int(order.total)}, placed on {placed}. "
            f"Open the Orders page to see all details."
        )

    if intent == "cart":
        if not user.is_authenticated:
            return _answer("Please log in to see your cart.")
        items = list(CartItem.objects.filter(user=user).select_related("product"))
        if not items:
            return _answer("Your cart is empty. Tell me what you are looking for!")
        summary = ", ".join(f"{i.product.name} x{i.quantity}" for i in items)
        total = sum(i.subtotal for i in items)
        return _answer(f"Your cart has: {summary}. Total: Rs {int(total)}. "
                       f"Open the Cart page to check out.")

    if intent == "recommend":
        if user.is_authenticated:
            products = recommender.recommend_for_user(user, 4)
            return _answer("Based on your activity, you may like these:", products)
        return _answer("These products are popular right now:", recommender.popular(4))

    if intent == "payment":
        return _answer("You can pay by Cash on Delivery, UPI, Credit/Debit Card or Net Banking "
                       "(demo payments in this project). Choose your method on the checkout page.")
    if intent == "returns":
        return _answer("You can return or replace a product within 7 days of delivery. "
                       "Contact support with your order number.")
    if intent == "delivery":
        return _answer("Orders are delivered within 3 to 5 working days. "
                       "You can follow the progress on the Orders page.")
    if intent == "contact":
        return _answer("Customer support: support@shopsmart.example, available 9 AM to 6 PM, Monday to Saturday.")
    if intent == "offers":
        return _answer("Check the Trending section on the home page for popular deals. "
                       "Free delivery on all orders in this demo!")
    if intent == "voice":
        return _answer("Open 'Voice Shop' in the menu, tap the big mic and say, for example, "
                       "'add 2 rice and 1 milk'. It works in English and Hindi, and Elderly mode "
                       "makes everything larger.")

    # Product search
    tokens = [w for w in _words(message) if len(w) > 2 and w not in STOPWORDS]
    found = []
    if tokens:
        for product in Product.objects.select_related("category"):
            pwords = _product_words(product)
            if any(t in pwords or t.rstrip("s") in pwords for t in tokens):
                found.append(product)
    found = found[:4]

    if len(found) == 1:
        p = found[0]
        stock_text = "It is in stock." if p.stock > 0 else "Sorry, it is out of stock right now."
        return _answer(f"{p.name} costs Rs {int(p.price)}. {stock_text}", found)
    if found:
        return _answer("I found these products for you:", found)

    return _answer("Sorry, I did not understand that. You can ask about your order, your cart, "
                   "product prices, recommendations, payment, delivery or returns.")
