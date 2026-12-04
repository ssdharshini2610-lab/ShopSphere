
from flask import Flask, jsonify, request,session
from flask_cors import CORS
from database import get_db_connection
from decimal import Decimal
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)

app.secret_key = "shopsphere-development-secret"

# Allow session cookies between GitHub Pages and Render
app.config["SESSION_COOKIE_SAMESITE"] = "None"
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_HTTPONLY"] = True

CORS(
    app,
    origins=["https://ssdharshini2610-lab.github.io"],
    supports_credentials=True
)

@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to ShopSphere!",
        "status": "Backend is running"
    })


# Get all products
@app.route("/api/products", methods=["GET"])
def get_products():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(products)


# Add a new product (Admin only)
@app.route("/api/products", methods=["POST"])
def add_product():
    if "user_id" not in session:
        return jsonify({"error": "Please login first"}), 401

    if session.get("user_role") != "admin":
        return jsonify({"error": "Admin access required"}), 403

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    description = data.get("description", "")
    price = data.get("price")
    stock = data.get("stock", 0)

    if not name or price is None:
        return jsonify({"error": "Product name and price are required"}), 400

    try:
        price = float(price)
        stock = int(stock)

        if price <= 0 or stock < 0:
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid price or stock"}), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        sql = """
        INSERT INTO products (name, description, price, stock)
        VALUES (%s, %s, %s, %s)
        """

        cursor.execute(sql, (name, description, price, stock))
        connection.commit()

        return jsonify({
            "message": "Product added successfully!"
        }), 201

    except Exception:
        connection.rollback()
        app.logger.exception("Product insertion failed")
        return jsonify({"error": "Unable to add product"}), 500

    finally:
        cursor.close()
        connection.close()



# Place an order
@app.route("/api/orders", methods=["POST"])
def place_order():
    data = request.get_json(silent=True) or {}

    customer_name = data.get("customer_name", "").strip()
    email = data.get("email", "").strip()
    items = data.get("items", [])

    if not customer_name or not email or not items:
        return jsonify({"error": "Please provide customer details and cart items"}), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        total = Decimal("0.00")
        order_items = []

        for item in items:
            product_id = item.get("product_id")
            quantity = item.get("quantity")

            if (isinstance(product_id, bool) or
                not isinstance(product_id, int) or
                isinstance(quantity, bool) or
                not isinstance(quantity, int) or quantity <= 0):
                raise ValueError("Invalid product or quantity")

            cursor.execute(
                "SELECT price, stock FROM products WHERE id = %s FOR UPDATE",
                (product_id,)
            )

            product = cursor.fetchone()

            if product is None:
                raise ValueError("Product not found")

            price = Decimal(str(product[0]))
            stock = product[1]

            if quantity > stock:
                raise ValueError("Insufficient stock for product ID " + str(product_id))

            total += price * quantity
            order_items.append((product_id, quantity, price))

        cursor.execute("""
            INSERT INTO orders
            (customer_name, email, total_amount, status)
            VALUES (%s, %s, %s, 'Pending')
        """, (customer_name, email, total))

        order_id = cursor.lastrowid

        for product_id, quantity, price in order_items:
            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_id, quantity, price)
                VALUES (%s, %s, %s, %s)
            """, (order_id, product_id, quantity, price))

            cursor.execute("""
                UPDATE products
                SET stock = stock - %s
                WHERE id = %s
            """, (quantity, product_id))

        connection.commit()

        return jsonify({
            "message": "Order placed successfully!",
            "order_id": order_id,
            "total_amount": float(total)
        }), 201

    except ValueError as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        connection.rollback()
        app.logger.exception("Order placement failed")
        return jsonify({"error": "Unable to place order"}), 500

    finally:
        cursor.close()
        connection.close()

# Track customer order
@app.route("/api/orders/<int:order_id>", methods=["GET"])
def track_order(order_id):
    email = request.args.get("email", "").strip()

    if not email:
        return jsonify({"error": "Email is required"}), 400

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, customer_name, email, total_amount,
                   status, order_date
            FROM orders
            WHERE id = %s AND email = %s
        """, (order_id, email))

        order = cursor.fetchone()

        if not order:
            return jsonify({"error": "Order not found"}), 404

        cursor.execute("""
            SELECT p.name, oi.quantity, oi.price
            FROM order_items oi
            JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = %s
        """, (order_id,))

        order["items"] = cursor.fetchall()
        order["total_amount"] = float(order["total_amount"])

        return jsonify(order)

    finally:
        cursor.close()
        connection.close()


# User Registration
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not isinstance(password, str) or len(password) < 6:
        return jsonify({
            "error": "Enter your name, email and password (minimum 6 characters)"
        }), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        hashed_password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, 'user')
        """, (name, email, hashed_password))

        connection.commit()

        return jsonify({
            "message": "Registration successful!"
        }), 201

    except Exception as error:
        connection.rollback()

        if error.__class__.__name__ == "IntegrityError":
            return jsonify({"error": "Email already registered"}), 409

        app.logger.exception("Registration failed")
        return jsonify({"error": "Registration failed"}), 500

    finally:
        cursor.close()
        connection.close()


# User Login
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if not user or not check_password_hash(user["password"], password):
            return jsonify({"error": "Invalid email or password"}), 401

        session["user_id"] = user["id"]
        session["user_role"] = user["role"]
        session["user_name"] = user["name"]

        return jsonify({
            "message": "Login successful!",
            "name": user["name"],
            "role": user["role"]
        })

    finally:
        cursor.close()
        connection.close()


# User Logout
@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully!"})


# Check Login Status
@app.route("/api/me", methods=["GET"])
def current_user():
    if "user_id" not in session:
        return jsonify({"logged_in": False}), 401

    return jsonify({
        "logged_in": True,
        "name": session["user_name"],
        "role": session["user_role"]
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
