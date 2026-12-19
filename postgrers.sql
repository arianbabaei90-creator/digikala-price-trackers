CREATE TABLE digikala_product (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    sku TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
); 

CREATE TABLE price_history (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES digikala_product(id) ON DELETE CASCADE,
    price BIGINT,
    scraped_at TIMESTAMP DEFAULT NOW()
);