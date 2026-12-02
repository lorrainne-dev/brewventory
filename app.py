import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('brewventory.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price INTEGER NOT NULL,
            stock INTEGER NOT NULL,
            category TEXT
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            item TEXT,
            price INTEGER
        )
    ''')
    # Kung walang laman, lagay natin yung original menu mo
    count = conn.execute('SELECT COUNT(*) FROM menu').fetchone()[0]
    if count == 0:
        initial_menu = [
            ("Espresso", 89, 20, "Coffee"),
            ("Americano", 95, 15, "Coffee"),
            ("Cafe Latte", 110, 12, "Coffee"),
            ("Cappuccino", 115, 10, "Coffee"),
            ("Caramel Cloud", 120, 3, "Coffee"),
            ("Mocha", 125, 8, "Coffee"),
            ("Spanish Latte", 130, 18, "Coffee"),
            ("Iced Latte", 110, 14, "Coffee"),
            ("Classic Milktea", 99, 25, "Non-Coffee"),
            ("Okinawa Milktea", 115, 20, "Non-Coffee"),
            ("Matcha Latte", 135, 5, "Non-Coffee"),
            ("Cookies & Cream Frappe", 140, 9, "Non-Coffee"),
            ("Butter Croissant", 85, 0, "Pastry"),
            ("Choco Croissant", 95, 6, "Pastry"),
            ("Blueberry Muffin", 75, 11, "Pastry"),
            ("Burnt Basque Cheesecake", 150, 4, "Pastry"),
        ]
        conn.executemany('INSERT INTO menu (name, price, stock, category) VALUES (?, ?, ?, ?)', initial_menu)
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    conn = get_db()
    menu = conn.execute('SELECT * FROM menu').fetchall()
    orders = conn.execute('SELECT * FROM orders').fetchall()
    conn.close()
    total_items = sum(item['stock'] for item in menu)
    total_value = sum(item['stock'] * item['price'] for item in menu)
    low_stock = [item for item in menu if item['stock'] <= 5]
    return render_template('index.html', menu=menu, orders=orders, total_items=total_items, total_value=total_value, low_stock=low_stock)

@app.route('/order', methods=['POST'])
def order():
    name = request.form.get('customer_name')
    item_name = request.form.get('item')
    conn = get_db()
    item = conn.execute('SELECT * FROM menu WHERE name = ?', (item_name,)).fetchone()
    if item and item['stock'] > 0:
        conn.execute('UPDATE menu SET stock = stock - 1 WHERE name = ?', (item_name,))
        conn.execute('INSERT INTO orders (name, item, price) VALUES (?, ?, ?)', (name, item_name, item['price']))
        conn.commit()
    conn.close()
    return redirect('/')

@app.route('/restock', methods=['POST'])
def restock():
    item_name = request.form.get('item')
    qty = int(request.form.get('quantity', 0))
    conn = get_db()
    conn.execute('UPDATE menu SET stock = stock + ? WHERE name = ?', (qty, item_name))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/add_item', methods=['POST'])
def add_item():
    name = request.form.get('new_name')
    price = int(request.form.get('new_price', 0))
    stock = int(request.form.get('new_stock', 0))
    category = request.form.get('new_category')
    conn = get_db()
    conn.execute('INSERT INTO menu (name, price, stock, category) VALUES (?, ?, ?, ?)', (name, price, stock, category))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/set_stock', methods=['POST'])
def set_stock():
    item_name = request.form.get('item')
    new_stock = int(request.form.get('new_stock', 0))
    conn = get_db()
    conn.execute('UPDATE menu SET stock = ? WHERE name = ?', (new_stock, item_name))
    conn.commit()
    conn.close()
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)