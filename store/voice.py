"""Voice command parser: turns text like 'add 2 rice and 1 milk' into products + quantities.

The browser converts speech to text (Web Speech API). This module then:
1. splits the sentence into one phrase per item (and / aur / commas),
2. extracts the quantity ("2", "two", "do"),
3. removes filler words ("please", "add", "to my cart"),
4. fuzzy-matches the remaining words with product names and voice keywords.
"""
import re
from difflib import SequenceMatcher

SEPARATORS = {"and", "aur", "और", "&", "plus", "then", "phir", ","}

FILLER = {
    "please", "add", "put", "give", "me", "i", "want", "need", "to", "my", "cart",
    "in", "the", "a", "an", "of", "some", "also", "buy", "get",
    "mujhe", "chahiye", "chahie", "dena", "daalo", "daal", "kijiye", "karo",
    "मुझे", "चाहिए", "कार्ट", "में", "डालो", "दो",
}

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "ek": 1, "do": 2, "teen": 3, "char": 4, "paanch": 5, "panch": 5,
    "chhe": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10,
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5,
    "छह": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10,
}

UNITS = {
    "kg", "kilo", "kilos", "kilogram", "kilograms", "g", "gram", "grams",
    "litre", "litres", "liter", "liters", "l", "packet", "packets", "pack", "packs",
    "dozen", "piece", "pieces", "किलो", "लीटर", "पैकेट",
}


def _clean(token):
    return token.strip(".,!?;:'\"()")


def split_phrases(text):
    """Split a spoken sentence into a list of token-lists, one per item."""
    text = text.lower().replace(",", " , ")
    phrases, current = [], []
    for raw in text.split():
        token = _clean(raw) if raw != "," else ","
        if token == "":
            continue
        if token in SEPARATORS:
            if current:
                phrases.append(current)
            current = []
        else:
            current.append(token)
    if current:
        phrases.append(current)
    return phrases


def extract_quantity_and_name(tokens):
    qty = 1
    name_tokens = []
    for tok in tokens:
        m = re.match(r"^(\d+(?:\.\d+)?)([a-z]*)$", tok)
        if m:
            qty = max(1, int(float(m.group(1))))
        elif tok in NUMBER_WORDS:
            qty = NUMBER_WORDS[tok]
        elif tok in UNITS or tok in FILLER:
            continue
        else:
            name_tokens.append(tok)
    return qty, " ".join(name_tokens)


def _candidates(product):
    names = [product.name.lower()]
    for k in (product.voice_keywords or "").split(","):
        k = k.strip().lower()
        if k:
            names.append(k)
    return names


def best_match(query, products):
    """Return (product, score) with score between 0 and 1."""
    best, best_score = None, 0.0
    q_words = set(query.split())
    if not q_words:
        return None, 0.0
    for product in products:
        for cand in _candidates(product):
            c_words = set(cand.split())
            score = SequenceMatcher(None, query, cand).ratio()
            if q_words <= c_words:        # every spoken word appears in the name
                score = max(score, 0.9)
            elif c_words <= q_words:      # the whole keyword appears in what was said
                score = max(score, 0.85)
            if score > best_score:
                best, best_score = product, score
    return best, best_score


def parse_order(text, products):
    """Main function: returns a list of {qty, query, product, score}."""
    products = list(products)
    results = []
    for tokens in split_phrases(text):
        qty, name = extract_quantity_and_name(tokens)
        if not name:
            continue
        product, score = best_match(name, products)
        results.append({"qty": qty, "query": name, "product": product, "score": score})
    return results
