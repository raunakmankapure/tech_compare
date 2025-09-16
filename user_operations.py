from flask import render_template, request, redirect, url_for, session
from db_connection import get_db_connection

def homepage():
    con = get_db_connection()
    cursor = con.cursor(dictionary=True)

    sql_categories = "SELECT * FROM product_categories"
    cursor.execute(sql_categories)
    main_categories = cursor.fetchall()

    sql_products = """
        SELECT p.*, pc.category_name, sc.sub_category_name
        FROM products p
        JOIN product_categories pc ON p.main_category_id = pc.category_id
        LEFT JOIN sub_categories sc ON p.sub_category_id = sc.sub_category_id
        LIMIT 6 -- Limits the number of featured products shown on homepage
    """
    cursor.execute(sql_products)
    featured_products = cursor.fetchall()

    con.close()
    return render_template('homepage.html', main_categories=main_categories, featured_products=featured_products)

def view_category_products(category_id, sub_category_id=None):

    con = get_db_connection()
    if con is None:
        print(f"Database connection error in view_category_products for category_id: {category_id}")
        return "Database connection error", 500

    cursor = con.cursor(dictionary=True)
    sql_main_categories = "SELECT * FROM product_categories"
    cursor.execute(sql_main_categories)
    main_categories = cursor.fetchall()

    sql_category_name = "SELECT category_name FROM product_categories WHERE category_id = %s"
    cursor.execute(sql_category_name, (category_id,))
    category_info = cursor.fetchone()
    category_name = category_info['category_name'] if category_info else "Unknown Category"

    sql_products = """
        SELECT p.*, pc.category_name, sc.sub_category_name
        FROM products p
        JOIN product_categories pc ON p.main_category_id = pc.category_id
        LEFT JOIN sub_categories sc ON p.sub_category_id = sc.sub_category_id
        WHERE p.main_category_id = %s
    """
    params = [category_id]

    if sub_category_id:
        sql_products += " AND p.sub_category_id = %s"
        params.append(sub_category_id)

    cursor.execute(sql_products, tuple(params))
    products = cursor.fetchall()
    sql_sub_categories = "SELECT * FROM sub_categories WHERE parent_category_id = %s"
    cursor.execute(sql_sub_categories, (category_id,))
    sub_categories = cursor.fetchall()

    con.close()
    return render_template('category_products.html',
                           main_categories=main_categories,
                           category_name=category_name,
                           products=products,
                           sub_categories=sub_categories,
                           category_id=category_id,
                           selected_sub_category_id=sub_category_id)

def view_product_details(product_id):

    con = get_db_connection()
    if con is None:
        print(f"Database connection error in view_product_details for product_id: {product_id}")
        return "Database connection error", 500

    cursor = con.cursor(dictionary=True)
    sql_main_categories = "SELECT * FROM product_categories"
    cursor.execute(sql_main_categories)
    main_categories = cursor.fetchall()

    sql_product = """
        SELECT p.*, pc.category_name, sc.sub_category_name
        FROM products p
        JOIN product_categories pc ON p.main_category_id = pc.category_id
        LEFT JOIN sub_categories sc ON p.sub_category_id = sc.sub_category_id
        WHERE p.product_id = %s
    """
    cursor.execute(sql_product, (product_id,))
    product = cursor.fetchone()

    con.close()

    if product:
        return render_template('view_product.html', main_categories=main_categories, product=product)
    else:
        return "Product not found", 404

def login():

    con = get_db_connection()
    if con is None:
        print("Database connection error in login (GET)")
        return "Database connection error", 500

    cursor = con.cursor(dictionary=True)
    sql_main_categories = "SELECT * FROM product_categories"
    cursor.execute(sql_main_categories)
    main_categories = cursor.fetchall()
    con.close()

    if request.method == "GET":
        return render_template('login', main_categories=main_categories)
    else: # POST request
        uname = request.form['username']
        pwd = request.form['password']

        con = get_db_connection()
        if con is None:
            print("Database connection error during login (POST)")
            return "Database connection error", 500
        cursor = con.cursor()
        sql = 'SELECT COUNT(*) FROM users WHERE username = %s AND password = %s'
        val = (uname, pwd)
        cursor.execute(sql, val)
        count = cursor.fetchone()[0]
        con.close()

        if count == 1:
            session["username"] = uname
            return redirect(url_for('homepage'))
        else:
            return render_template('login', main_categories=main_categories, error="Invalid username or password")

def signup():
    con = get_db_connection()
    if con is None:
        print("Database connection error in signup (GET)")
        return "Database connection error", 500

    cursor = con.cursor(dictionary=True)
    sql_main_categories = "SELECT * FROM product_categories"
    cursor.execute(sql_main_categories)
    main_categories = cursor.fetchall()
    con.close()

    if request.method == "GET":
        return render_template('signup.html', main_categories=main_categories)
    else: # POST request
        uname = request.form['username']
        pwd = request.form['password']

        con = get_db_connection()
        if con is None:
            print("Database connection error during signup (POST)")
            return "Database connection error", 500
        cursor = con.cursor()
        sql_check_user = 'SELECT COUNT(*) FROM users WHERE username = %s'
        val_check_user = (uname,)
        cursor.execute(sql_check_user, val_check_user)
        user_exists = cursor.fetchone()[0]

        if user_exists == 0:
            sql_insert_user = 'INSERT INTO users (username, password) VALUES (%s, %s)'
            val_insert_user = (uname, pwd)
            cursor.execute(sql_insert_user, val_insert_user)
            con.commit() # Commit changes to the database
            con.close()
            session["username"] = uname # Log in user after successful signup
            return redirect(url_for('homepage'))
        else:
            con.close()
            return render_template('signup.html', main_categories=main_categories, error="Username already exists. Please choose a different one.")

def logout():
    session.clear()
    return redirect(url_for('login'))

def compare_products():
    con = get_db_connection()

    cursor = con.cursor(dictionary=True)
    sql = "SELECT * FROM product_categories"
    cursor.execute(sql)
    main_categories = cursor.fetchall()

    if request.method == 'POST':
        product_ids = request.form.getlist('product_ids')

        if not product_ids or len(product_ids) < 2 or len(product_ids) > 4:
            print(f"Invalid number of products selected for comparison: {product_ids}")
            return redirect(url_for('homepage'))

        product_ids = [int(p_id) for p_id in product_ids if p_id.isdigit()] # list comprehension
        if len(product_ids) < 2 or len(product_ids) > 4:
            print(f"Invalid product IDs after filtering: {product_ids}")
            return redirect(url_for('homepage'))

        placeholders = ','.join(['%s'] * len(product_ids))
        sql_compare_products = f"""
            SELECT p.*, pc.category_name, sc.sub_category_name
            FROM products p
            JOIN product_categories pc ON p.main_category_id = pc.category_id
            LEFT JOIN sub_categories sc ON p.sub_category_id = sc.sub_category_id
            WHERE p.product_id IN ({placeholders})
            ORDER BY p.product_id
        """
        print(f"Executing compare query: {sql_compare_products} with IDs: {product_ids}")
        cursor.execute(sql_compare_products, tuple(product_ids))
        compared_products = cursor.fetchall()

        if len(compared_products) == 0:
            print("No products found for comparison based on selected IDs.")
            return render_template('compare_products.html',
                                   main_categories=main_categories,
                                   products=[],
                                   features=[])

        features_to_compare = [
            {'label': 'Name', 'key': 'product_name'},
            {'label': 'Category', 'key': 'category_name'},
            {'label': 'Sub-Category', 'key': 'sub_category_name'},
            {'label': 'Price', 'key': 'price', 'format': '₹{:.2f}'},
            {'label': 'Description', 'key': 'description'},
            {'label': 'Display Size', 'key': 'display_size'},
            {'label': 'Processor', 'key': 'processor'},
            {'label': 'RAM', 'key': 'ram'},
            {'label': 'Storage', 'key': 'storage'},
            {'label': 'Camera Specs', 'key': 'camera_specs'},
            {'label': 'Battery Life', 'key': 'battery_life'},
            {'label': 'Operating System', 'key': 'operating_system'},
            {'label': 'Weight', 'key': 'weight'},
            {'label': 'Buy Link', 'key': 'buy_link', 'format': '<a href="{}" target="_blank">Buy Now</a>'}
        ]

        return render_template('compare_products.html',
                               main_categories=main_categories,
                               products=compared_products,
                               features=features_to_compare)

    else:
        return redirect(url_for('homepage'))