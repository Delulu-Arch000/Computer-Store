"""
Computer-Store Web Application
Python Flask - CRUD Operations with SQLite + Image Upload
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory, Response
import sqlite3
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from PIL import Image
import io

app = Flask(__name__)
app.secret_key = 'computer-store-secret-key-2024'

# ใช้ os.path เพื่อให้รันได้ทั้งบน Windows และ PythonAnywhere
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'Computer-Store.db')

# ==================== IMAGE UPLOAD CONFIG ====================
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB max
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'products')
THUMB_FOLDER = os.path.join(UPLOAD_FOLDER, 'thumbs')

# สร้างโฟลเดอร์ถ้ายังไม่มี
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(THUMB_FOLDER, exist_ok=True)

app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

def get_db_connection():
    """เชื่อมต่อฐานข้อมูล SQLite"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON;')
    return conn

def allowed_file(filename):
    """ตรวจสอบว่าไฟล์เป็นรูปภาพที่อนุญาต"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_filename(original_filename):
    """สร้างชื่อไฟล์ใหม่แบบ UUID + WebP"""
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'webp'
    return f"{uuid.uuid4().hex}.{ext}"

def resize_image(image_file, size, quality=85):
    """Resize และแปลงเป็น WebP"""
    img = Image.open(image_file)
    
    # Convert RGBA to RGB if needed
    if img.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        img = background
    
    # Resize with aspect ratio
    img.thumbnail(size, Image.Resampling.LANCZOS)
    
    # Save to bytes
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='WEBP', quality=quality)
    img_byte_arr.seek(0)
    return img_byte_arr

def save_product_image(file, product_id, is_primary=False):
    """บันทึกไฟล์รูปภาพและสร้าง thumbnail"""
    print(f"Debug save_product_image: Starting with product_id={product_id}")
    
    if not file or not allowed_file(file.filename):
        print(f"Debug save_product_image: File validation failed - file: {file}, filename: {file.filename if file else 'None'}")
        return None
    
    # Get product category to determine folder
    conn = get_db_connection()
    product = conn.execute('SELECT p.*, c.category_name FROM products p JOIN categories c ON p.category_id = c.category_id WHERE p.product_id = ?', (product_id,)).fetchone()
    conn.close()
    
    if not product:
        print(f"Debug save_product_image: No product found with id {product_id}")
        return None
    
    print(f"Debug save_product_image: Product found - {product['category_name']}")
    
    # Create folder structure: uploads/images/products/{category}/{year}/
    current_year = str(datetime.now().year)
    category_name = product['category_name'].lower().replace(' ', '_').replace('/', '_')
    
    # Create directories
    base_upload_dir = os.path.join(BASE_DIR, 'uploads', 'images', 'products', category_name, current_year)
    thumb_upload_dir = os.path.join(base_upload_dir, 'thumbs')
    
    os.makedirs(base_upload_dir, exist_ok=True)
    os.makedirs(thumb_upload_dir, exist_ok=True)
    
    # Generate unique filename
    filename = generate_filename(file.filename)
    
    # Save original
    original_path = os.path.join(base_upload_dir, filename)
    file.save(original_path)
    
    # Create & save thumbnail (400x400)
    file.seek(0)  # Reset file pointer
    thumb_data = resize_image(file, (400, 400))
    thumb_path = os.path.join(thumb_upload_dir, filename)
    with open(thumb_path, 'wb') as f:
        f.write(thumb_data.read())
    
    # Get file size
    file_size = os.path.getsize(original_path) // 1024  # KB
    
    # Get dimensions
    with Image.open(original_path) as img:
        dimensions = f"{img.width}x{img.height}"
    
    # Create URL paths
    relative_original_path = f"/uploads/images/products/{category_name}/{current_year}/{filename}"
    relative_thumb_path = f"/uploads/images/products/{category_name}/{current_year}/thumbs/{filename}"
    
    return {
        'filename': filename,
        'image_url': relative_original_path,
        'thumbnail_url': relative_thumb_path,
        'file_size_kb': file_size,
        'dimensions': dimensions
    }

def init_db():
    """ตรวจสอบและสร้างฐานข้อมูลถ้ายังไม่มี"""
    if not os.path.exists(DB_PATH):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Categories
        cursor.execute('''CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL, description TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Suppliers
        cursor.execute('''CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_name TEXT NOT NULL, contact_name TEXT, email TEXT, phone TEXT,
            address TEXT, city TEXT, country TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Products
        cursor.execute('''CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL, category_id INTEGER, supplier_id INTEGER,
            price REAL NOT NULL, stock_quantity INTEGER DEFAULT 0, description TEXT,
            specifications TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(category_id),
            FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id))''')
        
        # Product Images (NEW!)
        cursor.execute('''CREATE TABLE IF NOT EXISTS product_images (
            image_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            image_url TEXT NOT NULL,
            thumbnail_url TEXT,
            alt_text TEXT DEFAULT '',
            is_primary INTEGER DEFAULT 0 CHECK(is_primary IN (0, 1)),
            sort_order INTEGER DEFAULT 0,
            file_size_kb INTEGER,
            dimensions TEXT,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE)''')
        
        # Customers
        cursor.execute('''CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL, last_name TEXT NOT NULL, email TEXT UNIQUE,
            phone TEXT, address TEXT, city TEXT, country TEXT, postal_code TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Employees
        cursor.execute('''CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL, last_name TEXT NOT NULL, email TEXT UNIQUE,
            phone TEXT, position TEXT, hire_date DATE, salary REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Orders
        cursor.execute('''CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER, employee_id INTEGER, order_date DATE NOT NULL,
            status TEXT DEFAULT 'pending', total_amount REAL, shipping_address TEXT,
            shipping_city TEXT, shipping_country TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id))''')
        
        # Order Items
        cursor.execute('''CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER, product_id INTEGER, quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL, subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id))''')
        
        # Payments
        cursor.execute('''CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER, payment_method TEXT, payment_date DATE,
            amount REAL NOT NULL, status TEXT DEFAULT 'pending', transaction_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders(order_id))''')
        
        # Warranties
        cursor.execute('''CREATE TABLE IF NOT EXISTS warranties (
            warranty_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_item_id INTEGER, product_id INTEGER, customer_id INTEGER,
            warranty_start_date DATE, warranty_end_date DATE, warranty_type TEXT,
            status TEXT DEFAULT 'active', description TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id),
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id))''')
        
        conn.commit()
        conn.close()
        print(f"✓ สร้างฐานข้อมูลใหม่: {DB_PATH}")

# ==================== ROUTES ====================

@app.route('/')
def index():
    """หน้าหลัก - แสดงสินค้าแบบ Grid Card Layout พร้อมกรองหมวดหมู่และค้นหา"""
    conn = get_db_connection()
    
    # รับค่าจาก query string
    category_id = request.args.get('category')
    search_query = request.args.get('search', '')
    
    query = '''
        SELECT p.*, c.category_name, s.supplier_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.category_id
        LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
        WHERE 1=1
    '''
    params = []
    
    if category_id:
        query += ' AND p.category_id = ?'
        params.append(category_id)
        
    if search_query:
        query += ' AND (p.product_name LIKE ? OR p.description LIKE ? OR p.specifications LIKE ?)'
        search_param = f'%{search_query}%'
        params.extend([search_param, search_param, search_param])
        
    query += ' ORDER BY p.product_id DESC'
    
    products = conn.execute(query, params).fetchall()
    
    # ดึงข้อมูล categories สำหรับ filter
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name').fetchall()
    # ดึงข้อมูล suppliers สำหรับ Modal เพิ่มสินค้า
    suppliers = conn.execute('SELECT * FROM suppliers ORDER BY supplier_name').fetchall()

    # ดึงรูปภาพหลักของแต่ละสินค้า (สำหรับแสดงใน Card)
    product_images = {}
    for product in products:
        img = conn.execute('''
            SELECT * FROM product_images 
            WHERE product_id = ? AND is_primary = 1 
            LIMIT 1
        ''', (product['product_id'],)).fetchone()
        
        if not img:
            img = conn.execute('''
                SELECT * FROM product_images 
                WHERE product_id = ? 
                ORDER BY sort_order ASC 
                LIMIT 1
            ''', (product['product_id'],)).fetchone()
        
        if img:
            product_images[product['product_id']] = dict(img)
    
    conn.close()
    return render_template('index.html', products=products, categories=categories, suppliers=suppliers,
                          product_images=product_images, page='home', 
                          selected_category=category_id, search_query=search_query)
# ==================== PRODUCTS CRUD ====================

@app.route('/products')
def products():
    """หน้าแสดงรายการสินค้าทั้งหมด พร้อมระบบค้นหา"""
    conn = get_db_connection()
    search_query = request.args.get('search', '')
    
    query = '''
        SELECT p.*, c.category_name, s.supplier_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.category_id
        LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
        WHERE 1=1
    '''
    params = []
    
    if search_query:
        query += ' AND (p.product_name LIKE ? OR p.description LIKE ? OR p.specifications LIKE ?)'
        search_param = f'%{search_query}%'
        params.extend([search_param, search_param, search_param])
        
    query += ' ORDER BY p.product_id DESC'
    
    products = conn.execute(query, params).fetchall()
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name').fetchall()
    suppliers = conn.execute('SELECT * FROM suppliers ORDER BY supplier_name').fetchall()
    
    # ดึงรูปภาพหลักของแต่ละสินค้า
    product_images = {}
    for product in products:
        primary_img = conn.execute('''
            SELECT * FROM product_images 
            WHERE product_id = ? AND is_primary = 1 
            LIMIT 1
        ''', (product['product_id'],)).fetchone()
        
        if not primary_img:
            primary_img = conn.execute('''
                SELECT * FROM product_images 
                WHERE product_id = ? 
                ORDER BY sort_order ASC 
                LIMIT 1
            ''', (product['product_id'],)).fetchone()
        
        if primary_img:
            product_images[product['product_id']] = dict(primary_img)
        else:
            product_images[product['product_id']] = None
    
    conn.close()
    return render_template('index.html', products=products, categories=categories, 
                          suppliers=suppliers, product_images=product_images, 
                          page='products', search_query=search_query)

@app.route('/product/add', methods=['POST'])
def product_add():
    """เพิ่มสินค้าใหม่"""
    conn = get_db_connection()
    
    success = True
    product_id = None
    try:
        # เพิ่มสินค้า (ไม่ต้องใส่ image_url แล้ว)
        cursor = conn.execute('''
            INSERT INTO products (product_name, category_id, supplier_id, price, stock_quantity, description, specifications)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            request.form.get('product_name', ''),
            request.form.get('category_id', ''),
            request.form.get('supplier_id', ''),
            float(request.form.get('price', 0) or 0),
            int(request.form.get('stock_quantity', 0) or 0),
            request.form.get('description', ''),
            request.form.get('specifications', '')
        ))
        product_id = cursor.lastrowid
        conn.commit()
    except Exception as e:
        success = False
        print(f"Debug: Error adding product - {str(e)}")
        flash(f'❌ เกิดข้อผิดพลาดในการเพิ่มสินค้า: {str(e)}', 'error')
    
    if success and product_id:
        # จัดการอัพโหลดรูปภาพถ้ามี
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                try:
                    result = save_product_image(file, product_id, is_primary=True)
                    if result:
                        conn.execute('''
                            INSERT INTO product_images 
                            (product_id, image_url, thumbnail_url, alt_text, is_primary, sort_order, file_size_kb, dimensions)
                            VALUES (?, ?, ?, ?, 1, 0, ?, ?)
                        ''', (
                            product_id, result['image_url'], result['thumbnail_url'],
                            request.form.get('product_name', ''),
                            result['file_size_kb'], result['dimensions']
                        ))
                        conn.commit()
                except Exception as e:
                    print(f"Debug: Error saving image - {str(e)}")
                    flash(f'⚠️ เพิ่มสินค้าสำเร็จแต่บันทึกรูปภาพล้มเหลว: {str(e)}', 'warning')
    
    conn.close()
    if success:
        flash('✓ เพิ่มสินค้าสำเร็จ!', 'success')
    return redirect(url_for('products'))

@app.route('/product/edit/<int:id>', methods=['GET', 'POST'])
def product_edit(id):
    """แก้ไขสินค้า"""
    print(f"=== DEBUG: product_edit called - method: {request.method}, id: {id} ===")
    conn = get_db_connection()
    
    if request.method == 'POST':
        print("=== POST REQUEST PROCESSING STARTED ===")
        print(f"Debug: Form data received - {dict(request.form)}")
        print(f"Debug: Files in request - {list(request.files.keys())}")
        
        success = True
        try:
            conn.execute('''
                UPDATE products SET product_name=?, category_id=?, supplier_id=?, price=?, 
                stock_quantity=?, description=?, specifications=?
                WHERE product_id=?
            ''', (
                request.form.get('product_name', ''),
                request.form.get('category_id', ''),
                request.form.get('supplier_id', ''),
                float(request.form.get('price', 0) or 0),
                int(request.form.get('stock_quantity', 0) or 0),
                request.form.get('description', ''),
                request.form.get('specifications', ''),
                id
            ))
            conn.commit()
            print("Debug: Product updated successfully")
        except Exception as e:
            success = False
            print(f"Debug: Error updating product - {str(e)}")
            flash(f'❌ เกิดข้อผิดพลาดในการอัปเดตข้อมูล: {str(e)}', 'error')
        
        # จัดการอัพโหลดรูปภาพเพิ่มถ้ามี
        if success and 'image' in request.files:
            file = request.files['image']
            print(f"Debug: File found - {file.filename}")
            
            if file and file.filename != '' and allowed_file(file.filename):
                print(f"Debug: File passed validation - {file.filename}")
                try:
                    result = save_product_image(file, id)
                    print(f"Debug: Save result - {result}")
                    
                    if result:
                        conn.execute('''
                            INSERT INTO product_images 
                            (product_id, image_url, thumbnail_url, alt_text, is_primary, sort_order, file_size_kb, dimensions)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            id, result['image_url'], result['thumbnail_url'],
                            request.form.get('product_name', ''),
                            0,  # is_primary = 0 (ให้ผู้ใช้ตั้งเองภายหลัง)
                            conn.execute('SELECT COALESCE(MAX(sort_order), -1) + 1 FROM product_images WHERE product_id = ?', (id,)).fetchone()[0],
                            result['file_size_kb'], result['dimensions']
                        ))
                        conn.commit()
                        print("Debug: Image saved to database successfully")
                    else:
                        print("Debug: save_product_image returned None")
                except Exception as e:
                    print(f"Debug: Error saving image - {str(e)}")
                    flash(f'❌ เกิดข้อผิดพลาดในการบันทึกรูปภาพ: {str(e)}', 'error')
            else:
                print(f"Debug: File validation failed or no file selected")
        
        if success:
            conn.close()
            flash('✓ แก้ไขสินค้าสำเร็จ!', 'success')
            return redirect(url_for('products'))
        else:
            conn.close()
            return redirect(url_for('product_edit', id=id))
    
    product = conn.execute('SELECT * FROM products WHERE product_id = ?', (id,)).fetchone()
    
    # ดึงรูปภาพทั้งหมดของสินค้านี้ (เรียงตาม is_primary DESC, sort_order ASC)
    images = conn.execute('''
        SELECT * FROM product_images 
        WHERE product_id = ? 
        ORDER BY is_primary DESC, sort_order ASC
    ''', (id,)).fetchall()
    
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name').fetchall()
    suppliers = conn.execute('SELECT * FROM suppliers ORDER BY supplier_name').fetchall()
    conn.close()
    
    return render_template('index.html', product=product, images=images, 
                          categories=categories, suppliers=suppliers, page='product_edit')

@app.route('/product/delete/<int:id>')
def product_delete(id):
    """ลบสินค้า"""
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM products WHERE product_id = ?', (id,))
        conn.commit()
        flash('✓ ลบสินค้าสำเร็จ!', 'success')
    except sqlite3.IntegrityError:
        flash('❌ ไม่สามารถลบสินค้านี้ได้ เนื่องจากมีการเชื่อมโยงกับข้อมูลอื่น (เช่น คำสั่งซื้อ)', 'error')
    except Exception as e:
        flash(f'❌ เกิดข้อผิดพลาด: {str(e)}', 'error')
    finally:
        conn.close()
    return redirect(url_for('products'))

# ==================== PRODUCT IMAGES API ====================

@app.route('/api/products/<int:product_id>/images', methods=['POST'])
def product_image_upload(product_id):
    """อัพโหลดรูปภาพใหม่ให้สินค้า"""
    conn = get_db_connection()
    product = conn.execute('SELECT product_id FROM products WHERE product_id = ?', (product_id,)).fetchone()
    if not product:
        conn.close()
        flash('❌ ไม่พบสินค้า', 'error')
        return redirect(request.referrer or url_for('products'))
    
    if 'image' not in request.files:
        flash('❌ ไม่พบไฟล์รูปภาพ', 'error')
        return redirect(request.referrer or url_for('products'))
    
    file = request.files['image']
    if file.filename == '':
        flash('❌ กรุณาเลือกไฟล์', 'error')
        return redirect(request.referrer or url_for('products'))
    
    if not allowed_file(file.filename):
        flash(f'❌ ไฟล์ไม่รองรับ (อนุญาต: {", ".join(ALLOWED_EXTENSIONS)})', 'error')
        return redirect(request.referrer or url_for('products'))
    
    result = save_product_image(file, product_id)
    if not result:
        flash('❌ บันทึกไฟล์ล้มเหลว', 'error')
        return redirect(request.referrer or url_for('products'))
    
    is_primary = 1 if request.form.get('is_primary') == 'true' else 0
    
    if is_primary:
        conn.execute('UPDATE product_images SET is_primary = 0 WHERE product_id = ?', (product_id,))
    
    cursor = conn.execute('''
        INSERT INTO product_images 
        (product_id, image_url, thumbnail_url, alt_text, is_primary, sort_order, file_size_kb, dimensions)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        product_id,
        result['image_url'],
        result['thumbnail_url'],
        request.form.get('alt_text', '') or f"ภาพสินค้า {product_id}",
        is_primary,
        conn.execute('SELECT COALESCE(MAX(sort_order), -1) + 1 FROM product_images WHERE product_id = ?', (product_id,)).fetchone()[0],
        result['file_size_kb'],
        result['dimensions']
    ))
    
    conn.commit()
    conn.close()
    
    flash('✓ อัพโหลดรูปภาพสำเร็จ!', 'success')
    return redirect(request.referrer or url_for('product_edit', id=product_id))

@app.route('/api/products/<int:product_id>/images/<int:image_id>/primary', methods=['POST'])
def product_image_set_primary(product_id, image_id):
    """ตั้งรูปภาพเป็นภาพหลัก (Primary)"""
    conn = get_db_connection()
    
    check = conn.execute('''
        SELECT 1 FROM product_images 
        WHERE image_id = ? AND product_id = ?
    ''', (image_id, product_id)).fetchone()
    
    if not check:
        conn.close()
        flash('❌ ไม่พบรูปภาพ', 'error')
        return redirect(request.referrer or url_for('products'))
    
    conn.execute('UPDATE product_images SET is_primary = 0 WHERE product_id = ?', (product_id,))
    conn.execute('UPDATE product_images SET is_primary = 1 WHERE image_id = ?', (image_id,))
    conn.commit()
    conn.close()
    
    flash('✓ ตั้งเป็นภาพหลักสำเร็จ', 'success')
    return redirect(request.referrer or url_for('product_edit', id=product_id))

@app.route('/api/products/<int:product_id>/images/<int:image_id>/delete', methods=['POST'])
def product_image_delete(product_id, image_id):
    """ลบรูปภาพ (ทั้งไฟล์และข้อมูลในฐานข้อมูล)"""
    conn = get_db_connection()
    
    image = conn.execute('''
        SELECT image_url, thumbnail_url FROM product_images 
        WHERE image_id = ? AND product_id = ?
    ''', (image_id, product_id)).fetchone()
    
    if not image:
        conn.close()
        flash('❌ ไม่พบรูปภาพ', 'error')
        return redirect(request.referrer or url_for('products'))
    
    try:
        original_path = os.path.join(BASE_DIR, image['image_url'].lstrip('/'))
        if os.path.exists(original_path):
            os.remove(original_path)
        
        thumb_path = os.path.join(BASE_DIR, image['thumbnail_url'].lstrip('/'))
        if os.path.exists(thumb_path):
            os.remove(thumb_path)
    except Exception as e:
        print(f"Warning: Could not delete files: {e}")
    
    conn.execute('DELETE FROM product_images WHERE image_id = ?', (image_id,))
    conn.commit()
    conn.close()
    
    flash('✓ ลบรูปภาพสำเร็จ', 'success')
    return redirect(request.referrer or url_for('product_edit', id=product_id))

# ==================== SERVE STATIC IMAGES ====================
@app.route('/uploads/products/<path:filename>')
def serve_product_image(filename):
    """Serve รูปภาพจากโฟลเดอร์ uploads (เก่า)"""
    # สำหรับ backward compatibility
    if '/' in filename:
        return send_from_directory(os.path.join(BASE_DIR, 'uploads', 'products'), filename)
    else:
        return send_from_directory(os.path.join(BASE_DIR, 'uploads', 'products'), filename)

@app.route('/uploads/images/products/<path:filename>')
def serve_category_product_image(filename):
    """Serve รูปภาพจากโฟลเดอร์ uploads/images/products (โครงสร้างใหม่)"""
    # รองรับทุกนามสกุล: PNG, JPG, JPEG, WebP, GIF, BMP
    if '/' in filename:
        return send_from_directory(os.path.join(BASE_DIR, 'uploads', 'images', 'products'), filename)
    else:
        return send_from_directory(os.path.join(BASE_DIR, 'uploads', 'images', 'products'), filename)

@app.route('/favicon.ico')
def favicon():
    """Serve favicon"""
    # สร้าง favicon แบบ SVG ง่ายๆ
    svg_favicon = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
        <rect width="32" height="32" fill="#00d4ff"/>
        <path fill="#fff" d="M8 12h16v2H8zm0 4h16v2H8zm0 4h16v2H8z"/>
    </svg>'''
    return Response(svg_favicon, mimetype='image/svg+xml')

# ==================== CATEGORIES CRUD ====================
@app.route('/categories')
def categories_list():
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM categories ORDER BY category_id').fetchall()
    conn.close()
    return render_template('index.html', categories=categories, page='categories')

@app.route('/category/add', methods=['POST'])
def category_add():
    conn = get_db_connection()
    conn.execute('INSERT INTO categories (category_name, description) VALUES (?, ?)',
        (request.form.get('category_name', ''), request.form.get('description', '')))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มหมวดหมู่สำเร็จ!', 'success')
    return redirect(url_for('categories_list'))

@app.route('/category/edit/<int:id>', methods=['GET', 'POST'])
def category_edit(id):
    conn = get_db_connection()
    if request.method == 'POST':
        conn.execute('UPDATE categories SET category_name=?, description=? WHERE category_id=?',
            (request.form.get('category_name', ''), request.form.get('description', ''), id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขหมวดหมู่สำเร็จ!', 'success')
        return redirect(url_for('categories_list'))
    category = conn.execute('SELECT * FROM categories WHERE category_id = ?', (id,)).fetchone()
    conn.close()
    return render_template('index.html', category=category, page='category_edit')

@app.route('/category/delete/<int:id>')
def category_delete(id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM categories WHERE category_id = ?', (id,))
        conn.commit()
        flash('✓ ลบหมวดหมู่สำเร็จ!', 'success')
    except sqlite3.IntegrityError:
        flash('❌ ไม่สามารถลบหมวดหมู่ได้ เนื่องจากมีสินค้าที่ใช้งานหมวดหมู่กนี้อยู่', 'error')
    except Exception as e:
        flash(f'❌ เกิดข้อผิดพลาด: {str(e)}', 'error')
    finally:
        conn.close()
    return redirect(url_for('categories_list'))

# ==================== SUPPLIERS CRUD ====================
@app.route('/suppliers')
def suppliers_list():
    conn = get_db_connection()
    suppliers = conn.execute('SELECT * FROM suppliers ORDER BY supplier_id').fetchall()
    conn.close()
    return render_template('index.html', suppliers=suppliers, page='suppliers')

@app.route('/supplier/add', methods=['POST'])
def supplier_add():
    conn = get_db_connection()
    conn.execute('''INSERT INTO suppliers (supplier_name, contact_name, email, phone, address, city, country) 
        VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (request.form.get('supplier_name', ''), request.form.get('contact_name', ''), request.form.get('email', ''),
         request.form.get('phone', ''), request.form.get('address', ''), request.form.get('city', ''), request.form.get('country', '')))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มผู้จัดจำหน่ายสำเร็จ!', 'success')
    return redirect(url_for('suppliers_list'))

@app.route('/supplier/edit/<int:id>', methods=['GET', 'POST'])
def supplier_edit(id):
    conn = get_db_connection()
    if request.method == 'POST':
        conn.execute('''UPDATE suppliers SET supplier_name=?, contact_name=?, email=?, phone=?, address=?, city=?, country=? 
            WHERE supplier_id=?''',
            (request.form.get('supplier_name', ''), request.form.get('contact_name', ''), request.form.get('email', ''),
             request.form.get('phone', ''), request.form.get('address', ''), request.form.get('city', ''), request.form.get('country', ''), id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขผู้จัดจำหน่ายสำเร็จ!', 'success')
        return redirect(url_for('suppliers_list'))
    supplier = conn.execute('SELECT * FROM suppliers WHERE supplier_id = ?', (id,)).fetchone()
    conn.close()
    return render_template('index.html', supplier=supplier, page='supplier_edit')

@app.route('/supplier/delete/<int:id>')
def supplier_delete(id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM suppliers WHERE supplier_id = ?', (id,))
        conn.commit()
        flash('✓ ลบผู้จัดจำหน่ายสำเร็จ!', 'success')
    except sqlite3.IntegrityError:
        flash('❌ ไม่สามารถลบผู้จัดจำหน่ายได้ เนื่องจากมีสินค้าที่เกี่ยวข้องอยู่', 'error')
    except Exception as e:
        flash(f'❌ เกิดข้อผิดพลาด: {str(e)}', 'error')
    finally:
        conn.close()
    return redirect(url_for('suppliers_list'))

# ==================== CUSTOMERS CRUD ====================
@app.route('/customers')
def customers_list():
    conn = get_db_connection()
    customers = conn.execute('SELECT * FROM customers ORDER BY customer_id').fetchall()
    conn.close()
    return render_template('index.html', customers=customers, page='customers')

@app.route('/customer/add', methods=['POST'])
def customer_add():
    conn = get_db_connection()
    try:
        conn.execute('''INSERT INTO customers (first_name, last_name, email, phone, address, city, country, postal_code) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (request.form.get('first_name', ''), request.form.get('last_name', ''), request.form.get('email', ''),
             request.form.get('phone', ''), request.form.get('address', ''), 
             request.form.get('city', ''), request.form.get('country', 'Thailand'), 
             request.form.get('postal_code', '')))
        conn.commit()
        flash('✓ เพิ่มลูกค้าสำเร็จ!', 'success')
    except sqlite3.IntegrityError:
        flash('❌ อีเมลนี้มีอยู่ในระบบแล้ว กรุณาใช้อีเมลอื่น', 'error')
    except Exception as e:
        flash(f'❌ เกิดข้อผิดพลาด: {str(e)}', 'error')
    finally:
        conn.close()
    return redirect(url_for('customers_list'))

@app.route('/customer/edit/<int:id>', methods=['GET', 'POST'])
def customer_edit(id):
    conn = get_db_connection()
    if request.method == 'POST':
        try:
            conn.execute('''UPDATE customers SET first_name=?, last_name=?, email=?, phone=?, address=?, city=?, country=?, postal_code=? 
                WHERE customer_id=?''',
                (request.form.get('first_name', ''), request.form.get('last_name', ''), request.form.get('email', ''),
                 request.form.get('phone', ''), request.form.get('address', ''), 
                 request.form.get('city', ''), request.form.get('country', ''), 
                 request.form.get('postal_code', ''), id))
            conn.commit()
            flash('✓ แก้ไขลูกค้าสำเร็จ!', 'success')
            conn.close()
            return redirect(url_for('customers_list'))
        except sqlite3.IntegrityError:
            flash('❌ อีเมลนี้มีอยู่ในระบบแล้ว กรุณาใช้อีเมลอื่น', 'error')
        except Exception as e:
            flash(f'❌ เกิดข้อผิดพลาด: {str(e)}', 'error')
    
    customer = conn.execute('SELECT * FROM customers WHERE customer_id = ?', (id,)).fetchone()
    conn.close()
    return render_template('index.html', customer=customer, page='customer_edit')

@app.route('/customer/delete/<int:id>')
def customer_delete(id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM customers WHERE customer_id = ?', (id,))
        conn.commit()
        flash('✓ ลบลูกค้าสำเร็จ!', 'success')
    except sqlite3.IntegrityError:
        flash('❌ ไม่สามารถลบลูกค้าได้ เนื่องจากมีการเชื่อมโยงกับข้อมูลอื่น (เช่น คำสั่งซื้อ)', 'error')
    except Exception as e:
        flash(f'❌ เกิดข้อผิดพลาด: {str(e)}', 'error')
    finally:
        conn.close()
    return redirect(url_for('customers_list'))

# ==================== EMPLOYEES CRUD ====================
@app.route('/employees')
def employees_list():
    conn = get_db_connection()
    employees = conn.execute('SELECT * FROM employees ORDER BY employee_id').fetchall()
    conn.close()
    return render_template('index.html', employees=employees, page='employees')

@app.route('/employee/add', methods=['POST'])
def employee_add():
    conn = get_db_connection()
    conn.execute('''INSERT INTO employees (first_name, last_name, email, phone, position, hire_date, salary) 
        VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (request.form.get('first_name', ''), request.form.get('last_name', ''), request.form.get('email', ''),
         request.form.get('phone', ''), request.form.get('position', ''), request.form.get('hire_date', ''), 
         float(request.form.get('salary', 0))))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มพนักงานสำเร็จ!', 'success')
    return redirect(url_for('employees_list'))

@app.route('/employee/edit/<int:id>', methods=['GET', 'POST'])
def employee_edit(id):
    conn = get_db_connection()
    if request.method == 'POST':
        conn.execute('''UPDATE employees SET first_name=?, last_name=?, email=?, phone=?, position=?, hire_date=?, salary=? 
            WHERE employee_id=?''',
            (request.form.get('first_name', ''), request.form.get('last_name', ''), request.form.get('email', ''),
             request.form.get('phone', ''), request.form.get('position', ''), request.form.get('hire_date', ''), 
             float(request.form.get('salary', 0)), id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขพนักงานสำเร็จ!', 'success')
        return redirect(url_for('employees_list'))
    employee = conn.execute('SELECT * FROM employees WHERE employee_id = ?', (id,)).fetchone()
    conn.close()
    return render_template('index.html', employee=employee, page='employee_edit')

@app.route('/employee/delete/<int:id>')
def employee_delete(id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM employees WHERE employee_id = ?', (id,))
        conn.commit()
        flash('✓ ลบพนักงานสำเร็จ!', 'success')
    except sqlite3.IntegrityError:
        flash('❌ ไม่สามารถลบพนักงานได้ เนื่องจากมีการเชื่อมโยงกับข้อมูลอื่น (เช่น คำสั่งซื้อ)', 'error')
    except Exception as e:
        flash(f'❌ เกิดข้อผิดพลาด: {str(e)}', 'error')
    finally:
        conn.close()
    return redirect(url_for('employees_list'))

# ==================== ORDERS CRUD ====================
@app.route('/orders')
def orders_list():
    conn = get_db_connection()
    orders = conn.execute('''
        SELECT o.*, c.first_name || ' ' || c.last_name as customer_name, 
               e.first_name || ' ' || e.last_name as employee_name
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        LEFT JOIN employees e ON o.employee_id = e.employee_id
        ORDER BY o.order_id DESC
    ''').fetchall()
    customers = conn.execute('SELECT customer_id, first_name, last_name FROM customers ORDER BY first_name').fetchall()
    employees = conn.execute('SELECT employee_id, first_name, last_name FROM employees ORDER BY first_name').fetchall()
    conn.close()
    return render_template('index.html', orders=orders, customers=customers, employees=employees, page='orders')

@app.route('/order/add', methods=['POST'])
def order_add():
    conn = get_db_connection()
    conn.execute('''INSERT INTO orders (customer_id, employee_id, order_date, status, total_amount, shipping_address, shipping_city, shipping_country) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
        (request.form.get('customer_id', ''), request.form.get('employee_id', ''), request.form.get('order_date', ''),
         request.form.get('status', ''), float(request.form.get('total_amount', 0)), request.form.get('shipping_address', ''),
         request.form.get('shipping_city', ''), request.form.get('shipping_country', '')))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มคำสั่งซื้อสำเร็จ!', 'success')
    return redirect(url_for('orders_list'))

@app.route('/order/edit/<int:id>', methods=['GET', 'POST'])
def order_edit(id):
    conn = get_db_connection()
    if request.method == 'POST':
        conn.execute('''UPDATE orders SET customer_id=?, employee_id=?, order_date=?, status=?, total_amount=?, shipping_address=?, shipping_city=?, shipping_country=? 
            WHERE order_id=?''',
            (request.form.get('customer_id', ''), request.form.get('employee_id', ''), request.form.get('order_date', ''),
             request.form.get('status', ''), float(request.form.get('total_amount', 0)), request.form.get('shipping_address', ''),
             request.form.get('shipping_city', ''), request.form.get('shipping_country', ''), id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขคำสั่งซื้อสำเร็จ!', 'success')
        return redirect(url_for('orders_list'))
    order = conn.execute('SELECT * FROM orders WHERE order_id = ?', (id,)).fetchone()
    customers = conn.execute('SELECT customer_id, first_name, last_name FROM customers ORDER BY first_name').fetchall()
    employees = conn.execute('SELECT employee_id, first_name, last_name FROM employees ORDER BY first_name').fetchall()
    conn.close()
    return render_template('index.html', order=order, customers=customers, employees=employees, page='order_edit')

@app.route('/order/delete/<int:id>')
def order_delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM orders WHERE order_id = ?', (id,))
    conn.commit()
    conn.close()
    flash('✓ ลบคำสั่งซื้อสำเร็จ!', 'success')
    return redirect(url_for('orders_list'))

# ==================== THEME ROUTE ====================
@app.route('/set-theme/<theme>')
def set_theme(theme):
    session['theme'] = theme
    return redirect(request.referrer or url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)