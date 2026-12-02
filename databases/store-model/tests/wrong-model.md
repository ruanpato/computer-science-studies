# A model with mistakes

The test reads this file in place of model.md, and the program has to find what is wrong in it: an entity that no
table has, a product without a price, customers who must have ordered, and tables that are missing.

```mermaid
erDiagram
    customer ||--|{ purchase_order : "places"
    product ||--o{ purchase_order : "is in"
    address ||--o{ purchase_order : "receives"
    customer {
        SERIAL customer_code PK
        VARCHAR(50) name
        VARCHAR(30) email UK
        VARCHAR(30) password
        BIGINT cpf UK
    }
    product {
        INTEGER product_code PK
        VARCHAR(100) name
        VARCHAR(400) description
        VARCHAR(15) color
        INTEGER stock
        VARCHAR(10) weight
        VARCHAR(15) category
        VARCHAR(20) brand
        CHAR(1) promotion
        VARCHAR(40) img_list
        VARCHAR(40) img_promo
    }
    address {
        SERIAL address_id PK
        INTEGER postal_code
        VARCHAR(50) street
        VARCHAR(5) number
        VARCHAR(20) city
        VARCHAR(20) state
    }
    purchase_order {
        SERIAL order_id PK
        DATE purchase_date
        DATE delivery_date
        REAL final_value
    }
    mother_in_law {
        INTEGER complaint_id PK
    }
```

```mermaid
erDiagram
    place ||--o{ address : "has"
    place {
        INTEGER postal_code PK
        VARCHAR(20) city
        VARCHAR(20) state
    }
    address {
        SERIAL address_id PK
        INTEGER postal_code
        VARCHAR(50) street
        VARCHAR(5) number
    }
```
