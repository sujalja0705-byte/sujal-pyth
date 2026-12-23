
from fastapi import FastAPI

from data import products, cart
from store import (
    clean_id,
    line_total,
    coupon_percent,
    delivery_charge,
    cart_subtotal,
    cart_items
)

app = FastAPI(title="PyKart API")


@app.get("/")
def home():
    return {
        "message": "PyKart API is running. Open /docs to see every page."
    }


# Ticket 1: Welcome message
@app.get("/welcome")
def welcome(name: str = "Guest"):
    formatted_name = " ".join(name.strip().split()).title()
    return {
        "message": f"Welcome to PyKart, {formatted_name}!"
    }


# Ticket 2: Lowercase product IDs
@app.get("/products/{product_id}")
def get_product(product_id: str):
    product_id = product_id.strip().upper()

    if product_id in products:
        return products[product_id]

    return {"error": "Product not found"}


# Ticket 3: Price with GST
@app.get("/price/{product_id}")
def price_with_gst(product_id: str):
    product_id = product_id.strip().upper()

    if product_id not in products:
        return {"error": "Product not found"}

    price = products[product_id]["price"]
    gst = round(price * 0.18, 2)

    return {
        "product": products[product_id]["name"],
        "price": price,
        "gst": gst,
        "price_with_gst": round(price + gst, 2)
    }


# Ticket 4: Checkout with coupon
@app.get("/checkout/{product_id}")
def checkout(
    product_id: str,
    quantity: int = 1,
    coupon: str = ""
):
    product_id = product_id.strip().upper()

    if product_id not in products:
        return {"error": "Product not found"}

    if quantity < 1:
        return {"error": "Quantity must be at least 1"}

    subtotal = round(line_total(product_id, quantity), 2)

    percent = coupon_percent(coupon.strip().upper())

    after_discount = round(
        subtotal - (subtotal * percent / 100), 2
    )

    delivery = delivery_charge(after_discount)
    total = round(after_discount + delivery, 2)

    return {
        "subtotal": subtotal,
        "discount_percent": percent,
        "after_discount": after_discount,
        "delivery": delivery,
        "total": total
    }



# Ticket 5: Cart total
@app.get("/cart")
def view_cart():
    subtotal = 0
    items = 0

    for product_id, quantity in cart.items():
        product_id = product_id.strip().upper()

        if product_id in products:
            subtotal += products[product_id]["price"] * quantity
            items += quantity

    subtotal = round(subtotal, 2)
    delivery = 0 if subtotal >= 500 else delivery_charge(subtotal)

    return {
        "items": items,
        "subtotal": subtotal,
        "delivery": delivery,
        "total": round(subtotal + delivery, 2)
        
    }
   
