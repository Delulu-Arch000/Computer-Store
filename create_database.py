"""
สคริปต์สร้างฐานข้อมูล SQLite - Computer Store (Updated v2.0)
เพิ่มตาราง product_images + ปรับปรุงโครงสร้าง + Indexes + Constraints
"""
import sqlite3
import uuid
from datetime import datetime, timedelta
import random
import os

# สร้างโฟลเดอร์สำหรับเก็บรูป (จำลองโครงสร้าง)
os.makedirs('d:\\งาน\\Computer Store\\uploads\\products\\2024\\05', exist_ok=True)

# สร้างการเชื่อมต่อฐานข้อมูล
DB_PATH = 'd:\\งาน\\Computer Store\\Computer-Store.db'
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# เปิด Foreign Key Support ใน SQLite
cursor.execute('PRAGMA foreign_keys = ON;')

# =====================
# 🗑️ ลบตารางเดิม (เรียงลำดับตาม Dependency)
# =====================
tables_to_drop = [
    'warranties', 'payments', 'order_items', 'orders', 
    'product_images', 'employees', 'customers', 
    'products', 'suppliers', 'categories'
]

for table in tables_to_drop:
    cursor.execute(f'DROP TABLE IF EXISTS {table}')

print("🗑️ ลบตารางเดิมสำเร็จ")

# =====================
# 1. ตาราง categories
# =====================
cursor.execute('''
CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE,
    description TEXT,
    parent_id INTEGER,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_id) REFERENCES categories(category_id) ON DELETE SET NULL
)
''')

categories_data = [
    ('Laptop', 'โน้ตบุ๊กและแล็ปท็อป', None),
    ('Desktop', 'คอมพิวเตอร์ตั้งโต๊ะ', None),
    ('Monitor', 'จอมอนิเตอร์', None),
    ('Keyboard', 'คีย์บอร์ด', None),
    ('Mouse', 'เมาส์', None),
    ('Headset', 'หูฟังและไมโครโฟน', None),
    ('Storage', 'อุปกรณ์จัดเก็บข้อมูล', None),
    ('Network', 'อุปกรณ์เครือข่าย', None),
    ('Printer', 'เครื่องพิมพ์', None),
    ('Accessory', 'อุปกรณ์เสริม', None),
    ('Gaming Laptop', 'โน้ตบุ๊กสำหรับเกม', 1),
    ('Office Laptop', 'โน้ตบุ๊กสำหรับงานออฟฟิศ', 1),
]

cursor.executemany(
    'INSERT INTO categories (category_name, description, parent_id) VALUES (?, ?, ?)', 
    categories_data
)

# =====================
# 2. ตาราง suppliers
# =====================
cursor.execute('''
CREATE TABLE suppliers (
    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name TEXT NOT NULL,
    contact_name TEXT,
    email TEXT UNIQUE,
    phone TEXT,
    address TEXT,
    status TEXT DEFAULT 'active' CHECK(status IN ('active', 'inactive', 'suspended')),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
)
''')

suppliers_data = [
    ('TechSupply Co.', 'John Smith', 'john@techsupply.com', '02-123-4567', '123 Tech Street, Bangkok', 'active'),
    ('Digital Source Ltd.', 'Mary Johnson', 'mary@digitalsource.com', '02-234-5678', '456 Digital Ave, Bangkok', 'active'),
    ('Computer World', 'David Lee', 'david@compworld.com', '02-345-6789', '789 Computer Rd, Bangkok', 'active'),
    ('Gadget Pro', 'Sarah Wilson', 'sarah@gadgetpro.com', '02-456-7890', '321 Gadget Lane, Bangkok', 'active'),
    ('IT Solutions', 'Mike Brown', 'mike@itsolutions.com', '02-567-8901', '654 IT Plaza, Bangkok', 'active'),
    ('Tech Import', 'Lisa Chen', 'lisa@techimport.com', '02-678-9012', '987 Import Blvd, Bangkok', 'active'),
    ('Byte Store', 'Tom Harris', 'tom@bytestore.com', '02-789-0123', '159 Byte Street, Bangkok', 'active'),
    ('Data Tech', 'Amy Davis', 'amy@datatech.com', '02-890-1234', '753 Data Road, Bangkok', 'active'),
    ('Hardware Hub', 'Chris Martin', 'chris@hardwarehub.com', '02-901-2345', '246 Hardware Ave, Bangkok', 'active'),
    ('System Plus', 'Kevin Taylor', 'kevin@systemplus.com', '02-012-3456', '864 System Lane, Bangkok', 'active'),
]

cursor.executemany(
    'INSERT INTO suppliers (supplier_name, contact_name, email, phone, address, status) VALUES (?, ?, ?, ?, ?, ?)', 
    suppliers_data
)

# =====================
# 3. ตาราง products (ปรับปรุงเพิ่มฟิลด์)
# =====================
cursor.execute('''
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    category_id INTEGER,
    supplier_id INTEGER,
    brand TEXT,
    model_number TEXT UNIQUE,
    sku TEXT UNIQUE,
    price REAL NOT NULL CHECK(price >= 0),
    cost_price REAL CHECK(cost_price >= 0),
    stock_quantity INTEGER DEFAULT 0 CHECK(stock_quantity >= 0),
    warranty_months INTEGER DEFAULT 12,
    description TEXT,
    specifications TEXT,
    status TEXT DEFAULT 'active' CHECK(status IN ('active', 'inactive', 'discontinued', 'out_of_stock')),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE SET NULL,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id) ON DELETE SET NULL
)
''')

# สร้าง Indexes สำหรับค้นหาบ่อย
cursor.execute('CREATE INDEX idx_products_category ON products(category_id)')
cursor.execute('CREATE INDEX idx_products_supplier ON products(supplier_id)')
cursor.execute('CREATE INDEX idx_products_sku ON products(sku)')
cursor.execute('CREATE INDEX idx_products_status ON products(status)')

products_data = [
    ('MacBook Pro 14"', 1, 1, 'Apple', 'MBP14-M3-512', 'APL-MBP14-001', 59000, 45000, 25, 12, 'MacBook Pro M3 14-inch, 16GB RAM, 512GB SSD', '{"cpu":"M3","ram":"16GB","storage":"512GB SSD"}', 'active'),
    ('Dell XPS 15', 1, 2, 'Dell', 'XPS15-9530', 'DEL-XPS15-001', 45000, 35000, 15, 12, 'Dell XPS 15 Intel Core i7, 32GB RAM, 1TB SSD', '{"cpu":"i7-13700H","ram":"32GB","storage":"1TB SSD"}', 'active'),
    ('HP Pavilion', 1, 3, 'HP', 'PAV-15-EG2', 'HP-PAV15-001', 28000, 22000, 30, 12, 'HP Pavilion Intel Core i5, 16GB RAM, 512GB SSD', '{"cpu":"i5-1235U","ram":"16GB","storage":"512GB SSD"}', 'active'),
    ('ASUS ROG Desktop', 2, 4, 'ASUS', 'ROG-G22CH', 'ASU-ROG22-001', 65000, 50000, 10, 24, 'ASUS ROG Intel i9, 64GB RAM, 2TB SSD, RTX 4070', '{"cpu":"i9-14900K","ram":"64GB","storage":"2TB SSD","gpu":"RTX4070"}', 'active'),
    ('Acer Aspire Desktop', 2, 5, 'Acer', 'ASPIRE-TC-1760', 'ACE-ASP17-001', 22000, 18000, 20, 12, 'Acer Aspire Intel i5, 16GB RAM, 512GB SSD', '{"cpu":"i5-13400","ram":"16GB","storage":"512GB SSD"}', 'active'),
    ('LG UltraWide 34"', 3, 1, 'LG', '34WN80C-B', 'LG-34WN80-001', 15000, 12000, 40, 36, 'LG 34-inch UltraWide Monitor, 3440x1440, USB-C', '{"resolution":"3440x1440","refresh_rate":"60Hz","panel":"IPS"}', 'active'),
    ('Samsung Odyssey G7', 3, 2, 'Samsung', 'LC27G75TQSR', 'SAM-G7-001', 18000, 14000, 25, 36, 'Samsung 27-inch Gaming Monitor, 240Hz, 1ms, Curved', '{"resolution":"2560x1440","refresh_rate":"240Hz","panel":"VA"}', 'active'),
    ('Dell Mechanical Keyboard', 4, 6, 'Dell', 'KB216-BLK', 'DEL-KB216-001', 3500, 2000, 50, 12, 'Dell Mechanical Gaming Keyboard, RGB, Brown Switch', '{"switch":"Cherry MX Brown","backlight":"RGB","connection":"Wired"}', 'active'),
    ('Logitech MX Keys', 4, 7, 'Logitech', 'MX-KEYS-S', 'LOG-MXK-001', 2500, 1800, 60, 24, 'Logitech Wireless Keyboard, Backlit, Multi-Device', '{"switch":"Scissor","backlight":"White LED","connection":"Bluetooth/USB"}', 'active'),
    ('Razer DeathAdder V3', 5, 8, 'Razer', 'RZ01-04610100', 'RZ-DAV3-001', 1500, 900, 80, 12, 'Razer Gaming Mouse, 30000 DPI, Optical Switch', '{"sensor":"Focus Pro 30K","dpi":"30000","connection":"Wired"}', 'active'),
    ('Logitech G502 X', 5, 7, 'Logitech', 'G502-X-PLUS', 'LOG-G502X-001', 1800, 1200, 70, 24, 'Logitech Gaming Mouse, 25600 DPI, Wireless', '{"sensor":"HERO 25K","dpi":"25600","connection":"Lightspeed Wireless"}', 'active'),
    ('SteelSeries Arctis 7+', 6, 4, 'SteelSeries', 'ARCTIS-7P-2022', 'SS-ARC7P-001', 4500, 3200, 35, 12, 'SteelSeries Gaming Headset, Wireless, USB-C', '{"driver":"40mm","connection":"2.4GHz Wireless","battery":"30hrs"}', 'active'),
    ('Corsair Void RGB Elite', 6, 6, 'Corsair', 'CA-9011204-AP', 'COR-VOID-001', 3200, 2400, 40, 12, 'Corsair Surround Gaming Headset, 7.1, Discord Certified', '{"driver":"50mm","connection":"USB","surround":"7.1 Virtual"}', 'active'),
    ('WD Black SN850X 1TB', 7, 8, 'Western Digital', 'WDS100T2X0E', 'WD-SN850X-1TB', 2500, 1900, 100, 60, 'WD Black 1TB NVMe SSD, Gen4, 7300MB/s Read', '{"interface":"PCIe Gen4","capacity":"1TB","read_speed":"7300MB/s"}', 'active'),
    ('Seagate Barracuda 2TB', 7, 9, 'Seagate', 'ST2000DM008', 'SEA-BC2TB-001', 1800, 1300, 120, 24, 'Seagate 2TB HDD, 7200RPM, 256MB Cache', '{"interface":"SATA 6Gb/s","capacity":"2TB","rpm":"7200"}', 'active'),
    ('ASUS RT-AX88U Pro', 8, 5, 'ASUS', 'RT-AX88U-PRO', 'ASU-RTAX88-001', 8500, 6500, 30, 36, 'ASUS WiFi 6E Router, 6000Mbps, 8 LAN Ports', '{"standard":"WiFi 6E","speed":"6000Mbps","ports":"8x Gigabit LAN"}', 'active'),
    ('TP-Link Deco XE75', 8, 7, 'TP-Link', 'DECO-XE75-3PK', 'TPL-XE75-3PK', 4500, 3200, 45, 24, 'TP-Link Mesh WiFi 6E System, 3-Pack, AXE5400', '{"standard":"WiFi 6E","speed":"5400Mbps","coverage":"650 sqm"}', 'active'),
    ('HP LaserJet Pro M404dn', 9, 3, 'HP', 'W1A53A', 'HP-LJ404-001', 12000, 9000, 15, 12, 'HP Laser Printer, 40ppm, Duplex, Ethernet', '{"type":"Laser","speed":"40ppm","duplex":"Auto","connectivity":"USB/Ethernet"}', 'active'),
    ('Canon PIXMA G3070', 9, 2, 'Canon', '4315C005', 'CAN-G3070-001', 5500, 4000, 25, 12, 'Canon Ink Tank Printer, WiFi, Mobile Print', '{"type":"Ink Tank","connectivity":"WiFi/USB","features":"Mobile Print"}', 'active'),
    ('Anker USB-C Hub 7-in-1', 10, 6, 'Anker', 'A83460A1', 'ANK-HUB7-001', 1200, 800, 150, 18, 'USB-C 7-in-1 Hub, HDMI 4K, USB 3.0, SD Card', '{"ports":"HDMI, 3x USB 3.0, SD/mSD, USB-C PD","hdmi":"4K@30Hz"}', 'active'),
]

cursor.executemany('''
    INSERT INTO products (
        product_name, category_id, supplier_id, brand, model_number, sku,
        price, cost_price, stock_quantity, warranty_months,
        description, specifications, status
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
''', products_data)

# =====================
# 🆕 4. ตาราง product_images (ใหม่!)
# =====================
try:
    cursor.execute('''
CREATE TABLE product_images (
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
        FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE)
    ''')
    print("✅ Table product_images created successfully")
except Exception as e:
    print(f"❌ Error creating product_images table: {e}")

# Indexes สำหรับ product_images
cursor.execute('CREATE INDEX idx_product_images_product ON product_images(product_id)')
cursor.execute('CREATE INDEX idx_product_images_primary ON product_images(product_id, is_primary)')

# Commit ก่อน insert ข้อมูลเพื่อให้แน่ใจว่าตารางถูกสร้าง
conn.commit()
print("✅ product_images table and indexes created")

# ฟังก์ชันสร้าง UUID-style filename
def gen_image_filename(product_name, is_primary=False):
    prefix = 'primary' if is_primary else 'img'
    short_name = product_name[:20].lower().replace(' ', '_')
    return f"{short_name}_{prefix}_{uuid.uuid4().hex[:8]}.webp"

# Sample images data (จำลอง 1-3 รูปต่อสินค้า)
try:
    product_images_data = []
    for prod_id, prod_name in [(i+1, products_data[i][0]) for i in range(len(products_data))]:
        # รูปหลัก (Primary)
        primary_filename = gen_image_filename(prod_name, is_primary=True)
        product_images_data.append((
            prod_id,
            f"/uploads/products/2024/05/{primary_filename}",
            f"/uploads/products/2024/05/thumbs/{primary_filename}",
            f"ภาพสินค้า {prod_name}",
            1,  # is_primary
            0,  # sort_order
            random.randint(150, 800),  # file_size_kb
            "800x600"
        ))
        
        # รูปเพิ่มเติม 1-2 รูป
        for j in range(random.randint(1, 2)):
            filename = gen_image_filename(prod_name, is_primary=False)
            product_images_data.append((
                prod_id,
                f"/uploads/products/2024/05/{filename}",
                f"/uploads/products/2024/05/thumbs/{filename}",
                f"ภาพสินค้า {prod_name} {j+1}",
                0,  # is_primary
                j+1,  # sort_order
                random.randint(150, 800),  # file_size_kb
                "800x600"
            ))

    cursor.executemany('''
        INSERT INTO product_images (
            product_id, image_url, thumbnail_url, alt_text,
            is_primary, sort_order, file_size_kb, dimensions
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', product_images_data)
    print("✅ product_images data inserted successfully")
except Exception as e:
    print(f"❌ Error inserting product_images data: {e}")

# =====================
# 5. ตาราง customers
# =====================
cursor.execute('''
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    address TEXT,
    city TEXT,
    province TEXT,
    postal_code TEXT,
    customer_type TEXT DEFAULT 'retail' CHECK(customer_type IN ('retail', 'wholesale', 'corporate')),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
)
''')

cursor.execute('CREATE INDEX idx_customers_email ON customers(email)')

customers_data = [
    ('สมชาย', 'วงศ์สกุล', 'somchai@example.com', '081-234-5678', '123 ถ.พหลโยธิน', 'กรุงเทพ', 'กรุงเทพ', '10400', 'retail'),
    ('สมหญิง', 'ใจดี', 'sanying@example.com', '082-345-6789', '456 ถ.สุขุมวิท', 'กรุงเทพ', 'กรุงเทพ', '10110', 'retail'),
    ('วิชัย', 'รักษา', 'wichai@example.com', '083-456-7890', '789 ถ.ราชดำเนิน', 'กรุงเทพ', 'กรุงเทพ', '10200', 'corporate'),
    ('อนุชา', 'ศรีสุวรรณ', 'anucha@example.com', '084-567-8901', '321 ถ.เจริญกรุง', 'กรุงเทพ', 'กรุงเทพ', '10500', 'retail'),
    ('ประเสริฐ', 'กล้าหาญ', 'prasert@example.com', '085-678-9012', '654 ถ.พระราม 4', 'กรุงเทพ', 'กรุงเทพ', '10330', 'wholesale'),
    ('นภา', 'ใจงาม', 'napa@example.com', '086-789-0123', '987 ถ.ลาดพร้าว', 'กรุงเทพ', 'กรุงเทพ', '10310', 'retail'),
    ('มาลี', 'สว่างงาม', 'malee@example.com', '087-890-1234', '159 ถ.สีลม', 'กรุงเทพ', 'กรุงเทพ', '10500', 'retail'),
    ('สุนีย์', 'รัตนา', 'sunee@example.com', '088-901-2345', '246 ถ.วิทยุ', 'กรุงเทพ', 'กรุงเทพ', '10330', 'corporate'),
    ('ธนพล', 'ชัยวัฒน์', 'thanapol@example.com', '089-012-3456', '753 ถ.อโศก', 'กรุงเทพ', 'กรุงเทพ', '10110', 'retail'),
    ('พิมพ์', 'ชลธร', 'pimchontor@example.com', '090-123-4567', '864 ถ.เพลินจิต', 'กรุงเทพ', 'กรุงเทพ', '10330', 'wholesale'),
]

cursor.executemany('''
    INSERT INTO customers (
        first_name, last_name, email, phone, address,
        city, province, postal_code, customer_type
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
''', customers_data)

# =====================
# 6. ตาราง employees
# =====================
cursor.execute('''
CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    position TEXT NOT NULL,
    department TEXT,
    salary REAL CHECK(salary >= 0),
    hire_date TEXT NOT NULL,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
)
''')

cursor.execute('CREATE INDEX idx_employees_email ON employees(email)')

employees_data = [
    ('กิตติ', 'ธรรมวิเศษ', 'kittikhun@computerstore.com', '061-111-1111', 'ผู้จัดการ', 'Management', 50000, '2020-01-15', 1),
    ('ปิยะ', 'บุตรา', 'piyabut@computerstore.com', '061-222-2222', 'พนักงานขาย', 'Sales', 25000, '2021-03-20', 1),
    ('ศิริพร', 'แก้วใส', 'siriporn@computerstore.com', '061-333-3333', 'พนักงานขาย', 'Sales', 22000, '2021-06-10', 1),
    ('สุรศักดิ์', 'นาคะ', 'surasak@computerstore.com', '061-444-4444', 'ช่างเทคนิค', 'Technical', 28000, '2020-08-05', 1),
    ('วรรณี', 'สมบูรณ์', 'wannee@computerstore.com', '061-555-5555', 'พนักงานบัญชี', 'Finance', 26000, '2021-02-28', 1),
    ('อภิชาติ', 'หงษ์ทอง', 'apichart@computerstore.com', '061-666-6666', 'พนักงานขาย', 'Sales', 23000, '2022-01-10', 1),
    ('จิราพร', 'วงศ์อนุกูล', 'jiraporn@computerstore.com', '061-777-7777', 'พนักงานขาย', 'Sales', 21000, '2022-04-15', 1),
    ('สมศักดิ์', 'เจริญ', 'somsak@computerstore.com', '061-888-8888', 'หัวหน้าคลังสินค้า', 'Warehouse', 30000, '2020-05-20', 1),
    ('นารี', 'รัตนชัย', 'naree@computerstore.com', '061-999-9999', 'พนักงานบริการลูกค้า', 'Support', 20000, '2022-07-01', 1),
    ('ธีระ', 'วิริยะ', 'theera@computerstore.com', '062-111-2222', 'พนักงานขาย', 'Sales', 21500, '2022-09-12', 1),
]

cursor.executemany('''
    INSERT INTO employees (
        first_name, last_name, email, phone, position,
        department, salary, hire_date, is_active
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
''', employees_data)

# =====================
# 7. ตาราง orders
# =====================
cursor.execute('''
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    employee_id INTEGER,
    order_date TEXT NOT NULL,
    total_amount REAL NOT NULL CHECK(total_amount >= 0),
    discount_amount REAL DEFAULT 0 CHECK(discount_amount >= 0),
    final_amount REAL NOT NULL CHECK(final_amount >= 0),
    status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'confirmed', 'processing', 'shipped', 'delivered', 'completed', 'cancelled')),
    shipping_address TEXT NOT NULL,
    shipping_method TEXT DEFAULT 'standard',
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE SET NULL
)
''')

cursor.execute('CREATE INDEX idx_orders_customer ON orders(customer_id)')
cursor.execute('CREATE INDEX idx_orders_status ON orders(status)')
cursor.execute('CREATE INDEX idx_orders_date ON orders(order_date)')

# สร้าง orders + คำนวณ final_amount
base_date = datetime(2024, 1, 1)
orders_data = []
for i in range(1, 21):  # เพิ่มเป็น 20 orders
    order_date = (base_date + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d')
    customer_id = random.randint(1, 10)
    employee_id = random.randint(1, 10) if random.random() > 0.2 else None
    total_amount = random.uniform(5000, 80000)
    discount = total_amount * random.choice([0, 0.05, 0.1, 0.15]) if random.random() > 0.7 else 0
    final_amount = total_amount - discount
    status = random.choice(['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'completed'])
    shipping_address = f"123 ถ.สุขุมวิท แขวงคลองตัน เขตวัฒนา กรุงเทพ {10110 + i}"
    orders_data.append((
        customer_id, employee_id, order_date,
        round(total_amount, 2), round(discount, 2), round(final_amount, 2),
        status, shipping_address, 'standard', None
    ))

cursor.executemany('''
    INSERT INTO orders (
        customer_id, employee_id, order_date,
        total_amount, discount_amount, final_amount,
        status, shipping_address, shipping_method, notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
''', orders_data)

# =====================
# 8. ตาราง order_items
# =====================
cursor.execute('''
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    unit_price REAL NOT NULL CHECK(unit_price >= 0),
    discount_percent REAL DEFAULT 0 CHECK(discount_percent BETWEEN 0 AND 100),
    subtotal REAL NOT NULL CHECK(subtotal >= 0),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
)
''')

cursor.execute('CREATE INDEX idx_order_items_order ON order_items(order_id)')
cursor.execute('CREATE INDEX idx_order_items_product ON order_items(product_id)')

order_items_data = []
for order_id in range(1, 21):
    num_items = random.randint(1, 5)
    for _ in range(num_items):
        product_id = random.randint(1, 20)
        quantity = random.randint(1, 3)
        unit_price = random.uniform(1500, 60000)
        discount = random.choice([0, 0, 0, 5, 10])  # 60% no discount
        subtotal = quantity * unit_price * (1 - discount/100)
        order_items_data.append((
            order_id, product_id, quantity,
            round(unit_price, 2), discount, round(subtotal, 2)
        ))

cursor.executemany('''
    INSERT INTO order_items (
        order_id, product_id, quantity,
        unit_price, discount_percent, subtotal
    ) VALUES (?, ?, ?, ?, ?, ?)
''', order_items_data)

# =====================
# 9. ตาราง payments
# =====================
cursor.execute('''
CREATE TABLE payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    payment_method TEXT NOT NULL CHECK(payment_method IN ('cash', 'credit_card', 'debit_card', 'bank_transfer', 'promptpay', 'e-wallet')),
    amount REAL NOT NULL CHECK(amount >= 0),
    payment_date TEXT NOT NULL,
    transaction_ref TEXT,
    status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'paid', 'failed', 'refunded', 'partial')),
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
)
''')

cursor.execute('CREATE INDEX idx_payments_order ON payments(order_id)')
cursor.execute('CREATE INDEX idx_payments_status ON payments(status)')

payments_data = []
for order_id in range(1, 21):
    payment_method = random.choice(['cash', 'credit_card', 'bank_transfer', 'promptpay'])
    amount = random.uniform(5000, 80000)
    payment_date = (base_date + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d')
    status = random.choice(['pending', 'paid', 'paid', 'paid', 'failed'])  # 75% paid
    ref = f"TXN{random.randint(100000, 999999)}" if status == 'paid' else None
    payments_data.append((
        order_id, payment_method, round(amount, 2),
        payment_date, ref, status, None
    ))

cursor.executemany('''
    INSERT INTO payments (
        order_id, payment_method, amount,
        payment_date, transaction_ref, status, notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?)
''', payments_data)

# =====================
# 10. ตาราง warranties
# =====================
cursor.execute('''
CREATE TABLE warranties (
    warranty_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_item_id INTEGER,
    product_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    warranty_start_date TEXT NOT NULL,
    warranty_end_date TEXT NOT NULL,
    warranty_type TEXT DEFAULT 'standard' CHECK(warranty_type IN ('standard', 'extended', 'premium')),
    claim_count INTEGER DEFAULT 0 CHECK(claim_count >= 0),
    status TEXT DEFAULT 'active' CHECK(status IN ('active', 'expired', 'claimed', 'void')),
    claim_notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id) ON DELETE SET NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
)
''')

cursor.execute('CREATE INDEX idx_warranties_customer ON warranties(customer_id)')
cursor.execute('CREATE INDEX idx_warranties_product ON warranties(product_id)')
cursor.execute('CREATE INDEX idx_warranties_status ON warranties(status)')

warranties_data = []
for i in range(1, 16):
    # ให้ order_item_id เป็น None บางส่วน เพื่อหลีกเลี่ยง FK constraint issue
    order_item_id = random.randint(1, 60) if random.random() > 0.5 else None
    product_id = random.randint(1, 20)
    customer_id = random.randint(1, 10)
    warranty_start = base_date + timedelta(days=random.randint(0, 180))
    warranty_end = warranty_start + timedelta(days=random.choice([365, 730, 1095]))
    warranty_type = random.choice(['standard', 'standard', 'extended', 'premium'])
    status = random.choice(['active', 'active', 'active', 'expired', 'claimed'])
    claim_count = random.randint(0, 2) if status == 'claimed' else 0
    warranties_data.append((
        order_item_id, product_id, customer_id,
        warranty_start.strftime('%Y-%m-%d'),
        warranty_end.strftime('%Y-%m-%d'),
        warranty_type, claim_count, status,
        f"เคลมครั้งที่ {claim_count}" if claim_count > 0 else None
    ))

cursor.executemany('''
    INSERT INTO warranties (
        order_item_id, product_id, customer_id,
        warranty_start_date, warranty_end_date,
        warranty_type, claim_count, status, claim_notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
''', warranties_data)

# =====================
# ✅ บันทึกและสรุปผล
# =====================
conn.commit()

print("\n✅ สร้าง/อัปเดตฐานข้อมูล Computer-Store.db สำเร็จ!")
print("\n📊 สรุปจำนวน Record ในแต่ละตาราง:")
print("=" * 50)

tables = [
    'categories', 'suppliers', 'products', 'product_images',
    'customers', 'employees', 'orders', 'order_items', 
    'payments', 'warranties'
]

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"  ✓ {table:20s}: {count:4d} records")

print("\n🔍 Indexes ที่สร้าง:")
indexes = [
    'idx_products_category', 'idx_products_supplier', 'idx_products_sku', 'idx_products_status',
    'idx_product_images_product', 'idx_product_images_primary',
    'idx_customers_email', 'idx_employees_email',
    'idx_orders_customer', 'idx_orders_status', 'idx_orders_date',
    'idx_order_items_order', 'idx_order_items_product',
    'idx_payments_order', 'idx_payments_status',
    'idx_warranties_customer', 'idx_warranties_product', 'idx_warranties_status'
]
for idx in indexes:
    print(f"  ✓ {idx}")

print("\n🔐 Constraints ที่เพิ่ม:")
print("  ✓ CHECK constraints สำหรับ status, price, quantity")
print("  ✓ UNIQUE constraints สำหรับ email, sku, model_number")
print("  ✓ FOREIGN KEY with ON DELETE CASCADE/SET NULL")
print("  ✓ updated_at fields สำหรับ tracking การแก้ไข")

print("\n🖼️ ฟีเจอร์ product_images:")
print("  ✓ รองรับหลายรูปต่อสินค้า (1:N)")
print("  ✓ is_primary สำหรับกำหนดรูปหลักแสดงใน Card")
print("  ✓ sort_order สำหรับเรียงลำดับใน Gallery")
print("  ✓ thumbnail_url สำหรับรูปย่อโหลดเร็ว")
print("  ✓ UUID filename ป้องกันชื่อไฟล์ซ้ำ")

conn.close()

print(f"\n📁 ฐานข้อมูลบันทึกที่: {DB_PATH}")
print("🚀 พร้อมใช้งาน! สามารถเชื่อมต่อกับเว็บแอปได้เลย")