import os
import uuid
from decimal import Decimal, ROUND_HALF_UP

from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)
app.secret_key = "dev-only-not-secret"

PASSWORD = "secret_sauce"
USERS = {"standard_user": "ok", "locked_out_user": "locked"}
TAX_RATE = Decimal("0.08")

PRODUCTS = [
    {"slug": "sauce-labs-backpack", "name": "Sauce Labs Backpack", "price": 29.99},
    {"slug": "sauce-labs-bike-light", "name": "Sauce Labs Bike Light", "price": 9.99},
    {"slug": "sauce-labs-bolt-t-shirt", "name": "Sauce Labs Bolt T-Shirt", "price": 15.99},
    {"slug": "sauce-labs-fleece-jacket", "name": "Sauce Labs Fleece Jacket", "price": 49.99},
    {"slug": "sauce-labs-onesie", "name": "Sauce Labs Onesie", "price": 7.99},
    {"slug": "test.allthethings()-t-shirt-(red)", "name": "Test.allTheThings() T-Shirt (Red)", "price": 15.99},
]
PRODUCTS_BY_SLUG = {p["slug"]: p for p in PRODUCTS}

# One cart per login session (not per username), so parallel tests
# that all log in as standard_user never share a cart.
CARTS: dict[str, list[str]] = {}


def logged_in() -> bool:
    return "sid" in session


def current_cart() -> list[str]:
    if not logged_in():
        return []
    return CARTS.setdefault(session["sid"], [])


def cart_items() -> list[dict]:
    return [PRODUCTS_BY_SLUG[slug] for slug in current_cart()]


def money(value: Decimal) -> str:
    return f"{value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}"


@app.context_processor
def inject_cart_count():
    # Makes {{ cart_count }} available in every template.
    return {"cart_count": len(current_cart())}


# ---------- Login / logout ----------

@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if not username:
            error = "Epic sadface: Username is required"
        elif not password:
            error = "Epic sadface: Password is required"
        elif username not in USERS or password != PASSWORD:
            error = "Epic sadface: Username and password do not match any user in this service"
        elif USERS[username] == "locked":
            error = "Epic sadface: Sorry, this user has been locked out."
        else:
            session.clear()
            session["sid"] = uuid.uuid4().hex
            CARTS[session["sid"]] = []
            return redirect("/inventory.html")
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    CARTS.pop(session.get("sid"), None)
    session.clear()
    return redirect("/")


# ---------- Products and cart ----------

@app.route("/inventory.html")
def inventory():
    if not logged_in():
        return redirect("/")
    return render_template("inventory.html", products=PRODUCTS, cart=current_cart())


@app.post("/cart/add/<slug>")
def add_to_cart(slug):
    cart = current_cart()
    if logged_in() and slug in PRODUCTS_BY_SLUG and slug not in cart:
        cart.append(slug)
    return redirect(request.referrer or "/inventory.html")


@app.post("/cart/remove/<slug>")
def remove_from_cart(slug):
    cart = current_cart()
    if slug in cart:
        cart.copy().remove(slug)
    return redirect(request.referrer or "/inventory.html")


@app.route("/cart.html")
def cart_page():
    if not logged_in():
        return redirect("/")
    return render_template("cart.html", items=cart_items())


# ---------- Checkout ----------

@app.route("/checkout-step-one.html", methods=["GET", "POST"])
def checkout_info():
    if not logged_in():
        return redirect("/")
    error = None
    if request.method == "POST":
        if not request.form.get("firstName"):
            error = "Error: First Name is required"
        elif not request.form.get("lastName"):
            error = "Error: Last Name is required"
        elif not request.form.get("postalCode"):
            error = "Error: Postal Code is required"
        else:
            return redirect("/checkout-step-two.html")
    return render_template("checkout_info.html", error=error, form=request.form)


@app.route("/checkout-step-two.html")
def checkout_overview():
    if not logged_in():
        return redirect("/")
    items = cart_items()
    subtotal = sum((Decimal(str(p["price"])) for p in items), Decimal("0"))
    tax = subtotal * TAX_RATE
    # Total is built from the rounded figures, so the three lines on screen always add up.
    return render_template(
        "checkout_overview.html",
        items=items,
        subtotal=money(subtotal),
        tax=money(tax),
        total=money(Decimal(money(subtotal)) + Decimal(money(tax))),
    )


@app.post("/checkout/finish")
def checkout_finish():
    current_cart().clear()
    return redirect("/checkout-complete.html")


@app.route("/checkout-complete.html")
def checkout_complete():
    if not logged_in():
        return redirect("/")
    return render_template("checkout_complete.html")


if __name__ == "__main__":
    # Debug mode (auto-reload on save) only on your PC; off when Playwright or CI starts the app.
    app.run(port=5000, debug=os.environ.get("APP_DEBUG", "1") == "1")
