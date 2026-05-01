# ฐานข้อมูล Computer Store - เอกสารออกแบบ

## 📊 ERD (Entity Relationship Diagram)

```
┌──────────────┐       ┌──────────────┐
│  categories  │       │   suppliers   │
└──────┬───────┘       └──────┬───────┘
       │                        │
       │ 1:N                    │ 1:N
       ▼                        ▼
┌─────────────────────────────────────────────┐
│                  products                    │
│  product_id (PK), product_name, price, etc. │
└──────────────────────┬──────────────────────┘
                       │
                       │ 1:N
                       ▼
              ┌────────────────┐
              │  order_items   │
              └───────┬────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
┌──────────────┐ ┌──────────┐ ┌────────────┐
│    orders    │ │payments  │ │ warranties │
└──────┬───────┘ └──────────┘ └──────┬─────┘
       │                              │
       │ 1:N                          │ 1:N
       ▼                              ▼
┌──────────────┐              ┌──────────────┐
│  customers   │              │  employees   │
└──────────────┘              └──────────────┘
```

---

## 📋 โครงสร้างตาราง (Table Structures)

### 1. categories (หมวดหมู่สินค้า)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| category_id | INTEGER (PK) | รหัสหมวดหมู่ (Auto Increment) |
| category_name | TEXT | ชื่อหมวดหมู่ (เช่น Laptop, Desktop) |
| description | TEXT | คำอธิบายหมวดหมู่ |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:** 1 category → N products

---

### 2. suppliers (ผู้จัดจำหน่าย)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| supplier_id | INTEGER (PK) | รหัสผู้จัดจำหน่าย (Auto Increment) |
| supplier_name | TEXT | ชื่อบริษัทผู้จัดจำหน่าย |
| contact_name | TEXT | ชื่อผู้ติดต่อ |
| email | TEXT | อีเมลผู้ติดต่อ |
| phone | TEXT | เบอร์โทรศัพท์ |
| address | TEXT | ที่อยู่ |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:** 1 supplier → N products

---

### 3. products (สินค้า)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| product_id | INTEGER (PK) | รหัสสินค้า (Auto Increment) |
| product_name | TEXT | ชื่อสินค้า |
| category_id | INTEGER (FK) | รหัสหมวดหมู่ → categories.category_id |
| supplier_id | INTEGER (FK) | รหัสผู้จัดจำหน่าย → suppliers.supplier_id |
| price | REAL | ราคาสินค้า (บาท) |
| stock_quantity | INTEGER | จำนวนสินค้าในสต็อก |
| description | TEXT | คำอธิบายสินค้า |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:**
- N:1 → categories
- N:1 → suppliers
- 1:N → order_items
- 1:N → warranties

---

### 4. customers (ลูกค้า)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| customer_id | INTEGER (PK) | รหัสลูกค้า (Auto Increment) |
| first_name | TEXT | ชื่อจริง |
| last_name | TEXT | นามสกุล |
| email | TEXT (UNIQUE) | อีเมล (ไม่ซ้ำกัน) |
| phone | TEXT | เบอร์โทรศัพท์ |
| address | TEXT | ที่อยู่ |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:** 1 customer → N orders

---

### 5. employees (พนักงาน)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| employee_id | INTEGER (PK) | รหัสพนักงาน (Auto Increment) |
| first_name | TEXT | ชื่อจริง |
| last_name | TEXT | นามสกุล |
| email | TEXT (UNIQUE) | อีเมล (ไม่ซ้ำกัน) |
| phone | TEXT | เบอร์โทรศัพท์ |
| position | TEXT | ตำแหน่งงาน |
| salary | REAL | เงินเดือน (บาท) |
| hire_date | TEXT | วันที่เริ่มทำงาน |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:** 1 employee → N orders

---

### 6. orders (คำสั่งซื้อ)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| order_id | INTEGER (PK) | รหัสคำสั่งซื้อ (Auto Increment) |
| customer_id | INTEGER (FK) | รหัสลูกค้า → customers.customer_id |
| employee_id | INTEGER (FK) | รหัสพนักงาน → employees.employee_id |
| order_date | TEXT | วันที่สั่งซื้อ |
| total_amount | REAL | ยอดรวมทั้งหมด (บาท) |
| status | TEXT | สถานะคำสั่งซื้อ (pending/processing/shipped/delivered/completed) |
| shipping_address | TEXT | ที่อยู่จัดส่ง |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:**
- N:1 → customers
- N:1 → employees
- 1:N → order_items
- 1:N → payments

---

### 7. order_items (รายการสินค้าในคำสั่งซื้อ)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| order_item_id | INTEGER (PK) | รหัสรายการ (Auto Increment) |
| order_id | INTEGER (FK) | รหัสคำสั่งซื้อ → orders.order_id |
| product_id | INTEGER (FK) | รหัสสินค้า → products.product_id |
| quantity | INTEGER | จำนวนที่สั่งซื้อ |
| unit_price | REAL | ราคาต่อหน่วย (บาท) |
| subtotal | REAL | รวมย่อย (บาท) |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:**
- N:1 → orders
- N:1 → products
- 1:N → warranties

---

### 8. payments (การชำระเงิน)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| payment_id | INTEGER (PK) | รหัสการชำระเงิน (Auto Increment) |
| order_id | INTEGER (FK) | รหัสคำสั่งซื้อ → orders.order_id |
| payment_method | TEXT | วิธีการชำระเงิน (cash/credit_card/bank_transfer/e-wallet) |
| amount | REAL | จำนวนเงิน (บาท) |
| payment_date | TEXT | วันที่ชำระเงิน |
| status | TEXT | สถานะการชำระเงิน (pending/completed/failed) |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:** N:1 → orders

---

### 9. warranties (การรับประกันสินค้า)
| Column | Type | คำอธิบาย |
|--------|------|----------|
| warranty_id | INTEGER (PK) | รหัสการรับประกัน (Auto Increment) |
| order_item_id | INTEGER (FK) | รหัสรายการสินค้า → order_items.order_item_id |
| product_id | INTEGER (FK) | รหัสสินค้า → products.product_id |
| customer_id | INTEGER (FK) | รหัสลูกค้า → customers.customer_id |
| warranty_start_date | TEXT | วันที่เริ่มรับประกัน |
| warranty_end_date | TEXT | วันที่สิ้นสุดการรับประกัน |
| warranty_type | TEXT | ประเภทการรับประกัน (standard/extended/premium) |
| status | TEXT | สถานะ (active/expired/claimed) |
| created_at | TEXT | วันที่สร้าง (Default: CURRENT_TIMESTAMP) |

**ความสัมพันธ์:**
- N:1 → order_items
- N:1 → products
- N:1 → customers

---

## 📈 สรุปจำนวน Record

| ตาราง | จำนวน Record |
|-------|---------------|
| categories | 10 |
| suppliers | 10 |
| products | 20 |
| customers | 10 |
| employees | 10 |
| orders | 10 |
| order_items | 33 |
| payments | 10 |
| warranties | 10 |

---

## 🔑 Primary Key (PK) และ Foreign Key (FK)

### Primary Keys:
- `categories.category_id`
- `suppliers.supplier_id`
- `products.product_id`
- `customers.customer_id`
- `employees.employee_id`
- `orders.order_id`
- `order_items.order_item_id`
- `payments.payment_id`
- `warranties.warranty_id`

### Foreign Keys:
| ตาราง | FK Column | อ้างอิงไปยัง |
|-------|-----------|--------------|
| products | category_id | categories.category_id |
| products | supplier_id | suppliers.supplier_id |
| orders | customer_id | customers.customer_id |
| orders | employee_id | employees.employee_id |
| order_items | order_id | orders.order_id |
| order_items | product_id | products.product_id |
| payments | order_id | orders.order_id |
| warranties | order_item_id | order_items.order_item_id |
| warranties | product_id | products.product_id |
| warranties | customer_id | customers.customer_id |