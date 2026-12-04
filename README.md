# 🛍️ ShopSphere – Full Stack E-Commerce Web Application

## 📌 Project Overview

ShopSphere is a full-stack e-commerce web application that allows customers to browse products, search and filter items, add products to a shopping cart, and place orders online.

The application also provides an Admin Dashboard to manage products and a backend system to store product and order information securely in a cloud database.

## 🌐 Live Demo

- **Live Website:** https://ssdharshini2610-lab.github.io/ShopSphere/
- **GitHub Repository:** https://github.com/ssdharshini2610-lab/ShopSphere

## ✨ Features

### Customer Features
- View available products.
- Search products by name.
- Filter products by category.
- Add products to the shopping cart.
- Remove products from the cart.
- Calculate the total purchase amount.
- Place orders online.
- Track orders using Order ID and email.

### Admin Features
- Admin login authentication.
- Add new products.
- Manage product availability through stock information.
- Store product details in the database.

### Backend Features
- REST API development using Flask.
- Product retrieval and insertion.
- Order processing and tracking.
- Database connectivity.
- Stock validation and automatic stock updates.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| HTML | Website structure |
| CSS | Website styling |
| JavaScript | Frontend functionality |
| Python | Backend programming |
| Flask | Backend framework |
| MySQL / TiDB Cloud | Database management |
| GitHub | Version control |
| GitHub Pages | Frontend deployment |
| Render | Backend deployment |

## 🏗️ Project Architecture

The application follows a full-stack architecture:

1. Frontend: HTML, CSS and JavaScript.
2. Backend: Python Flask REST APIs.
3. Database: TiDB Cloud (MySQL-compatible).
4. Deployment: GitHub Pages and Render.

## 📂 Project Structure

```text
ShopSphere/
│
├── backend/
│   ├── app.py
│   ├── database.py
│   └── requirements.txt
│
├── docs/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/ssdharshini2610-lab/ShopSphere.git
```

### 2. Navigate to the Project

```bash
cd ShopSphere
```

### 3. Install Python Dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure Database

Create a `.env` file in the project root and configure your database connection:

```env
DB_HOST=your_database_host
DB_PORT=4000
DB_USER=your_database_username
DB_PASSWORD=your_database_password
DB_NAME=shopsphere
DB_SSL_CA=your_ca_certificate_path
```

Use your own database credentials. Never upload `.env` or database certificates containing sensitive information to GitHub.

### 5. Run the Backend

```bash
cd backend
python app.py
```

Backend runs locally at:

```text
http://127.0.0.1:5000
```

Open the frontend using a local development server or the deployed website.

## 🎯 Project Objective

The main objective of ShopSphere is to develop a user-friendly online shopping platform with product management, cart functionality, order processing, and database integration.

## 👩‍💻 Developed By

**Dharshini S. S.**

B.Tech – Artificial Intelligence and Data Science

GitHub: https://github.com/ssdharshini2610-lab

LinkedIn: https://www.linkedin.com/in/dharshini-s-s-46634238b/

---

⭐ Thank you for visiting ShopSphere!
