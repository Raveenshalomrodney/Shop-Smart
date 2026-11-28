"""Sample products and demo activity used by the 'seed' command."""

CATEGORY_EMOJI = {
    "Grocery": "🛒", "Electronics": "📱", "Fashion": "👗", "Home": "🏠",
    "Books": "📚", "Beauty": "💄", "Sports": "🏏",
}

# category: [(name, price, mrp, emoji, voice keywords, description, rating, reviews)]
DATA = {
    "Grocery": [
        ("Basmati Rice 5 kg", 549, 699, "🍚", "rice, chawal, basmati, चावल", "Premium long-grain basmati rice.", 4.5, 1280),
        ("Fresh Milk 1 L", 68, 70, "🥛", "milk, doodh, दूध", "Fresh full-cream milk, delivered cold.", 4.4, 890),
        ("Wheat Atta 5 kg", 240, 299, "🌾", "atta, flour, wheat, आटा", "Stone-ground whole wheat flour.", 4.3, 2150),
        ("Sugar 1 kg", 48, 55, "🧂", "sugar, cheeni, चीनी", "Refined white sugar.", 4.2, 640),
        ("Tea Powder 500 g", 260, 320, "🍵", "tea, chai, चाय", "Strong Assam tea leaves.", 4.6, 1720),
        ("Toor Dal 1 kg", 165, 210, "🫘", "dal, daal, toor, दाल", "Protein-rich split pigeon peas.", 4.3, 980),
        ("Cooking Oil 1 L", 155, 190, "🛢️", "oil, tel, तेल", "Refined sunflower cooking oil.", 4.2, 760),
        ("Biscuits Family Pack", 60, 75, "🍪", "biscuit, biscuits, cookies, बिस्किट", "Crunchy tea-time biscuits.", 4.1, 1330),
        ("Corn Flakes 450 g", 190, 250, "🥣", "cornflakes, cereal, breakfast", "Crispy breakfast cereal with added vitamins.", 4.3, 540),
        ("Orange Juice 1 L", 99, 120, "🧃", "juice, orange juice, ras", "Refreshing orange juice, no added sugar.", 4.0, 310),
    ],
    "Electronics": [
        ("Wireless Headphones", 1999, 2999, "🎧", "headphones, headphone, earphones, headset", "Bluetooth over-ear headphones with deep bass.", 4.4, 3420),
        ("Smart Watch", 2499, 3999, "⌚", "watch, smartwatch", "Fitness tracking smart watch with heart-rate monitor.", 4.2, 2780),
        ("Power Bank 10000 mAh", 1199, 1799, "🔋", "power bank, powerbank", "Fast-charging portable power bank.", 4.3, 1890),
        ("Bluetooth Speaker", 1499, 2499, "🔊", "speaker, speakers", "Portable waterproof Bluetooth speaker.", 4.4, 2010),
        ("Wireless Mouse", 499, 799, "🖱️", "mouse", "Silent-click wireless mouse with USB receiver.", 4.3, 4100),
        ("Laptop Backpack", 999, 1599, "🎒", "backpack, laptop bag", "Water-resistant backpack with laptop compartment.", 4.4, 2650),
        ("USB-C Cable 1 m", 249, 399, "🔌", "cable, usb, wire", "Fast-charging braided USB-C cable.", 4.1, 5300),
        ("Smartphone 128 GB", 15999, 19999, "📱", "phone, mobile, smartphone", "6.5 inch display, 50 MP camera, 5000 mAh battery.", 4.3, 7600),
    ],
    "Fashion": [
        ("Cotton T-Shirt", 499, 899, "👕", "tshirt, t-shirt, shirt", "Soft 100 percent cotton t-shirt.", 4.2, 2240),
        ("Running Shoes", 1799, 2999, "👟", "shoes, sneakers, shoe", "Lightweight, comfortable running shoes.", 4.3, 3180),
        ("Denim Jacket", 1999, 3499, "🧥", "jacket, denim", "Classic blue denim jacket.", 4.1, 920),
        ("Sports Cap", 249, 399, "🧢", "cap, hat", "Adjustable breathable sports cap.", 4.0, 1150),
        ("Sunglasses", 599, 999, "🕶️", "sunglasses, goggles, shades", "UV-protected stylish sunglasses.", 4.2, 1480),
        ("Handbag", 1299, 2199, "👜", "handbag, purse", "Spacious faux-leather handbag.", 4.4, 870),
    ],
    "Home": [
        ("Table Lamp", 899, 1299, "💡", "lamp, light", "Modern LED table lamp.", 4.3, 1020),
        ("Steel Water Bottle", 349, 499, "🍶", "bottle, water bottle", "1 litre insulated steel bottle.", 4.5, 3890),
        ("Electric Kettle", 799, 1199, "☕", "kettle", "1.5 litre electric kettle with auto shut-off.", 4.3, 2470),
        ("Bedsheet Set", 1099, 1799, "🛏️", "bedsheet, bedsheets, bed sheet", "Soft double-bed cotton bedsheet set.", 4.2, 1360),
        ("Wall Clock", 399, 699, "🕰️", "clock, wall clock", "Silent sweep wall clock with a modern design.", 4.1, 640),
        ("Cushion Covers Set", 299, 499, "🛋️", "cushion, cushions, cover", "Set of 5 soft printed cushion covers.", 4.0, 780),
        ("Non-stick Pan", 649, 999, "🍳", "pan, frying pan, tawa", "Induction-friendly non-stick frying pan.", 4.3, 1910),
    ],
    "Books": [
        ("Python Programming Basics", 399, 550, "📘", "python book, python, programming", "Beginner-friendly guide to Python with exercises.", 4.5, 1450),
        ("Engineering Mathematics", 599, 799, "📐", "maths, math book, mathematics", "Complete engineering mathematics for students.", 4.2, 830),
        ("The Alchemist", 299, 399, "📕", "alchemist, novel", "A classic novel about following your dreams.", 4.6, 5200),
        ("Atomic Habits", 449, 699, "📗", "habits, atomic habits", "Build good habits and break bad ones.", 4.7, 8900),
        ("Wings of Fire", 249, 350, "📙", "wings of fire, kalam", "The autobiography of Dr. A. P. J. Abdul Kalam.", 4.7, 6100),
        ("Rich Dad Poor Dad", 299, 450, "📓", "rich dad, finance book", "Lessons on money and investing.", 4.5, 7300),
    ],
    "Beauty": [
        ("Face Wash 100 ml", 150, 220, "🧴", "face wash, facewash", "Gentle daily face wash for all skin types.", 4.2, 2100),
        ("Moisturiser 200 ml", 299, 450, "🧴", "moisturiser, moisturizer, cream, lotion", "Non-greasy 24-hour moisturiser.", 4.3, 1560),
        ("Shampoo 340 ml", 250, 350, "🧼", "shampoo", "Anti-dandruff shampoo for smooth hair.", 4.1, 2890),
        ("Perfume 100 ml", 799, 1299, "🌸", "perfume, scent, fragrance", "Long-lasting floral fragrance.", 4.2, 1170),
        ("Lip Balm", 99, 149, "💄", "lip balm, lipbalm", "Nourishing lip balm with SPF 15.", 4.0, 960),
        ("Sunscreen SPF 50", 349, 499, "☀️", "sunscreen, sun cream", "Lightweight sunscreen with broad protection.", 4.3, 1340),
    ],
    "Sports": [
        ("Yoga Mat", 599, 999, "🧘", "yoga mat, mat", "6 mm anti-slip yoga mat.", 4.4, 2230),
        ("Cricket Bat", 1499, 2299, "🏏", "cricket bat, bat", "Kashmir willow bat for tennis ball cricket.", 4.2, 760),
        ("Football", 599, 899, "⚽", "football, ball", "Size 5 football with durable stitching.", 4.3, 1090),
        ("Badminton Racket Set", 899, 1399, "🏸", "badminton, racket, racquet", "Set of 2 rackets with shuttlecocks and bag.", 4.2, 1640),
        ("Dumbbell Set 10 kg", 1299, 1999, "🏋️", "dumbbell, dumbbells, weights", "Adjustable dumbbell set for home workouts.", 4.4, 1210),
        ("Skipping Rope", 149, 249, "🏃", "skipping rope, rope", "Speed skipping rope with adjustable length.", 4.1, 1870),
    ],
}

# Demo customers and what they did (so the recommender has data to learn from)
PATTERNS = {
    "rahul": [("Basmati Rice 5 kg", "purchase"), ("Fresh Milk 1 L", "purchase"),
              ("Wheat Atta 5 kg", "purchase"), ("Tea Powder 500 g", "cart"), ("Corn Flakes 450 g", "view")],
    "priya": [("Wireless Headphones", "purchase"), ("Smart Watch", "purchase"),
              ("Power Bank 10000 mAh", "cart"), ("Bluetooth Speaker", "view"), ("USB-C Cable 1 m", "cart")],
    "amit": [("Basmati Rice 5 kg", "purchase"), ("Toor Dal 1 kg", "purchase"),
             ("Cooking Oil 1 L", "purchase"), ("Fresh Milk 1 L", "cart"), ("Non-stick Pan", "view")],
    "sneha": [("Cotton T-Shirt", "purchase"), ("Running Shoes", "purchase"),
              ("Denim Jacket", "cart"), ("Sports Cap", "view"), ("Sunglasses", "cart")],
    "kiran": [("Table Lamp", "purchase"), ("Steel Water Bottle", "purchase"),
              ("Electric Kettle", "cart"), ("Tea Powder 500 g", "purchase")],
    "neha": [("Atomic Habits", "purchase"), ("Python Programming Basics", "purchase"),
             ("Laptop Backpack", "cart"), ("Wireless Mouse", "purchase")],
    "vikram": [("Yoga Mat", "purchase"), ("Dumbbell Set 10 kg", "purchase"),
               ("Steel Water Bottle", "cart"), ("Running Shoes", "purchase")],
    "customer": [("Basmati Rice 5 kg", "view"), ("Fresh Milk 1 L", "cart"),
                 ("Wireless Headphones", "view")],
}


# (username, product, rating, comment)
REVIEWS = [
    ("rahul", "Basmati Rice 5 kg", 5, "Long grains and great aroma. Cooks perfectly every time."),
    ("amit", "Basmati Rice 5 kg", 4, "Good quality for the price. Packaging was neat."),
    ("rahul", "Tea Powder 500 g", 5, "Strong, fresh flavour. My morning favourite."),
    ("priya", "Wireless Headphones", 5, "Deep bass and the battery easily lasts two days."),
    ("neha", "Wireless Headphones", 4, "Comfortable for long use. Sound is clear."),
    ("priya", "Smart Watch", 4, "Accurate step counter and a bright display."),
    ("sneha", "Running Shoes", 5, "Very light and comfortable. Perfect fit."),
    ("sneha", "Cotton T-Shirt", 4, "Soft fabric and good stitching."),
    ("kiran", "Steel Water Bottle", 5, "Keeps water cold all day. No leaks."),
    ("kiran", "Table Lamp", 4, "Warm light and looks great on my desk."),
    ("neha", "Atomic Habits", 5, "Practical and easy to read. Highly recommended."),
    ("neha", "Python Programming Basics", 5, "Clear examples. Great for beginners."),
    ("vikram", "Yoga Mat", 4, "Good grip and the right thickness."),
    ("vikram", "Dumbbell Set 10 kg", 5, "Solid build and easy to adjust."),
]
