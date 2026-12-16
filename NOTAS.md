# Analysis of the two JSON files (Open Food Facts)

## 1. Different `quantity` formats (minimum 8)

I listed **all distinct formats** appearing across both files, grouping only equivalent variations:

| # | Format | Concrete examples in the files |
|---|--------|-------------------------------|
| 1 | `"1l"` (no space, lowercase) | `"1l"` (Central Lechera Asturiana) |
| 2 | `"1 l"` (with space) | `"1 l"` (Mercadona, Pascual, Milbona, Puleva) |
| 3 | `"1 L"` (uppercase L) | `"1 L"` (Mercadona Leche desnatada Proteínas y Calcio; Milbona skimmed) |
| 4 | `"1,5 L"` / `"1,5 l"` (comma decimal) | `"1,5 L"` (Peñasanta semi-skimmed), `"1,5 l"` (Coca-Cola Original Taste) |
| 5 | `"1.5 L"` / `"1.5l"` (dot decimal) | `"1.5 L"` (7UP lime-lemon), `"1.5l"` (Guaraná Antarctica) |
| 6 | `"1,75 l"` (comma + space) | Coca-Cola Zero Sugar, Pepsi, 7up free |
| 7 | `"330 ml"` (ml with space) | Coca-Cola Zero, Sabor Original |
| 8 | `"250 ml"` / `"250cl"` (wrong unit!) | `"250 ml"` (Red Bull, Sumol Ananás); `"250cl"` (Red Bull — likely an error, should be 250 ml) |
| 9 | `"500 ml"` | Coca-Cola Cola 500 ml |
| 10 | `"350 ml"` | Coca-Cola 350 ml |
| 11 | `"1 kilo"` (mass unit, not volume) | Mercadona Leche de cabra semi-skimmed |
| 12 | `"1188 ml (12 x 99 ml)"` (multi-pack with parentheses) | Danone natural original |
| 13 | `"1.75 l"` (dot + space) | Coca-Cola Zero Sugar appears as `"1,75 l"`; dot variant elsewhere |
| 14 | **Empty `""`** | 7UP Lima Limão, 7UP 330ml, Hacendado Limonada frambuesa, Sumol Orange |
| 15 | **Key absent** (no `quantity` key at all) | Fanta Laranja, Sumol Orange, 7UP 330ml (some) |

> **Summary for Step 5 tests:** there are at least **15 distinct formats**, including: no space, with space, `l`/`L`, comma vs dot decimal, `ml` vs `cl`, `kilo` (mass), multi-pack with parentheses, empty string, and missing key. This is great for testing robust parsing.

---

## 2. Products without a name and which field the name appears in

### Products with empty or missing `product_name`

| File | Brand | Code | `product_name` | `product_name_pt` | Note |
|------|-------|------|----------------|-------------------|------|
| 2 (beverages) | Pepsi | 5601151974049 | `""` | `""` | **Both empty** |
| 2 (beverages) | Coca-Cola | 90357756 | `""` | `""` | **Both empty** |
| 2 (beverages) | 7UP | 5601151976906 | `"7 Up-lemon-lime-330ml-(agora Com -30% De A-portugal"` | **absent** | Name exists but is garbage/truncated |
| 2 (beverages) | Fanta | 5449000008763 | `"Fanta Laranja"` | **absent** | Only `product_name` |
| 2 (beverages) | Sumol | 5601045000434 | `"Sumol Orange"` | **absent** | Only `product_name` |
| 2 (beverages) | 7UP | 5601151974124 | `"Lima Limão"` | `"Lima Limão"` | OK |

**Total products with truly empty/missing name: 2** (Pepsi 5601151974049 and Coca-Cola 90357756 — both with `product_name` and `product_name_pt` empty).

### Which field does the name appear in?

- **File 1 (dairy):** all 20 products have **both** `product_name` and `product_name_es` filled. The name appears in **two fields** (`product_name` and `product_name_es`), usually identical, but sometimes different:
  - E.g. Peñasanta code `8410297010200` → `product_name: "Leche Entera"` vs `product_name_es: "Leche entera de vaca"`.
  - E.g. DIA `8480017006080` → `product_name: "Leche entera de vaca DIA"` vs `product_name_es: "Leche entera"`.
- **File 2 (beverages):** the name appears in `product_name` and/or `product_name_pt`. Several products **do not have** `product_name_pt` (Fanta, Sumol Orange, 7UP 330ml), and some have an empty `product_name_pt` even when `product_name` is filled (Coca-Cola `5449000051981` → `product_name_pt: ""`).

**Conclusion:** the name field **varies by file/language** — `product_name` is the canonical field, but `product_name_es` (file 1) and `product_name_pt` (file 2) are localized fields that may be absent or empty. A parser should fall back: `product_name` → `product_name_es` → `product_name_pt` → (empty).

---

## 3. How brands are written — are there duplicates like "Pascual"/"pascual"?

Brands come in the `brands` field as a **free-form string**, with no normalization. Observed examples:

| `brands` | Note |
|----------|------|
| `"Central Lechera Asturiana"` | Title Case |
| `"MERCADONA"` | **All uppercase** |
| `"CORPORACION ALIMENTARIA PEÑASANTA.S.A."` | Uppercase + odd punctuation (`.S.A.` without space) |
| `"CALIDAD PASCUAL S.A."` | Uppercase + `S.A.` |
| `"LACTALIS PULEVA S.L.U."` | Uppercase + `S.L.U.` |
| `"DIA RETAIL ESPAÑA S.A.U."` | Uppercase + accent |
| `"Milbona"` | Title Case |
| `"DANONE S.A."` | Uppercase |
| `"Coca-Cola"` | Title Case with hyphen |
| `"Coca-Cola, Coca-Cola"` | **Duplication inside the field itself**, comma-separated |
| `"Hacendado, Mercadona"` | **Two brands** comma-separated |
| `"Guaraná Antarctica, SUMOL + COMPAL MARCAS S.A."` | Two brands, one Title Case and one UPPERCASE |
| `"7UP"` | Uppercase + digit |
| `"Pepsi"`, `"Fanta"`, `"Sumol"`, `"Red Bull"` | Title Case |
| `""` (empty) | Product code `20944292` (Leche entera) **has no brand** |

**About "Pascual" vs "pascual" duplicates:**
- **There is no** exact `"Pascual"` / `"pascual"` pair in the two files.
- **But the equivalent phenomenon exists:** the same brand appears with **different capitalization** and with a **corporate suffix**:
  - `"CALIDAD PASCUAL S.A."` (file 1) — does not appear as standalone `"Pascual"`.
  - `"MERCADONA"` (uppercase) vs `"Mercadona"` (appears inside `"Hacendado, Mercadona"` in Title Case) → **this is a real capitalization duplicate**.
  - `"Coca-Cola"` vs `"Coca-Cola, Coca-Cola"` → duplication by repetition within the same field.
  - `"SUMOL + COMPAL MARCAS S.A."` vs `"Sumol"` → same brand with and without suffix/partner.
- **Conclusion:** yes, duplicates exist by **capitalization** (`MERCADONA` vs `Mercadona`), by **repetition** (`Coca-Cola, Coca-Cola`), and by **corporate suffix** (`CALIDAD PASCUAL S.A.` vs `Pascual`). A normalizer should: (1) lowercase, (2) strip suffixes `S.A.`, `S.L.U.`, `S.A.U.`, (3) split on commas, (4) deduplicate.

---

## 4. What `count` and `page_count` at the top contain — and the documentation tip

### Observed values

| Field | File 1 (dairy) | File 2 (beverages) |
|-------|----------------|---------------------|
| `count` | **1770** | **119** |
| `page` | 1 | 1 |
| `page_count` | **20** | **20** |
| `page_size` | 20 | 20 |
| `skip` | 0 | 0 |
| Actual number of products in `products` array | 20 | 20 |

### Interpretation

- **`count` = 1770 / 119** → this is the **total number of products matching the query** (the global total in the index), not the number returned. It is the total number of available results.
- **`page_count` = 20** → **NOT the total number of pages**. The documentation tip you quoted is correct: `page_count` here is the **number of products returned on the current page** (i.e. the effective page size), which matches `page_size` = 20 and `len(products)` = 20.
  - If `page_count` meant "total pages", with `count=1770` and `page_size=20` it should be `ceil(1770/20) = 89` pages — but the value is **20**, confirming it is the **page count** (items on this page), not the total page count.
- **`page_size` = 20** → maximum requested page size.
- **`page` = 1** → current page (1-indexed).
- **`skip` = 0** → offset (products skipped), consistent with `page=1`.