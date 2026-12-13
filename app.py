import os
import random
import string
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify,
)
from sqlalchemy import func

from models import (
    db,
    User,
    Admin,
    FoodItem,
    Order,
    OrderItem,
    Payment,
    RestaurantTable,
    Reservation,
)
from seed import seed_database


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "str_restaurant.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = "str-restaurant-college-project-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

TAX_RATE = 0.05  # 5% GST
ORDER_STATUSES = [
    "Confirmed",
    "Preparing",
    "Ready",
    "Out for Delivery",
    "Delivered",
]
TIME_SLOTS = [
    "08:00 AM - 09:30 AM",
    "10:00 AM - 11:30 AM",
    "12:30 PM - 02:00 PM",
    "02:00 PM - 03:30 PM",
    "07:00 PM - 08:30 PM",
    "08:30 PM - 10:00 PM",
]
MEETING_PURPOSES = [
    "Family Meeting",
    "Friends Meeting",
    "Business / Work Meeting",
    "Couples Meeting",
]
CATEGORIES = [
    "Breakfast",
    "Lunch",
    "Dinner",
    "Starters",
    "Desserts and Sweets",
    "Drinks",
    "Ice Cream",
    "Cakes",
]


def generate_code(prefix: str) -> str:
    suffix = "".join(random.choices(string.digits, k=5))
    return f"{prefix}-{suffix}"


def customer_login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login", next=request.path))
        return fn(*args, **kwargs)

    return wrapper


def admin_login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            flash("Please log in as Admin to access this page.", "warning")
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)

    return wrapper


def get_cart_details():
    """Return cart items list, subtotal, tax, total, and item count."""
    raw_cart = session.get("cart", {})
    items = []
    subtotal = 0.0
    total_qty = 0

    for item_id_str, qty in list(raw_cart.items()):
        food = db.session.get(FoodItem, int(item_id_str))
        if not food or qty <= 0:
            continue
        line_total = round(food.price * qty, 2)
        subtotal += line_total
        total_qty += qty
        items.append(
            {
                "id": food.id,
                "name": food.name,
                "category": food.category,
                "price": food.price,
                "quantity": qty,
                "line_total": line_total,
                "image": food.image,
            }
        )

    subtotal = round(subtotal, 2)
    tax = round(subtotal * TAX_RATE, 2)
    total = round(subtotal + tax, 2)
    return items, subtotal, tax, total, total_qty


@app.context_processor
def inject_globals():
    _, _, _, _, cart_count = get_cart_details()
    return {
        "cart_count": cart_count,
        "logged_in_user": session.get("user_name"),
        "is_admin": "admin_id" in session,
    }


# -------------------- CUSTOMER HOME & AUTH --------------------


@app.route("/")
def index():
    popular_names = [
        "Masala Dosa",
        "South Indian Meals",
        "Chicken Biryani",
        "Kothu Parotta",
        "Chicken 65",
        "Jigarthanda",
    ]
    popular_items = FoodItem.query.filter(
        FoodItem.name.in_(popular_names), FoodItem.is_available.is_(True)
    ).all()

    special_names = [
        "Idli",
        "Pongal",
        "Filter Coffee",
        "Gulab Jamun",
    ]
    special_items = FoodItem.query.filter(
        FoodItem.name.in_(special_names), FoodItem.is_available.is_(True)
    ).all()

    return render_template(
        "index.html",
        popular_items=popular_items[:6],
        special_items=special_items[:4],
        categories=CATEGORIES,
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([name, email, phone, address, password]):
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if len(phone) < 10 or not phone.replace("+", "").replace(" ", "").isdigit():
            flash("Please enter a valid 10-digit phone number.", "danger")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists. Please log in.", "warning")
            return redirect(url_for("login"))

        user = User(name=name, email=email, phone=phone, address=address)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash("Registration successful! Please log in with your email and password.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session["user_id"] = user.id
            session["user_name"] = user.name
            session["user_email"] = user.email
            flash(f"Welcome back, {user.name}!", "success")
            next_url = request.args.get("next") or url_for("index")
            return redirect(next_url)

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("user_name", None)
    session.pop("user_email", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/profile", methods=["GET", "POST"])
@customer_login_required
def profile():
    user = db.session.get(User, session["user_id"])
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if not all([name, phone, address]):
            flash("Name, phone, and address cannot be empty.", "danger")
        else:
            user.name = name
            user.phone = phone
            user.address = address
            db.session.commit()
            session["user_name"] = user.name
            flash("Profile updated successfully.", "success")
            return redirect(url_for("profile"))

    return render_template("profile.html", user=user)


# -------------------- FOOD MENU & CART --------------------


@app.route("/menu")
def menu():
    selected_category = request.args.get("category", "All")
    search_query = request.args.get("q", "").strip()

    query = FoodItem.query.filter_by(is_available=True)
    if selected_category != "All":
        query = query.filter_by(category=selected_category)
    if search_query:
        query = query.filter(FoodItem.name.ilike(f"%{search_query}%"))

    food_items = query.order_by(FoodItem.id.asc()).all()
    return render_template(
        "menu.html",
        food_items=food_items,
        categories=CATEGORIES,
        selected_category=selected_category,
        search_query=search_query,
    )


@app.route("/cart")
def cart():
    items, subtotal, tax, total, _ = get_cart_details()
    return render_template(
        "cart.html",
        items=items,
        subtotal=subtotal,
        tax=tax,
        total=total,
    )


@app.route("/cart/add/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    food = db.session.get(FoodItem, item_id)
    if not food or not food.is_available:
        if request.is_json:
            return jsonify({"success": False, "message": "Item unavailable"}), 404
        flash("Food item not available.", "danger")
        return redirect(url_for("menu"))

    cart_data = session.get("cart", {})
    key = str(item_id)
    cart_data[key] = cart_data.get(key, 0) + 1
    session["cart"] = cart_data
    session.modified = True

    if request.is_json:
        _, _, _, _, count = get_cart_details()
        return jsonify(
            {
                "success": True,
                "message": f"{food.name} added to cart!",
                "cart_count": count,
            }
        )

    flash(f"Added {food.name} to your cart.", "success")
    return redirect(request.referrer or url_for("menu"))


@app.route("/cart/update/<int:item_id>", methods=["POST"])
def update_cart(item_id):
    action = request.form.get("action")
    cart_data = session.get("cart", {})
    key = str(item_id)

    if key in cart_data:
        if action == "increase":
            cart_data[key] += 1
        elif action == "decrease":
            cart_data[key] -= 1
            if cart_data[key] <= 0:
                cart_data.pop(key)
        elif action == "remove":
            cart_data.pop(key)

    session["cart"] = cart_data
    session.modified = True
    return redirect(url_for("cart"))


@app.route("/cart/clear", methods=["POST"])
def clear_cart():
    session.pop("cart", None)
    flash("Cart cleared.", "info")
    return redirect(url_for("cart"))


# -------------------- CHECKOUT & ONLINE ORDERING --------------------


@app.route("/checkout", methods=["GET", "POST"])
@customer_login_required
def checkout():
    items, subtotal, tax, total, _ = get_cart_details()
    if not items:
        flash("Your cart is empty. Please add food items first.", "warning")
        return redirect(url_for("menu"))

    user = db.session.get(User, session["user_id"])

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        delivery_address = request.form.get("delivery_address", "").strip()
        payment_method = request.form.get("payment_method", "").strip()

        if not all([customer_name, phone, delivery_address, payment_method]):
            flash("Please fill in all delivery and payment fields.", "danger")
            return render_template(
                "checkout.html",
                items=items,
                subtotal=subtotal,
                tax=tax,
                total=total,
                user=user,
            )

        if payment_method not in ["Cash on Delivery", "Online Payment"]:
            flash("Invalid payment method selected.", "danger")
            return render_template(
                "checkout.html",
                items=items,
                subtotal=subtotal,
                tax=tax,
                total=total,
                user=user,
            )

        order_code = generate_code("ORD")
        while Order.query.filter_by(order_code=order_code).first():
            order_code = generate_code("ORD")

        order = Order(
            order_code=order_code,
            user_id=user.id,
            customer_name=customer_name,
            phone=phone,
            delivery_address=delivery_address,
            order_type="Delivery",
            subtotal=subtotal,
            tax=tax,
            total_amount=total,
            status="Confirmed",
        )
        db.session.add(order)
        db.session.flush()

        for item in items:
            db.session.add(
                OrderItem(
                    order_id=order.id,
                    food_item_id=item["id"],
                    food_name=item["name"],
                    quantity=item["quantity"],
                    price=item["price"],
                    subtotal=item["line_total"],
                )
            )

        if payment_method == "Online Payment":
            payment_status = "Demo Paid"
            tx_ref = generate_code("DEMO-TXN")
        else:
            payment_status = "Pending"
            tx_ref = None

        db.session.add(
            Payment(
                order_id=order.id,
                payment_method=payment_method,
                payment_status=payment_status,
                transaction_ref=tx_ref,
            )
        )
        db.session.commit()

        session.pop("cart", None)
        flash(f"Order {order_code} placed successfully!", "success")
        return redirect(url_for("order_tracking", order_code=order_code))

    return render_template(
        "checkout.html",
        items=items,
        subtotal=subtotal,
        tax=tax,
        total=total,
        user=user,
    )


# -------------------- ORDER TRACKING & HISTORY --------------------


@app.route("/orders")
@customer_login_required
def order_history():
    orders = (
        Order.query.filter_by(user_id=session["user_id"])
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("order_history.html", orders=orders)


@app.route("/track", methods=["GET", "POST"])
def order_tracking():
    order_code = request.args.get("order_code", "").strip()
    if request.method == "POST":
        order_code = request.form.get("order_code", "").strip()

    order = None
    if order_code:
        order = Order.query.filter_by(order_code=order_code.upper()).first()
        if not order:
            flash(f"No order found with Order ID: {order_code}", "danger")

    return render_template(
        "order_tracking.html",
        order=order,
        order_code=order_code,
        statuses=ORDER_STATUSES,
    )


@app.route("/order/cancel/<order_code>", methods=["POST"])
def cancel_order(order_code):
    order = Order.query.filter_by(order_code=order_code).first()
    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for("order_tracking"))

    if order.status in ["Confirmed", "Preparing"]:
        order.status = "Cancelled"
        db.session.commit()
        flash(f"Order {order.order_code} has been cancelled.", "info")
    else:
        flash(
            f"Order {order.order_code} cannot be cancelled because it is already '{order.status}'.",
            "warning",
        )

    return redirect(url_for("order_tracking", order_code=order.order_code))


# -------------------- TABLE RESERVATION --------------------


def find_available_tables(date_str: str, time_slot: str, purpose: str, guests: int):
    booked_table_ids = {
        r.table_id
        for r in Reservation.query.filter(
            Reservation.date == date_str,
            Reservation.time_slot == time_slot,
            Reservation.status != "Cancelled",
        ).all()
    }
    tables = RestaurantTable.query.filter(
        RestaurantTable.is_active.is_(True),
        RestaurantTable.purpose == purpose,
        RestaurantTable.capacity >= guests,
    ).all()
    return [t for t in tables if t.id not in booked_table_ids]


@app.route("/api/available-tables")
def api_available_tables():
    date_str = request.args.get("date", "")
    time_slot = request.args.get("time_slot", "")
    purpose = request.args.get("purpose", "Family Meeting")
    try:
        guests = int(request.args.get("guests", 2))
    except ValueError:
        guests = 2

    if not date_str or not time_slot:
        tables = RestaurantTable.query.filter_by(purpose=purpose, is_active=True).all()
    else:
        tables = find_available_tables(date_str, time_slot, purpose, guests)

    return jsonify(
        [
            {
                "id": t.id,
                "table_number": t.table_number,
                "capacity": t.capacity,
                "purpose": t.purpose,
                "arrangement": t.arrangement,
            }
            for t in tables
        ]
    )


@app.route("/reservation", methods=["GET", "POST"])
def reservation():
    user = db.session.get(User, session["user_id"]) if "user_id" in session else None
    all_tables = RestaurantTable.query.filter_by(is_active=True).all()

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        date_str = request.form.get("date", "").strip()
        time_slot = request.form.get("time_slot", "").strip()
        purpose = request.form.get("purpose", "").strip()
        special_requests = request.form.get("special_requests", "").strip()
        table_id_raw = request.form.get("table_id", "").strip()

        try:
            guests = int(request.form.get("guests", 1))
        except ValueError:
            guests = 0

        if not all([customer_name, phone, date_str, time_slot, purpose]) or guests <= 0:
            flash("Please fill in all required reservation details.", "danger")
            return render_template(
                "reservation.html",
                user=user,
                time_slots=TIME_SLOTS,
                purposes=MEETING_PURPOSES,
                tables=all_tables,
            )

        available_tables = find_available_tables(date_str, time_slot, purpose, guests)
        if not available_tables:
            flash(
                "Sorry, no tables are available for the selected date, time, purpose, and guest count.",
                "warning",
            )
            return render_template(
                "reservation.html",
                user=user,
                time_slots=TIME_SLOTS,
                purposes=MEETING_PURPOSES,
                tables=all_tables,
            )

        selected_table = None
        if table_id_raw:
            selected_table = next(
                (t for t in available_tables if str(t.id) == table_id_raw), None
            )
        if not selected_table:
            selected_table = available_tables[0]

        # Prevent duplicate booking for the same customer phone, date, and time slot
        duplicate = Reservation.query.filter(
            Reservation.phone == phone,
            Reservation.date == date_str,
            Reservation.time_slot == time_slot,
            Reservation.status != "Cancelled",
        ).first()
        if duplicate:
            flash(
                f"Duplicate booking prevented! You already have booking {duplicate.booking_code} for {date_str} at {time_slot}.",
                "warning",
            )
            return redirect(url_for("booking_history", phone=phone))

        booking_code = generate_code("BK")
        while Reservation.query.filter_by(booking_code=booking_code).first():
            booking_code = generate_code("BK")

        new_res = Reservation(
            booking_code=booking_code,
            user_id=user.id if user else None,
            table_id=selected_table.id,
            customer_name=customer_name,
            phone=phone,
            date=date_str,
            time_slot=time_slot,
            guests=guests,
            purpose=purpose,
            special_requests=special_requests,
            status="Confirmed",
        )
        db.session.add(new_res)
        db.session.commit()

        flash(
            f"Table {selected_table.table_number} reserved! Booking ID: {booking_code}",
            "success",
        )
        return redirect(url_for("booking_history", phone=phone))

    return render_template(
        "reservation.html",
        user=user,
        time_slots=TIME_SLOTS,
        purposes=MEETING_PURPOSES,
        tables=all_tables,
    )


@app.route("/bookings")
def booking_history():
    phone_query = request.args.get("phone", "").strip()
    if "user_id" in session:
        bookings = (
            Reservation.query.filter_by(user_id=session["user_id"])
            .order_by(Reservation.created_at.desc())
            .all()
        )
        if phone_query:
            extra = (
                Reservation.query.filter_by(phone=phone_query)
                .order_by(Reservation.created_at.desc())
                .all()
            )
            seen = {b.id for b in bookings}
            for b in extra:
                if b.id not in seen:
                    bookings.append(b)
    elif phone_query:
        bookings = (
            Reservation.query.filter_by(phone=phone_query)
            .order_by(Reservation.created_at.desc())
            .all()
        )
    else:
        bookings = []

    return render_template(
        "booking_history.html",
        bookings=bookings,
        phone_query=phone_query,
        time_slots=TIME_SLOTS,
    )


@app.route("/booking/cancel/<booking_code>", methods=["POST"])
def cancel_booking(booking_code):
    booking = Reservation.query.filter_by(booking_code=booking_code).first()
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("booking_history"))

    booking.status = "Cancelled"
    db.session.commit()
    flash(f"Booking {booking.booking_code} cancelled.", "info")
    return redirect(url_for("booking_history", phone=booking.phone))


@app.route("/booking/reschedule/<booking_code>", methods=["POST"])
def reschedule_booking(booking_code):
    booking = Reservation.query.filter_by(booking_code=booking_code).first()
    if not booking or booking.status == "Cancelled":
        flash("Active booking not found.", "danger")
        return redirect(url_for("booking_history"))

    new_date = request.form.get("new_date", "").strip()
    new_time = request.form.get("new_time_slot", "").strip()
    if not new_date or not new_time:
        flash("Please select a new date and time slot.", "danger")
        return redirect(url_for("booking_history", phone=booking.phone))

    conflict = Reservation.query.filter(
        Reservation.table_id == booking.table_id,
        Reservation.date == new_date,
        Reservation.time_slot == new_time,
        Reservation.status != "Cancelled",
        Reservation.id != booking.id,
    ).first()

    if conflict:
        available = find_available_tables(
            new_date, new_time, booking.purpose, booking.guests
        )
        if not available:
            flash(
                "No tables available at the selected new date and time. Please try another slot.",
                "warning",
            )
            return redirect(url_for("booking_history", phone=booking.phone))
        booking.table_id = available[0].id

    booking.date = new_date
    booking.time_slot = new_time
    booking.status = "Rescheduled"
    db.session.commit()

    flash(
        f"Booking {booking.booking_code} rescheduled to {new_date} ({new_time}) at Table {booking.table.table_number}.",
        "success",
    )
    return redirect(url_for("booking_history", phone=booking.phone))


# -------------------- DINE-IN & WALK-IN ORDERING --------------------


@app.route("/dine-in", methods=["GET", "POST"])
def dine_in():
    food_items = FoodItem.query.filter_by(is_available=True).order_by(FoodItem.category, FoodItem.id).all()
    tables = RestaurantTable.query.filter_by(is_active=True).order_by(RestaurantTable.id).all()
    active_bookings = Reservation.query.filter(Reservation.status != "Cancelled").order_by(Reservation.created_at.desc()).all()

    if request.method == "POST":
        customer_type = request.form.get("customer_type", "Walk-in")
        booking_code = request.form.get("booking_code", "").strip().upper()
        table_number = request.form.get("table_number", "").strip()
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()

        if customer_type == "Reserved" and booking_code:
            res = Reservation.query.filter_by(booking_code=booking_code).first()
            if not res or res.status == "Cancelled":
                flash("Valid active Booking ID not found.", "danger")
                return redirect(url_for("dine_in"))
            table_number = res.table.table_number
            if not customer_name:
                customer_name = res.customer_name
            if not phone:
                phone = res.phone

        if not all([customer_name, phone, table_number]):
            flash("Please provide customer name, phone number, and table number.", "danger")
            return redirect(url_for("dine_in"))

        selected_items = []
        subtotal = 0.0
        for item in food_items:
            qty_str = request.form.get(f"qty_{item.id}", "0").strip()
            try:
                qty = int(qty_str)
            except ValueError:
                qty = 0
            if qty > 0:
                line_total = round(item.price * qty, 2)
                subtotal += line_total
                selected_items.append((item, qty, line_total))

        if not selected_items:
            flash("Please select at least one food item to place a dine-in order.", "warning")
            return redirect(url_for("dine_in"))

        subtotal = round(subtotal, 2)
        tax = round(subtotal * TAX_RATE, 2)
        total = round(subtotal + tax, 2)

        order_code = generate_code("DIN")
        while Order.query.filter_by(order_code=order_code).first():
            order_code = generate_code("DIN")

        order = Order(
            order_code=order_code,
            user_id=session.get("user_id"),
            customer_name=customer_name,
            phone=phone,
            delivery_address=f"Dine-In ({customer_type}) - Table {table_number}",
            order_type="Dine-In",
            table_number=table_number,
            subtotal=subtotal,
            tax=tax,
            total_amount=total,
            status="Confirmed",
        )
        db.session.add(order)
        db.session.flush()

        for food, qty, line_total in selected_items:
            db.session.add(
                OrderItem(
                    order_id=order.id,
                    food_item_id=food.id,
                    food_name=food.name,
                    quantity=qty,
                    price=food.price,
                    subtotal=line_total,
                )
            )

        db.session.add(
            Payment(
                order_id=order.id,
                payment_method="Restaurant Payment",
                payment_status="Paid",
                transaction_ref=generate_code("POS"),
            )
        )
        db.session.commit()

        flash(f"Dine-in order {order_code} placed for Table {table_number}! Total Bill: ₹{total:.2f}", "success")
        return redirect(url_for("order_tracking", order_code=order_code))

    return render_template(
        "dine_in.html",
        food_items=food_items,
        tables=tables,
        active_bookings=active_bookings,
    )


# -------------------- ADMIN MODULE --------------------


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if "admin_id" in session:
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            session["admin_id"] = admin.id
            session["admin_name"] = admin.name
            flash("Admin login successful.", "success")
            return redirect(url_for("admin_dashboard"))

        flash("Invalid admin username or password.", "danger")

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    session.pop("admin_name", None)
    flash("Admin logged out.", "info")
    return redirect(url_for("admin_login"))


@app.route("/admin")
@app.route("/admin/dashboard")
@admin_login_required
def admin_dashboard():
    total_customers = User.query.count()
    total_orders = Order.query.count()
    return render_template(
        "admin_dashboard.html",
        total_customers=total_customers,
        total_orders=total_orders,
    )


@app.route("/admin/customers")
@admin_login_required
def customer_details():
    customers = User.query.order_by(User.id.asc()).all()
    return render_template("customer_details.html", customers=customers)


@app.route("/admin/orders")
@admin_login_required
def order_details():
    orders = Order.query.order_by(Order.created_at.desc()).all()

    # Calculate Weekly Food Sales (Monday 00:00 of current week to now)
    now = datetime.utcnow()
    week_start = (now - timedelta(days=now.weekday())).replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    weekly_sales_rows = (
        db.session.query(
            OrderItem.food_name,
            func.sum(OrderItem.quantity).label("qty_sold"),
            func.sum(OrderItem.subtotal).label("total_amount"),
        )
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.created_at >= week_start, Order.status != "Cancelled")
        .group_by(OrderItem.food_name)
        .order_by(func.sum(OrderItem.quantity).desc())
        .all()
    )

    total_weekly_qty = sum(row.qty_sold for row in weekly_sales_rows)
    total_weekly_amount = sum(row.total_amount for row in weekly_sales_rows)

    return render_template(
        "order_details.html",
        orders=orders,
        statuses=ORDER_STATUSES + ["Cancelled"],
        weekly_sales=weekly_sales_rows,
        total_weekly_qty=total_weekly_qty,
        total_weekly_amount=total_weekly_amount,
        week_start=week_start,
    )


@app.route("/admin/order/update/<int:order_id>", methods=["POST"])
@admin_login_required
def admin_update_order_status(order_id):
    order = db.session.get(Order, order_id)
    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for("order_details"))

    new_status = request.form.get("status", "").strip()
    if new_status in ORDER_STATUSES + ["Cancelled"]:
        order.status = new_status
        if new_status == "Delivered" and order.payment and order.payment.payment_status == "Pending":
            order.payment.payment_status = "Paid"
        db.session.commit()
        flash(f"Order {order.order_code} updated to {new_status}.", "success")
    else:
        flash("Invalid status selected.", "danger")

    return redirect(url_for("order_details"))


@app.route("/admin/menu", methods=["GET", "POST"])
@admin_login_required
def admin_menu():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
            try:
                price = float(request.form.get("price", 0))
            except ValueError:
                price = 0

            image_map = {
                "Breakfast": "breakfast.jpg",
                "Lunch": "lunch.jpg",
                "Dinner": "dinner.svg",
                "Starters": "starters.jpg",
                "Desserts and Sweets": "desserts.jpg",
                "Drinks": "drinks.jpg",
                "Ice Cream": "sweets_bakery.svg",
                "Cakes": "sweets_bakery.svg",
            }
            if name and category and description and price > 0:
                db.session.add(
                    FoodItem(
                        name=name,
                        category=category,
                        description=description,
                        price=price,
                        image=image_map.get(category, "lunch.png"),
                        is_available=True,
                    )
                )
                db.session.commit()
                flash(f"Added '{name}' to the menu.", "success")
            else:
                flash("Please provide valid food item details.", "danger")
        elif action == "toggle":
            item_id = int(request.form.get("item_id", 0))
            item = db.session.get(FoodItem, item_id)
            if item:
                item.is_available = not item.is_available
                db.session.commit()
                flash(f"Updated availability for {item.name}.", "info")

        return redirect(url_for("admin_menu"))

    items = FoodItem.query.order_by(FoodItem.category, FoodItem.id).all()
    return render_template("admin_menu.html", items=items, categories=CATEGORIES)


if __name__ == "__main__":
    os.makedirs(os.path.join(BASE_DIR, "database"), exist_ok=True)
    with app.app_context():
        db.create_all()
        seed_database()
    app.run(debug=True, port=5000)
