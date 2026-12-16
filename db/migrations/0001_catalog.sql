CREATE TABLE IF NOT EXISTS raw_product (
    barcode text PRIMARY KEY,
    data jsonb NOT NULL,
    downloaded_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS product (
    barcode text PRIMARY KEY REFERENCES raw_product(barcode) ON DELETE CASCADE,
    name text NOT NULL,
    brand text,
    category text NOT NULL,
    packaging_text text,
    units integer,
    unit_quantity numeric,
    base_unit text CHECK (base_unit IN ('g', 'ml', 'unit')),
    normalized_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT product_quantity_all_or_nothing CHECK (
        num_nonnulls(units, unit_quantity, base_unit) IN (0, 3)
    )
);

CREATE INDEX IF NOT EXISTS idx_product_category ON product (category);