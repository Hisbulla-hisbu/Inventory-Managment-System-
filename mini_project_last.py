#NAME: MUHAMMED HISBULLA,VM | BATCH NO: B55 ENTRI ELEVATE
#MINI PROJECT : INVENTORY MANAGEMENT SYSTEM

import sqlite3
from datetime import datetime

LOGIN_DB = "login.db"
INVENTORY_DB = "inventory.db"


#LOGIN page
def home_login_db():
    conn = sqlite3.connect(LOGIN_DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            account_type TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def register_user():
    print("\nREGISTER NEW USER")
    username = input("Enter new username: ")
    password = input("Enter new password: ")

    if not username or not password:
        print("Invalid input. Username and password cannot be empty.")
        return

    conn = sqlite3.connect(LOGIN_DB)
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE username=?", (username,))
    exists = c.fetchone()
    if exists:
        print(" Username already exists. Try again.")
        conn.close()
        return

    c.execute("INSERT INTO users VALUES (?, ?, ?)", (username, password, "USER"))
    conn.commit()
    conn.close()
    print(" Registration successful! You can now log in.")


def login_user():
    print("\nLOGIN")
    username = input("Username: ")
    password = input("Password: ")

    conn = sqlite3.connect(LOGIN_DB)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = c.fetchone()
    conn.close()

    if user:
        print(f" Login successful! Welcome {username}.")
        return True
    else:
        print(" Incorrect username or password.")
        return False


def login_menu():
    home_login_db()
    while True:
        print("\n===== LOGIN SYSTEM  =====")
        print("1. Login")
        print("2. Register")
        print("0. Exit")
        choice = input("Enter your choice: ")

        if choice == "1":
            if login_user():
                print("\n Access Granted! Proceeding to the Inventory System...\n")
                return True
        elif choice == "2":
            register_user()
        elif choice == "0":
            print(" Exiting system. Goodbye!")
        else:
            print(" Invalid choice. Please try again.")



#INVENTORY MANAGEMENT
def inventory_mang_db():
    conn = sqlite3.connect(INVENTORY_DB)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS category (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category_id INTEGER,
            price REAL NOT NULL,
            quantity INTEGER DEFAULT 0,
            stock_status TEXT DEFAULT 'In Stock',
            FOREIGN KEY(category_id) REFERENCES category(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS purchase_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity INTEGER,
            purchase_date TEXT,
            supplier TEXT,
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            available_quantity INTEGER,
            last_updated TEXT,
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            address TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            sale_date TEXT,
            total_amount REAL,
            FOREIGN KEY(customer_id) REFERENCES customers(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER,
            bill_date TEXT,
            total REAL,
            FOREIGN KEY(sale_id) REFERENCES sales(id)
        )
    """)

    conn.commit()
    conn.close()


#STOCK STATUS
def get_stock_status(quantity):
    if quantity == 0:
        return "Out of Stock"
    elif quantity < 5:
        return "Low Stock"
    else:
        return "In Stock"

#CURD
def add_category(name, description=""):
    if len(name) == 0:
        print("Error: Category name cannot be empty!")
        return

    try:
        conn = sqlite3.connect(INVENTORY_DB)
        c = conn.cursor()
        c.execute("INSERT INTO category (name, description) VALUES (?, ?)", (name, description))
        conn.commit()
        print("Category added successfully!")

    except sqlite3.IntegrityError:
        print("Error, Category name already exists!")

    except Exception as e:
        print("Error:", e)

    finally:
        conn.close()


def add_product(name, category_id, price, quantity):
    conn = sqlite3.connect(INVENTORY_DB)
    c = conn.cursor()
    status = get_stock_status(quantity)
    c.execute("INSERT INTO products (name, category_id, price, quantity, stock_status) VALUES (?, ?, ?, ?, ?)",
              (name, category_id, price, quantity, status))
    conn.commit()
    conn.close()
    print(f"Product added successfully! Stock Status: {status}")


def add_customer(name, email, phone, address):
    conn = sqlite3.connect(INVENTORY_DB)
    c = conn.cursor()
    c.execute("INSERT INTO customers (name, email, phone, address) VALUES (?, ?, ?, ?)",
              (name, email, phone, address))
    conn.commit()
    conn.close()
    print("Customer added successfully!")


def add_purchase_order(product_id, quantity, supplier):
    conn = sqlite3.connect(INVENTORY_DB)
    c = conn.cursor()

    c.execute("SELECT quantity FROM products WHERE id=?", (product_id,))
    product = c.fetchone()
    if not product:
        print(" Product not found")
        conn.close()
        return

    current_qty = product[0]
    new_qty = current_qty + quantity
    new_status = get_stock_status(new_qty)
    purchase_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    c.execute("""INSERT INTO purchase_orders (product_id, quantity, purchase_date, supplier)
                 VALUES (?, ?, ?, ?)""", (product_id, quantity, purchase_date, supplier))
    c.execute("UPDATE products SET quantity=?, stock_status=? WHERE id=?", (new_qty, new_status, product_id))
    c.execute("""INSERT INTO stock (product_id, available_quantity, last_updated)
                 VALUES (?, ?, ?)""", (product_id, new_qty, purchase_date))

    conn.commit()
    conn.close()
    print(f"Purchase order added! New Quantity: {new_qty} | Status: {new_status}")


def create_sale(customer_id, product_id, quantity):
    conn = sqlite3.connect(INVENTORY_DB)
    c = conn.cursor()

    c.execute("SELECT price, quantity FROM products WHERE id=?", (product_id,))
    product = c.fetchone()
    if not product:
        print("Product not found!")
        conn.close()
        return
    price, stock_qty = product

    if quantity > stock_qty:
        print("Not enough stock!")
        conn.close()
        return

    total_amount = price * quantity
    sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    c.execute("""INSERT INTO sales (customer_id, product_id, quantity, sale_date, total_amount)
                 VALUES (?, ?, ?, ?, ?)""", (customer_id, product_id, quantity, sale_date, total_amount))

    new_qty = stock_qty - quantity
    new_status = get_stock_status(new_qty)
    c.execute("UPDATE products SET quantity=?, stock_status=? WHERE id=?", (new_qty, new_status, product_id))
    c.execute("""INSERT INTO stock (product_id, available_quantity, last_updated)
                 VALUES (?, ?, ?)""", (product_id, new_qty, sale_date))

    sale_id = c.lastrowid
    c.execute("INSERT INTO bills (sale_id, bill_date, total) VALUES (?, ?, ?)",
              (sale_id, sale_date, total_amount))

    conn.commit()
    conn.close()
    print(f"Sale completed successfully! Total: {total_amount:.2f} | Status: {new_status}")


def view_table(table_name):
    conn = sqlite3.connect(INVENTORY_DB)
    c = conn.cursor()

    try:
        c.execute(f"SELECT * FROM {table_name}")
        rows = c.fetchall()
        print(f"\n{table_name.upper()} DATA:\n")

        if not rows:
            print("No records found.")
            return


        if table_name == "category":
            for row in rows:
                print(f"ID={row[0]} | Name={row[1]} | Description={row[2]}")


        elif table_name == "products":
            for row in rows:
                print(f"ID={row[0]} | Name={row[1]} | Category_ID={row[2]} | "
                      f"Price={row[3]} | Qty={row[4]} | Stock={row[5]}")


        elif table_name == "customers":
            for row in rows:
                print(f"ID={row[0]} | Name={row[1]} | Email={row[2]} | "
                      f"Phone={row[3]} | Address={row[4]}")


        elif table_name == "sales":
            for row in rows:
                print(f"ID={row[0]} | Customer_ID={row[1]} | Product_ID={row[2]} | "
                      f"Qty={row[3]} | Sale_Date={row[4]} | Total={row[5]}")


        elif table_name == "bills":
            for row in rows:
                print(f"ID={row[0]} | Sale_ID={row[1]} | Bill_Date={row[2]} | Total={row[3]}")


        elif table_name == "purchase_orders":
            for row in rows:
                print(f"ID={row[0]} | Product_ID={row[1]} | Qty={row[2]} | "
                      f"Purchase_Date={row[3]} | Supplier={row[4]}")


        elif table_name == "stock":
            for row in rows:
                print(f"ID={row[0]} | Product_ID={row[1]} | Available_Qty={row[2]} "
                      f"| Last_Updated={row[3]}")

        else:
            print("Invalid table name.")

    except Exception as e:
        print(f" Error: {e}")

    conn.close()



#MAIN MENU
def inventory_menu():
    inventory_mang_db()
    while True:
        print("\n===== INVENTORY MANAGEMENT SYSTEM =====")
        print("1. Add Category")
        print("2. Add Product")
        print("3. Add Customer")
        print("4. Create Sale & Bill")
        print("5. Add Purchase Order")
        print("6. View Data")
        print("0. Logout")

        choice = input("Enter your choice: ")

        if choice == "1":
            name = input("Category Name: ")
            desc = input("Description: ")
            add_category(name, desc)
        elif choice == "2":
            name = input("Product Name: ")
            cat_id = int(input("Category ID: "))
            price = float(input("Price: "))
            qty = int(input("Quantity: "))
            add_product(name, cat_id, price, qty)
        elif choice == "3":
            name = input("Customer Name: ")
            email = input("Email: ")
            phone = input("Phone: ")
            address = input("Address: ")
            add_customer(name, email, phone, address)
        elif choice == "4":
            cust_id = int(input("Customer ID: "))
            prod_id = int(input("Product ID: "))
            qty = int(input("Quantity: "))
            create_sale(cust_id, prod_id, qty)
        elif choice == "5":
            prod_id = int(input("Product ID: "))
            qty = int(input("Quantity Purchased: "))
            supplier = input("Supplier Name: ")
            add_purchase_order(prod_id, qty, supplier)
        elif choice == "6":
            table = input("Enter table name to view (category/products/customers/sales/bills/purchase_orders/stock): ")
            view_table(table)
        elif choice == "0":
            print(" Logged out successfully")
            break
        else:
            print("Invalid option. Try again.")




login_menu()
inventory_menu()