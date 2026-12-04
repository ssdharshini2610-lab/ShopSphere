
const API_URL = "https://shopsphere-backend-a7ni.onrender.com/api";
let products = [];
let cart = [];

function renderProducts(productArray) {
    const productList = document.getElementById("product-list");

    productList.innerHTML = "";

    if (!productArray || productArray.length === 0) {
        productList.innerHTML = "<p>No products found.</p>";
        return;
    }

    productArray.forEach(product => {
        const productCard = document.createElement("div");
        productCard.className = "product-card";

        productCard.innerHTML = `
            <h3>${product.name}</h3>
            <p>${product.description || ""}</p>
            <p>Category: ${product.category || "Other"}</p>
            <p>Price: ₹${Number(product.price).toFixed(2)}</p>
            <p>Stock: ${product.stock}</p>
            <button onclick="addToCart(${product.id})">
                Add to Cart
            </button>
        `;

        productList.appendChild(productCard);
    });
}



async function displayProducts() {
    const productList = document.getElementById("product-list");

    try {
        const response = await fetch(`${API_URL}/products`);

        if (!response.ok) {
            throw new Error("Unable to load products");
        }

        products = await response.json();
        renderProducts(products);

    } catch (error) {
        console.error("Product loading error:", error);
        productList.innerHTML = "<p>Unable to load products.</p>";
    }
}



async function displayProducts() {
    const productList = document.getElementById("product-list");

    try {
        const response = await fetch(`${API_URL}/products`);

        if (!response.ok) {
            throw new Error("Unable to load products");
        }

        products = await response.json();
        renderProducts(products);

    } catch (error) {
        console.error("Product loading error:", error);
        productList.innerHTML = "<p>Unable to load products.</p>";
    }
}

// SEARCH PRODUCTS
function filterProducts() {
    const searchText = document
        .getElementById("searchInput")
        .value.toLowerCase()
        .trim();

    const selectedCategory = document
        .getElementById("categoryFilter")
        .value;

    const filteredProducts = products.filter(product => {
        const matchesName = product.name
            .toLowerCase()
            .includes(searchText);

        const matchesCategory =
            selectedCategory === "All" ||
            product.category === selectedCategory;

        return matchesName && matchesCategory;
    });

    renderProducts(filteredProducts);
}


// ADD TO CART
function addToCart(id) {
    const product = products.find(item => item.id === id);

    if (!product || product.stock < 1) {
        alert("Product is out of stock!");
        return;
    }

    const existingItem = cart.find(item => item.id === id);

    if (existingItem) {
        if (existingItem.quantity >= product.stock) {
            alert("Maximum available stock reached!");
            return;
        }

        existingItem.quantity++;
    } else {
        cart.push({ ...product, quantity: 1 });
    }

    displayCart();
}

// DISPLAY CART
function displayCart() {
    const cartItems = document.getElementById("cart-items");
    const totalElement = document.getElementById("total");

    let total = 0;

    cartItems.innerHTML = cart.map(item => {
        total += Number(item.price) * item.quantity;

        return `
            <p>
                ${item.name} - ₹${item.price} × ${item.quantity}
                <button onclick="removeFromCart(${item.id})">
                    Remove
                </button>
            </p>
        `;
    }).join("");

    totalElement.textContent = `Total: ₹${total.toFixed(2)}`;
}

// REMOVE FROM CART
function removeFromCart(id) {
    cart = cart.filter(item => item.id !== id);
    displayCart();
}

// CHECKOUT
async function checkout() {
    if (cart.length === 0) {
        alert("Your cart is empty!");
        return;
    }

    const customerName = prompt("Enter your name:");

    if (!customerName || !customerName.trim()) {
        alert("Please enter your name!");
        return;
    }

    const email = prompt("Enter your email:");

    if (!email || !email.trim()) {
        alert("Please enter your email!");
        return;
    }

    const orderData = {
        customer_name: customerName.trim(),
        email: email.trim(),
        items: cart.map(item => ({
            product_id: item.id,
            quantity: item.quantity
        }))
    };

    try {
        const response = await fetch(`${API_URL}/orders`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(orderData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Order failed");
        }

        alert("Order placed successfully! Order ID: " + result.order_id);

        cart = [];
        displayCart();
        displayProducts();

    } catch (error) {
        alert(error.message);
    }
}

// TRACK ORDER
async function trackOrder() {
    const orderId = document.getElementById("orderId").value;
    const email = document.getElementById("trackingEmail").value.trim();
    const result = document.getElementById("tracking-result");

    if (!orderId || !email) {
        alert("Please enter Order ID and email!");
        return;
    }

    try {
        const response = await fetch(
            `${API_URL}/orders/${orderId}?email=${encodeURIComponent(email)}`
        );

        const order = await response.json();

        if (!response.ok) {
            throw new Error(order.error || "Order not found");
        }

        result.innerHTML = `
            <h3>Order Details</h3>
            <p>Order ID: ${order.id}</p>
            <p>Customer: ${order.customer_name}</p>
            <p>Total: ₹${Number(order.total_amount).toFixed(2)}</p>
            <p>Status: ${order.status}</p>
            <h4>Products</h4>
            ${order.items.map(item => `
                <p>${item.name} - Quantity: ${item.quantity}</p>
            `).join("")}
        `;

    } catch (error) {
        result.textContent = error.message;
    }
}

// ADD PRODUCT (ADMIN)
async function addProduct() {
    const name = document.getElementById("productName").value.trim();
    const description = document.getElementById("productDescription").value.trim();
    const price = Number(document.getElementById("productPrice").value);
    const stock = Number(document.getElementById("productStock").value);
    const message = document.getElementById("admin-message");

    if (
        !name ||
        !description ||
        price <= 0 ||
        !Number.isFinite(price) ||
        !Number.isInteger(stock) ||
        stock < 0 ||
        document.getElementById("productPrice").value === "" ||
        document.getElementById("productStock").value === ""
    ) {
        message.textContent = "Please enter valid product details.";
        return;
    }

    try {
        const response = await fetch(`${API_URL}/products`, {
            method: "POST",
            credentials: "include",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                name,
                description,
                price,
                stock
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to add product");
        }

        message.textContent = "Product added successfully!";

        document.getElementById("productName").value = "";
        document.getElementById("productDescription").value = "";
        document.getElementById("productPrice").value = "";
        document.getElementById("productStock").value = "";

        await displayProducts();

    } catch (error) {
        message.textContent = error.message;
    }
}

// REGISTER USER
async function registerUser() {
    const name = document.getElementById("loginName").value.trim();
    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value;
    const message = document.getElementById("login-message");

    try {
        const response = await fetch(`${API_URL}/register`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ name, email, password })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Registration failed");
        }

        message.textContent = result.message;

    } catch (error) {
        message.textContent = error.message;
    }
}

// LOGIN USER
async function loginUser() {
    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value;
    const message = document.getElementById("login-message");

    try {
        const response = await fetch(`${API_URL}/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            credentials: "include",
            body: JSON.stringify({ email, password })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Login failed");
        }

        message.textContent =
            `Welcome ${result.name}! Role: ${result.role}`;

    } catch (error) {
        message.textContent = error.message;
    }
}

// LOGOUT USER
async function logoutUser() {
    const message = document.getElementById("login-message");

    try {
        const response = await fetch(`${API_URL}/logout`, {
            method: "POST",
            credentials: "include"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Logout failed");
        }

        message.textContent = result.message;

    } catch (error) {
        message.textContent = "Unable to logout.";
    }
}

// INITIALIZE APPLICATION
displayProducts();
displayCart();
