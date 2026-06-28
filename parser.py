import re

# ==========================
# CATEGORY KEYWORDS
# ==========================

CATEGORY_KEYWORDS = {
    "travel": [
        "ola", "uber", "metro", "bus", "train", "taxi", "rapido", "flight"
    ],

    "food": [
        "swiggy", "zomato", "pizza", "burger", "chai", "coffee",
        "dinner", "lunch", "breakfast", "restaurant", "cafe"
    ],

    "groceries": [
        "blinkit", "zepto", "instamart", "dmart", "grocery", "groceries"
    ],

    "clothes": [
        "myntra", "shirt", "jeans", "dress", "pant", "clothes", "tshirt"
    ],

    "rent": [
        "rent", "house rent", "pg"
    ],

    "bills": [
        "electricity", "wifi", "internet", "gas", "mobile", "recharge", "bill"
    ],

    "luxuries": [
        "movie", "netflix", "gym", "spotify", "amazon prime"
    ],

    "investments": [
        "sip", "stocks", "stock", "mutual fund", "etf", "investment"
    ],

    "health": [
        "doctor", "medicine", "hospital", "pharmacy", "clinic"
    ],

    "education": [
        "course", "book", "udemy", "coursera", "training"
    ]
}

# ==========================
# INCOME KEYWORDS
# ==========================

INCOME_KEYWORDS = [
    "salary",
    "credited",
    "received",
    "refund",
    "cashback",
    "income",
    "bonus",
    "got"
]


# ==========================
# EXTRACT AMOUNT
# ==========================

def extract_amount(message):
    pattern = r'₹?\s*(\d+(?:,\d+)?(?:\.\d+)?)([kKlL]?)'

    match = re.search(pattern, message)

    if not match:
        return None

    number = match.group(1)
    suffix = match.group(2).lower()

    number = float(number.replace(",", ""))

    if suffix == "k":
        number *= 1000

    elif suffix == "l":
        number *= 100000

    return number


# ==========================
# DETECT CATEGORY
# ==========================

def detect_category(message):
    message = message.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():

        for keyword in keywords:

            if keyword in message:
                return category

    return "other"


# ==========================
# DETECT TYPE
# ==========================

def detect_type(message):
    message = message.lower()

    for keyword in INCOME_KEYWORDS:

        if keyword in message:
            return "income"

    return "expense"


# ==========================
# CLEAN NOTE
# ==========================

def clean_note(message):
    note = message.lower()

    # Remove currency symbols
    note = re.sub(r'₹|rs\.?|inr', '', note, flags=re.IGNORECASE)

    # Remove amount
    note = re.sub(r'\d+(?:,\d+)?(?:\.\d+)?[kKlL]?', '', note)

    # Remove filler words
    fillers = [
        "spent",
        "on",
        "for",
        "got",
        "received",
        "credited",
        "salary",
        "paid",
        "pay",
        "to"
    ]

    words = note.split()

    words = [word for word in words if word not in fillers]

    return " ".join(words).strip()


# ==========================
# MAIN PARSER
# ==========================

def parse_message(message):

    return {
        "amount": extract_amount(message),
        "category": detect_category(message),
        "note": clean_note(message),
        "type": detect_type(message)
    }


# ==========================
# TESTING
# ==========================

if __name__ == "__main__":

    tests = [
        "Spent 500 on ola",
        "Swiggy 420 dinner",
        "1.5k myntra shirt",
        "2l salary",
        "Received cashback ₹200",
        "Electricity bill 1200",
        "Doctor consultation 900",
        "Paid rent 15000",
        "Bought stocks 5000",
        "Blinkit groceries 850"
    ]

    for test in tests:
        print("=" * 60)
        print(test)
        print(parse_message(test))