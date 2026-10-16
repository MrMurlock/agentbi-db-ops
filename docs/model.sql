BEGIN;

-- ============================================================
-- EXTENSIONS
-- ============================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;


-- ============================================================
-- ENUM TYPES
-- ============================================================

CREATE TYPE product_status AS ENUM (
    'ACTIVE',
    'INACTIVE',
    'DISCONTINUED'
);

CREATE TYPE order_channel AS ENUM (
    'ONLINE',
    'STORE'
);

CREATE TYPE sales_order_status AS ENUM (
    'PENDING',
    'CONFIRMED',
    'PAID',
    'PROCESSING',
    'SHIPPED',
    'DELIVERED',
    'CANCELLED',
    'COMPLETED'
);

CREATE TYPE payment_method AS ENUM (
    'CASH',
    'DEBIT_CARD',
    'CREDIT_CARD',
    'BANK_TRANSFER',
    'WEBPAY',
    'MERCADOPAGO',
    'OTHER'
);

CREATE TYPE payment_status AS ENUM (
    'PENDING',
    'AUTHORIZED',
    'PAID',
    'FAILED',
    'REFUNDED',
    'PARTIALLY_REFUNDED'
);

CREATE TYPE shipment_status AS ENUM (
    'PENDING',
    'PREPARING',
    'SHIPPED',
    'DELIVERED',
    'CANCELLED'
);

CREATE TYPE purchase_order_status AS ENUM (
    'DRAFT',
    'SENT',
    'CONFIRMED',
    'PARTIALLY_RECEIVED',
    'RECEIVED',
    'CANCELLED'
);

CREATE TYPE goods_receipt_status AS ENUM (
    'RECEIVED',
    'CANCELLED'
);

CREATE TYPE stock_movement_type AS ENUM (
    'PURCHASE',
    'SALE',
    'RETURN',
    'TRANSFER_IN',
    'TRANSFER_OUT',
    'ADJUSTMENT',
    'DAMAGE'
);

CREATE TYPE return_status AS ENUM (
    'REQUESTED',
    'APPROVED',
    'RECEIVED',
    'COMPLETED',
    'REJECTED'
);

CREATE TYPE returned_item_condition AS ENUM (
    'NEW',
    'USED',
    'DAMAGED',
    'DEFECTIVE'
);


-- ============================================================
-- PRODUCT CATALOG
-- ============================================================

CREATE TABLE category (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    parent_id       BIGINT NULL,
    name            VARCHAR(120) NOT NULL,

    CONSTRAINT uq_category_name
        UNIQUE (parent_id, name),

    CONSTRAINT fk_category_parent
        FOREIGN KEY (parent_id)
        REFERENCES category(id)
        ON DELETE RESTRICT
);

CREATE TABLE supplier (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            VARCHAR(200) NOT NULL,
    tax_id          VARCHAR(30),
    email           VARCHAR(255),
    phone           VARCHAR(50),
    status          BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_supplier_tax_id
        UNIQUE (tax_id)
);

CREATE TABLE product (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku             VARCHAR(80) NOT NULL,
    name            VARCHAR(255) NOT NULL,
    brand           VARCHAR(120) NOT NULL,
    model           VARCHAR(150),
    category_id     BIGINT NOT NULL,
    description     TEXT,

    unit            VARCHAR(20) NOT NULL DEFAULT 'UNIT',

    cost            NUMERIC(14,2) NOT NULL DEFAULT 0,
    price           NUMERIC(14,2) NOT NULL,
    tax_rate        NUMERIC(5,4) NOT NULL DEFAULT 0.1900,

    track_serial    BOOLEAN NOT NULL DEFAULT FALSE,

    status          product_status NOT NULL DEFAULT 'ACTIVE',

    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_product_sku
        UNIQUE (sku),

    CONSTRAINT fk_product_category
        FOREIGN KEY (category_id)
        REFERENCES category(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_product_cost
        CHECK (cost >= 0),

    CONSTRAINT chk_product_price
        CHECK (price >= 0),

    CONSTRAINT chk_product_tax_rate
        CHECK (tax_rate >= 0 AND tax_rate <= 1)
);

CREATE TABLE product_supplier (
    product_id          BIGINT NOT NULL,
    supplier_id         BIGINT NOT NULL,

    supplier_sku        VARCHAR(100),
    purchase_cost       NUMERIC(14,2) NOT NULL,
    lead_time_days      INTEGER NOT NULL DEFAULT 0,
    is_primary          BOOLEAN NOT NULL DEFAULT FALSE,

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
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    first_name      VARCHAR(100),
    last_name       VARCHAR(100),

    tax_id          VARCHAR(30),

    email           VARCHAR(255),
    phone           VARCHAR(50),

    address         VARCHAR(255),
    commune         VARCHAR(120),
    city            VARCHAR(120),
    region          VARCHAR(120),
    postal_code     VARCHAR(30),
    country         VARCHAR(100) NOT NULL DEFAULT 'Chile',

    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_customer_tax_id
        UNIQUE (tax_id)
);


-- ============================================================
-- SALES
-- ============================================================

CREATE TABLE sales_order (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    order_number        VARCHAR(50) NOT NULL,
    customer_id         BIGINT NULL,

    channel             order_channel NOT NULL,
    status              sales_order_status NOT NULL DEFAULT 'PENDING',

    currency            CHAR(3) NOT NULL DEFAULT 'CLP',

    subtotal            NUMERIC(14,2) NOT NULL DEFAULT 0,
    discount_amount     NUMERIC(14,2) NOT NULL DEFAULT 0,
    tax_amount          NUMERIC(14,2) NOT NULL DEFAULT 0,
    shipping_amount     NUMERIC(14,2) NOT NULL DEFAULT 0,
    total_amount        NUMERIC(14,2) NOT NULL DEFAULT 0,

    -- Snapshot de los datos del cliente al momento de la venta.
    customer_name       VARCHAR(255),
    customer_tax_id     VARCHAR(30),
    customer_email      VARCHAR(255),
    customer_phone      VARCHAR(50),

    -- Snapshot de la dirección utilizada para esta venta.
    shipping_address    VARCHAR(255),
    shipping_commune    VARCHAR(120),
    shipping_city       VARCHAR(120),
    shipping_region     VARCHAR(120),
    shipping_postal_code VARCHAR(30),
    shipping_country    VARCHAR(100),

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    paid_at             TIMESTAMPTZ,
    cancelled_at        TIMESTAMPTZ,

    CONSTRAINT uq_sales_order_number
        UNIQUE (order_number),

    CONSTRAINT fk_sales_order_customer
        FOREIGN KEY (customer_id)
        REFERENCES customer(id)
        ON DELETE RESTRICT,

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
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    sales_order_id      BIGINT NOT NULL,
    product_id          BIGINT NOT NULL,

    quantity            NUMERIC(14,3) NOT NULL,
    unit_price          NUMERIC(14,2) NOT NULL,
    discount_amount     NUMERIC(14,2) NOT NULL DEFAULT 0,
    tax_amount          NUMERIC(14,2) NOT NULL DEFAULT 0,

    subtotal            NUMERIC(14,2) NOT NULL,
    total               NUMERIC(14,2) NOT NULL,

    -- Costo histórico de la unidad al momento de la venta.
    unit_cost           NUMERIC(14,2) NOT NULL,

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
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    sales_order_id      BIGINT NOT NULL,

    method              payment_method NOT NULL,
    status              payment_status NOT NULL DEFAULT 'PENDING',

    amount              NUMERIC(14,2) NOT NULL,

    transaction_id      VARCHAR(150),

    paid_at             TIMESTAMPTZ,

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_payment_order
        FOREIGN KEY (sales_order_id)
        REFERENCES sales_order(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_payment_amount
        CHECK (amount > 0)
);

CREATE TABLE shipment (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    sales_order_id      BIGINT NOT NULL,

    status              shipment_status NOT NULL DEFAULT 'PENDING',

    carrier             VARCHAR(120),
    tracking_number     VARCHAR(150),

    shipping_cost       NUMERIC(14,2) NOT NULL DEFAULT 0,

    shipped_at          TIMESTAMPTZ,
    delivered_at        TIMESTAMPTZ,

    CONSTRAINT fk_shipment_order
        FOREIGN KEY (sales_order_id)
        REFERENCES sales_order(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_shipment_cost
        CHECK (shipping_cost >= 0),

    CONSTRAINT uq_shipment_tracking
        UNIQUE (tracking_number)
);


-- ============================================================
-- PURCHASING
-- ============================================================

CREATE TABLE purchase_order (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    order_number        VARCHAR(50) NOT NULL,
    supplier_id         BIGINT NOT NULL,

    status              purchase_order_status NOT NULL DEFAULT 'DRAFT',

    currency            CHAR(3) NOT NULL DEFAULT 'CLP',

    subtotal            NUMERIC(14,2) NOT NULL DEFAULT 0,
    tax_amount          NUMERIC(14,2) NOT NULL DEFAULT 0,
    total_amount        NUMERIC(14,2) NOT NULL DEFAULT 0,

    ordered_at          TIMESTAMPTZ,
    expected_at         TIMESTAMPTZ,
    received_at         TIMESTAMPTZ,

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_purchase_order_number
        UNIQUE (order_number),

    CONSTRAINT fk_purchase_order_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES supplier(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_purchase_order_amounts
        CHECK (
            subtotal >= 0
            AND tax_amount >= 0
            AND total_amount >= 0
        )
);

CREATE TABLE purchase_order_item (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    purchase_order_id   BIGINT NOT NULL,
    product_id          BIGINT NOT NULL,

    quantity            NUMERIC(14,3) NOT NULL,
    unit_cost           NUMERIC(14,2) NOT NULL,

    subtotal            NUMERIC(14,2) NOT NULL,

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
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    code                VARCHAR(50) NOT NULL,
    name                VARCHAR(150) NOT NULL,
    type                VARCHAR(50) NOT NULL,

    is_active           BOOLEAN NOT NULL DEFAULT TRUE,

    CONSTRAINT uq_warehouse_code
        UNIQUE (code)
);

CREATE TABLE goods_receipt (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    purchase_order_id   BIGINT NOT NULL,
    warehouse_id        BIGINT NOT NULL,

    status              goods_receipt_status NOT NULL DEFAULT 'RECEIVED',

    received_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_goods_receipt_purchase_order
        FOREIGN KEY (purchase_order_id)
        REFERENCES purchase_order(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_goods_receipt_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES warehouse(id)
        ON DELETE RESTRICT
);


-- ============================================================
-- INVENTORY
-- ============================================================

CREATE TABLE stock (
    product_id          BIGINT NOT NULL,
    warehouse_id        BIGINT NOT NULL,

    quantity_on_hand    NUMERIC(14,3) NOT NULL DEFAULT 0,
    quantity_reserved   NUMERIC(14,3) NOT NULL DEFAULT 0,

    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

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
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    product_id          BIGINT NOT NULL,
    warehouse_id        BIGINT NOT NULL,

    movement_type       stock_movement_type NOT NULL,

    -- Positivo = entrada
    -- Negativo = salida
    quantity            NUMERIC(14,3) NOT NULL,

    unit_cost           NUMERIC(14,2) NOT NULL DEFAULT 0,

    -- Referencia a la transacción que generó el movimiento.
    -- Se mantiene como referencia polimórfica porque puede apuntar
    -- a sales_order, goods_receipt, return_order, etc.
    reference_type      VARCHAR(50),
    reference_id        BIGINT,

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_stock_movement_product
        FOREIGN KEY (product_id)
        REFERENCES product(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_stock_movement_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES warehouse(id)
        ON DELETE RESTRICT,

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
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    return_number       VARCHAR(50) NOT NULL,

    sales_order_id      BIGINT NOT NULL,
    customer_id         BIGINT NULL,

    status              return_status NOT NULL DEFAULT 'REQUESTED',

    reason              VARCHAR(255),

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    received_at         TIMESTAMPTZ,
    completed_at        TIMESTAMPTZ,

    CONSTRAINT uq_return_order_number
        UNIQUE (return_number),

    CONSTRAINT fk_return_order_sales_order
        FOREIGN KEY (sales_order_id)
        REFERENCES sales_order(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_return_order_customer
        FOREIGN KEY (customer_id)
        REFERENCES customer(id)
        ON DELETE RESTRICT
);

CREATE TABLE return_item (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    return_order_id     BIGINT NOT NULL,
    sales_order_item_id BIGINT NOT NULL,
    product_id          BIGINT NOT NULL,

    quantity            NUMERIC(14,3) NOT NULL,

    refund_amount       NUMERIC(14,2) NOT NULL DEFAULT 0,

    condition           returned_item_condition NOT NULL,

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
        CHECK (refund_amount >= 0)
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
    WHERE is_primary = TRUE;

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
-- TRIGGERS: updated_at
-- ============================================================

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_product_updated_at
BEFORE UPDATE ON product
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_customer_updated_at
BEFORE UPDATE ON customer
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_stock_updated_at
BEFORE UPDATE ON stock
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();


-- ============================================================
-- BASIC STOCK MAINTENANCE
-- ============================================================

CREATE OR REPLACE FUNCTION apply_stock_movement()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO stock (
        product_id,
        warehouse_id,
        quantity_on_hand,
        quantity_reserved
    )
    VALUES (
        NEW.product_id,
        NEW.warehouse_id,
        NEW.quantity,
        0
    )
    ON CONFLICT (product_id, warehouse_id)
    DO UPDATE SET
        quantity_on_hand = stock.quantity_on_hand + EXCLUDED.quantity,
        updated_at = NOW();

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_apply_stock_movement
AFTER INSERT ON stock_movement
FOR EACH ROW
EXECUTE FUNCTION apply_stock_movement();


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


COMMIT;