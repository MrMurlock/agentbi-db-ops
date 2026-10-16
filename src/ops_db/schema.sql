-- ============================================================
-- SQLITE SCHEMA FOR OPS DATABASE
-- Adapted from PostgreSQL for SQLite compatibility
-- ============================================================

-- ============================================================
-- TABLES
-- ============================================================

-- ============================================================
-- PRODUCT CATALOG
-- ============================================================

CREATE TABLE category (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_id       INTEGER NULL,
    name            TEXT NOT NULL,

    CONSTRAINT uq_category_name
        UNIQUE (parent_id, name),

    CONSTRAINT fk_category_parent
        FOREIGN KEY (parent_id)
        REFERENCES category(id)
        ON DELETE RESTRICT
);

CREATE TABLE supplier (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    tax_id          TEXT,
    email           TEXT,
    phone           TEXT,
    status          INTEGER NOT NULL DEFAULT 1, -- BOOLEAN as INTEGER
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),

    CONSTRAINT uq_supplier_tax_id
        UNIQUE (tax_id)
);

CREATE TABLE product (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    sku             TEXT NOT NULL,
    name            TEXT NOT NULL,
    brand           TEXT NOT NULL,
    model           TEXT,
    category_id     INTEGER NOT NULL,
    description     TEXT,

    unit            TEXT NOT NULL DEFAULT 'UNIT',

    cost             REAL NOT NULL DEFAULT 0,
    price            REAL NOT NULL,
    tax_rate         REAL NOT NULL DEFAULT 0.1900,

    track_serial    INTEGER NOT NULL DEFAULT 0, -- BOOLEAN as INTEGER

    status          TEXT NOT NULL DEFAULT 'ACTIVE', -- TEXT instead of ENUM

    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now')),

    CONSTRAINT uq_product_sku
        UNIQUE (sku),

    CONSTRAINT fk_product_category
        FOREIGN KEY (category_id)
        REFERENCES category(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_product_status
        CHECK (status IN ('ACTIVE', 'INACTIVE', 'DISCONTINUED')),

    CONSTRAINT chk_product_cost
        CHECK (cost >= 0),

    CONSTRAINT chk_product_price
        CHECK (price >= 0),

    CONSTRAINT chk_product_tax_rate
        CHECK (tax_rate >= 0 AND tax_rate <= 1)
);

CREATE TABLE product_supplier (
    product_id          INTEGER NOT NULL,
    supplier_id         INTEGER NOT NULL,

    supplier_sku        TEXT,
    purchase_cost       REAL NOT NULL,
    lead_time_days      INTEGER NOT NULL DEFAULT 0,
    is_primary          INTEGER NOT NULL DEFAULT 0, -- BOOLEAN as INTEGER

    PRIMARY KEY (product_id, supplier_id),

    CONSTRAINT fk_product_supplier_product
        FOREIGN KEY (product_id)
        REFERENCES product(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_product_supplier_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES supplier(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_product_supplier_cost
        CHECK (purchase_cost >= 0),

    CONSTRAINT chk_product_supplier_lead_time
        CHECK (lead_time_days >= 0)
);


-- ============================================================
-- CUSTOMERS
-- ============================================================

CREATE TABLE customer (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,

    first_name      TEXT,
    last_name       TEXT,

    tax_id          TEXT,

    email           TEXT,
    phone           TEXT,

    address         TEXT,
    commune         TEXT,
    city            TEXT,
    region          TEXT,
    postal_code     TEXT,
    country         TEXT NOT NULL DEFAULT 'Chile',

    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now')),

    CONSTRAINT uq_customer_tax_id
        UNIQUE (tax_id)
);


-- ============================================================
-- SALES
-- ============================================================

CREATE TABLE sales_order (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    order_number        TEXT NOT NULL,
    customer_id         INTEGER NULL,

    channel             TEXT NOT NULL, -- TEXT instead of ENUM
    status              TEXT NOT NULL DEFAULT 'PENDING', -- TEXT instead of ENUM

    currency            TEXT NOT NULL DEFAULT 'CLP',

    subtotal            REAL NOT NULL DEFAULT 0,
    discount_amount     REAL NOT NULL DEFAULT 0,
    tax_amount          REAL NOT NULL DEFAULT 0,
    shipping_amount     REAL NOT NULL DEFAULT 0,
    total_amount        REAL NOT NULL DEFAULT 0,

    -- Snapshot de los datos del cliente al momento de la venta.
    customer_name       TEXT,
    customer_tax_id     TEXT,
    customer_email      TEXT,
    customer_phone      TEXT,

    -- Snapshot de la dirección utilizada para esta venta.
    shipping_address    TEXT,
    shipping_commune    TEXT,
    shipping_city       TEXT,
    shipping_region     TEXT,
    shipping_postal_code TEXT,
    shipping_country    TEXT,

    created_at          TEXT NOT NULL DEFAULT (datetime('now')),
    paid_at             TEXT,
    cancelled_at        TEXT,

    CONSTRAINT uq_sales_order_number
        UNIQUE (order_number),

    CONSTRAINT fk_sales_order_customer
        FOREIGN KEY (customer_id)
        REFERENCES customer(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_sales_order_channel
        CHECK (channel IN ('ONLINE', 'STORE')),

    CONSTRAINT chk_sales_order_status
        CHECK (status IN ('PENDING', 'CONFIRMED', 'PAID', 'PROCESSING', 'SHIPPED', 'DELIVERED', 'CANCELLED', 'COMPLETED')),

    CONSTRAINT chk_sales_order_amounts
        CHECK (
            subtotal >= 0
            AND discount_amount >= 0
            AND tax_amount >= 0
            AND shipping_amount >= 0
            AND total_amount >= 0
        )
);

CREATE TABLE sales_order_item (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    sales_order_id      INTEGER NOT NULL,
    product_id          INTEGER NOT NULL,

    quantity            REAL NOT NULL,
    unit_price          REAL NOT NULL,
    discount_amount     REAL NOT NULL DEFAULT 0,
    tax_amount          REAL NOT NULL DEFAULT 0,

    subtotal            REAL NOT NULL,
    total               REAL NOT NULL,

    -- Costo histórico de la unidad al momento de la venta.
    unit_cost           REAL NOT NULL,

    CONSTRAINT fk_sales_order_item_order
        FOREIGN KEY (sales_order_id)
        REFERENCES sales_order(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_sales_order_item_product
        FOREIGN KEY (product_id)
        REFERENCES product(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_sales_order_item_quantity
        CHECK (quantity > 0),

    CONSTRAINT chk_sales_order_item_prices
        CHECK (
            unit_price >= 0
            AND unit_cost >= 0
            AND discount_amount >= 0
            AND tax_amount >= 0
            AND subtotal >= 0
            AND total >= 0
        )
);

CREATE TABLE payment (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    sales_order_id      INTEGER NOT NULL,

    method              TEXT NOT NULL, -- TEXT instead of ENUM
    status              TEXT NOT NULL DEFAULT 'PENDING', -- TEXT instead of ENUM

    amount              REAL NOT NULL,

    transaction_id      TEXT,

    paid_at             TEXT,

    created_at          TEXT NOT NULL DEFAULT (datetime('now')),

    CONSTRAINT fk_payment_order
        FOREIGN KEY (sales_order_id)
        REFERENCES sales_order(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_payment_method
        CHECK (method IN ('CASH', 'DEBIT_CARD', 'CREDIT_CARD', 'BANK_TRANSFER', 'WEBPAY', 'MERCADOPAGO', 'OTHER')),

    CONSTRAINT chk_payment_status
        CHECK (status IN ('PENDING', 'AUTHORIZED', 'PAID', 'FAILED', 'REFUNDED', 'PARTIALLY_REFUNDED')),

    CONSTRAINT chk_payment_amount
        CHECK (amount > 0)
);

CREATE TABLE shipment (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    sales_order_id      INTEGER NOT NULL,

    status              TEXT NOT NULL DEFAULT 'PENDING', -- TEXT instead of ENUM

    carrier             TEXT,
    tracking_number     TEXT,

    shipping_cost       REAL NOT NULL DEFAULT 0,

    shipped_at          TEXT,
    delivered_at        TEXT,

    CONSTRAINT fk_shipment_order
        FOREIGN KEY (sales_order_id)
        REFERENCES sales_order(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_shipment_status
        CHECK (status IN ('PENDING', 'PREPARING', 'SHIPPED', 'DELIVERED', 'CANCELLED')),

    CONSTRAINT chk_shipment_cost
        CHECK (shipping_cost >= 0),

    CONSTRAINT uq_shipment_tracking
        UNIQUE (tracking_number)
);


-- ============================================================
-- PURCHASING
-- ============================================================

CREATE TABLE purchase_order (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    order_number        TEXT NOT NULL,
    supplier_id         INTEGER NOT NULL,

    status              TEXT NOT NULL DEFAULT 'DRAFT', -- TEXT instead of ENUM

    currency            TEXT NOT NULL DEFAULT 'CLP',

    subtotal            REAL NOT NULL DEFAULT 0,
    tax_amount          REAL NOT NULL DEFAULT 0,
    total_amount        REAL NOT NULL DEFAULT 0,

    ordered_at          TEXT,
    expected_at         TEXT,
    received_at         TEXT,

    created_at          TEXT NOT NULL DEFAULT (datetime('now')),

    CONSTRAINT uq_purchase_order_number
        UNIQUE (order_number),

    CONSTRAINT fk_purchase_order_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES supplier(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_purchase_order_status
        CHECK (status IN ('DRAFT', 'SENT', 'CONFIRMED', 'PARTIALLY_RECEIVED', 'RECEIVED', 'CANCELLED')),

    CONSTRAINT chk_purchase_order_amounts
        CHECK (
            subtotal >= 0
            AND tax_amount >= 0
            AND total_amount >= 0
        )
);

CREATE TABLE purchase_order_item (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    purchase_order_id   INTEGER NOT NULL,
    product_id          INTEGER NOT NULL,

    quantity            REAL NOT NULL,
    unit_cost           REAL NOT NULL,

    subtotal            REAL NOT NULL,

    CONSTRAINT fk_purchase_order_item_order
        FOREIGN KEY (purchase_order_id)
        REFERENCES purchase_order(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_purchase_order_item_product
        FOREIGN KEY (product_id)
        REFERENCES product(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_purchase_order_item_quantity
        CHECK (quantity > 0),

    CONSTRAINT chk_purchase_order_item_cost
        CHECK (
            unit_cost >= 0
            AND subtotal >= 0
        )
);

CREATE TABLE warehouse (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    code                TEXT NOT NULL,
    name                TEXT NOT NULL,
    type                TEXT NOT NULL,

    is_active           INTEGER NOT NULL DEFAULT 1, -- BOOLEAN as INTEGER

    CONSTRAINT uq_warehouse_code
        UNIQUE (code)
);

CREATE TABLE goods_receipt (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    purchase_order_id   INTEGER NOT NULL,
    warehouse_id        INTEGER NOT NULL,

    status              TEXT NOT NULL DEFAULT 'RECEIVED', -- TEXT instead of ENUM

    received_at         TEXT NOT NULL DEFAULT (datetime('now')),

    CONSTRAINT fk_goods_receipt_purchase_order
        FOREIGN KEY (purchase_order_id)
        REFERENCES purchase_order(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_goods_receipt_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES warehouse(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_goods_receipt_status
        CHECK (status IN ('RECEIVED', 'CANCELLED'))
);


-- ============================================================
-- INVENTORY
-- ============================================================

CREATE TABLE stock (
    product_id          INTEGER NOT NULL,
    warehouse_id        INTEGER NOT NULL,

    quantity_on_hand    REAL NOT NULL DEFAULT 0,
    quantity_reserved   REAL NOT NULL DEFAULT 0,

    updated_at          TEXT NOT NULL DEFAULT (datetime('now')),

    PRIMARY KEY (product_id, warehouse_id),

    CONSTRAINT fk_stock_product
        FOREIGN KEY (product_id)
        REFERENCES product(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_stock_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES warehouse(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_stock_on_hand
        CHECK (quantity_on_hand >= 0),

    CONSTRAINT chk_stock_reserved
        CHECK (quantity_reserved >= 0),

    CONSTRAINT chk_stock_reserved_not_greater_than_on_hand
        CHECK (quantity_reserved <= quantity_on_hand)
);

CREATE TABLE stock_movement (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    product_id          INTEGER NOT NULL,
    warehouse_id        INTEGER NOT NULL,

    movement_type       TEXT NOT NULL, -- TEXT instead of ENUM

    -- Positivo = entrada
    -- Negativo = salida
    quantity            REAL NOT NULL,

    unit_cost           REAL NOT NULL DEFAULT 0,

    -- Referencia a la transacción que generó el movimiento.
    -- Se mantiene como referencia polimórfica porque puede apuntar
    -- a sales_order, goods_receipt, return_order, etc.
    reference_type      TEXT,
    reference_id        INTEGER,

    created_at          TEXT NOT NULL DEFAULT (datetime('now')),

    CONSTRAINT fk_stock_movement_product
        FOREIGN KEY (product_id)
        REFERENCES product(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_stock_movement_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES warehouse(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_stock_movement_type
        CHECK (movement_type IN ('PURCHASE', 'SALE', 'RETURN', 'TRANSFER_IN', 'TRANSFER_OUT', 'ADJUSTMENT', 'DAMAGE')),

    CONSTRAINT chk_stock_movement_quantity
        CHECK (quantity <> 0),

    CONSTRAINT chk_stock_movement_cost
        CHECK (unit_cost >= 0),

    CONSTRAINT chk_stock_movement_reference
        CHECK (
            (reference_type IS NULL AND reference_id IS NULL)
            OR
            (reference_type IS NOT NULL AND reference_id IS NOT NULL)
        )
);


-- ============================================================
-- RETURNS
-- ============================================================

CREATE TABLE return_order (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    return_number       TEXT NOT NULL,

    sales_order_id      INTEGER NOT NULL,
    customer_id         INTEGER NULL,

    status              TEXT NOT NULL DEFAULT 'REQUESTED', -- TEXT instead of ENUM

    reason              TEXT,

    created_at          TEXT NOT NULL DEFAULT (datetime('now')),
    received_at         TEXT,
    completed_at        TEXT,

    CONSTRAINT uq_return_order_number
        UNIQUE (return_number),

    CONSTRAINT fk_return_order_sales_order
        FOREIGN KEY (sales_order_id)
        REFERENCES sales_order(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_return_order_customer
        FOREIGN KEY (customer_id)
        REFERENCES customer(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_return_order_status
        CHECK (status IN ('REQUESTED', 'APPROVED', 'RECEIVED', 'COMPLETED', 'REJECTED'))
);

CREATE TABLE return_item (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,

    return_order_id     INTEGER NOT NULL,
    sales_order_item_id INTEGER NOT NULL,
    product_id          INTEGER NOT NULL,

    quantity            REAL NOT NULL,

    refund_amount       REAL NOT NULL DEFAULT 0,

    condition           TEXT NOT NULL, -- TEXT instead of ENUM

    CONSTRAINT fk_return_item_return_order
        FOREIGN KEY (return_order_id)
        REFERENCES return_order(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_return_item_sales_order_item
        FOREIGN KEY (sales_order_item_id)
        REFERENCES sales_order_item(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_return_item_product
        FOREIGN KEY (product_id)
        REFERENCES product(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_return_item_quantity
        CHECK (quantity > 0),

    CONSTRAINT chk_return_item_refund
        CHECK (refund_amount >= 0),

    CONSTRAINT chk_return_item_condition
        CHECK (condition IN ('NEW', 'USED', 'DAMAGED', 'DEFECTIVE'))
);


-- ============================================================
-- INDEXES
-- ============================================================

-- Category hierarchy
CREATE INDEX idx_category_parent
    ON category(parent_id);

-- Product
CREATE INDEX idx_product_category
    ON product(category_id);

CREATE INDEX idx_product_brand
    ON product(brand);

CREATE INDEX idx_product_status
    ON product(status);

-- Product / supplier
CREATE INDEX idx_product_supplier_supplier
    ON product_supplier(supplier_id);

CREATE INDEX idx_product_supplier_primary
    ON product_supplier(product_id)
    WHERE is_primary = 1;

-- Customer
CREATE INDEX idx_customer_email
    ON customer(email);

-- Sales
CREATE INDEX idx_sales_order_customer
    ON sales_order(customer_id);

CREATE INDEX idx_sales_order_created_at
    ON sales_order(created_at);

CREATE INDEX idx_sales_order_channel
    ON sales_order(channel);

CREATE INDEX idx_sales_order_status
    ON sales_order(status);

CREATE INDEX idx_sales_order_item_product
    ON sales_order_item(product_id);

CREATE INDEX idx_sales_order_item_order
    ON sales_order_item(sales_order_id);

CREATE INDEX idx_payment_order
    ON payment(sales_order_id);

CREATE INDEX idx_payment_status
    ON payment(status);

CREATE INDEX idx_shipment_order
    ON shipment(sales_order_id);

CREATE INDEX idx_shipment_status
    ON shipment(status);

-- Purchasing
CREATE INDEX idx_purchase_order_supplier
    ON purchase_order(supplier_id);

CREATE INDEX idx_purchase_order_ordered_at
    ON purchase_order(ordered_at);

CREATE INDEX idx_purchase_order_status
    ON purchase_order(status);

CREATE INDEX idx_purchase_order_item_product
    ON purchase_order_item(product_id);

CREATE INDEX idx_purchase_order_item_order
    ON purchase_order_item(purchase_order_id);

CREATE INDEX idx_goods_receipt_purchase_order
    ON goods_receipt(purchase_order_id);

CREATE INDEX idx_goods_receipt_warehouse
    ON goods_receipt(warehouse_id);

-- Inventory
CREATE INDEX idx_stock_warehouse
    ON stock(warehouse_id);

CREATE INDEX idx_stock_movement_product
    ON stock_movement(product_id);

CREATE INDEX idx_stock_movement_warehouse
    ON stock_movement(warehouse_id);

CREATE INDEX idx_stock_movement_created_at
    ON stock_movement(created_at);

CREATE INDEX idx_stock_movement_reference
    ON stock_movement(reference_type, reference_id);

CREATE INDEX idx_stock_movement_type
    ON stock_movement(movement_type);

-- Returns
CREATE INDEX idx_return_order_sales_order
    ON return_order(sales_order_id);

CREATE INDEX idx_return_order_customer
    ON return_order(customer_id);

CREATE INDEX idx_return_order_created_at
    ON return_order(created_at);

CREATE INDEX idx_return_item_product
    ON return_item(product_id);


-- ============================================================
-- SEED MINIMAL DATA
-- ============================================================

INSERT INTO category (name)
VALUES
    ('Componentes'),
    ('Periféricos'),
    ('Computadores');

INSERT INTO category (parent_id, name)
SELECT id, 'CPU'
FROM category
WHERE name = 'Componentes';

INSERT INTO category (parent_id, name)
SELECT id, 'GPU'
FROM category
WHERE name = 'Componentes';

INSERT INTO category (parent_id, name)
SELECT id, 'RAM'
FROM category
WHERE name = 'Componentes';

INSERT INTO category (parent_id, name)
SELECT id, 'Storage'
FROM category
WHERE name = 'Componentes';

INSERT INTO category (parent_id, name)
SELECT id, 'Mouse'
FROM category
WHERE name = 'Periféricos';

INSERT INTO category (parent_id, name)
SELECT id, 'Teclado'
FROM category
WHERE name = 'Periféricos';

INSERT INTO category (parent_id, name)
SELECT id, 'Notebook'
FROM category
WHERE name = 'Computadores';

INSERT INTO warehouse (code, name, type)
VALUES
    ('CENTRAL', 'Bodega Central', 'WAREHOUSE'),
    ('STORE-SCL', 'Tienda Santiago', 'STORE');
