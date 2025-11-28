from fastapi import APIRouter, HTTPException
from typing import List, Optional

import psycopg2.extras
from .models import Item, ItemUpdate
from db import conn

router = APIRouter()

@router.post("/items", response_model=List[Item])
def get_items(limit: Optional[int] = None):
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT id, name, color, price, capacity FROM products ORDER BY id ASC LIMIT %s;", (limit,))
            rows = cur.fetchall()
            if not rows:
                raise HTTPException(status_code=404, detail="No Items Found")
            
            return [Item(**row) for row in rows]
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")

@router.post("/items/{id}", response_model=Item)
def get_item(id: int):
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT id, name, color, price, capacity FROM products WHERE id = %s", (id,))
            row = cur.fetchone()
            if row:
                return Item(**row)
        raise HTTPException(status_code=404, detail="Item Not Found")
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")

@router.post("/items/create", response_model=str)
def insert_item(item: Item):
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                "INSERT INTO products (name, price, capacity, color) VALUES (%s, %s, %s, %s) RETURNING id;",
                (item.name, item.price, item.capacity, item.color)
            )
            item_id = cur.fetchone()
            if item_id is None:
                raise HTTPException(status_code=400, detail="Failed to insert item")
            conn.commit()
            return f"Item added successfully: {item_id['id']}"
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")
    
@router.post("/items/update/{id}", response_model=str)
def update_item(id: int, item: ItemUpdate):
    try:
        # Build dynamic SET clause from provided fields only
        changes = item.model_dump(exclude_unset=True)
        if not changes:
            raise HTTPException(status_code=400, detail="No fields provided for update")

        set_clauses = []
        params = []

        for col, val in changes.items():
            set_clauses.append(f"{col} = %s")
            params.append(val)

        params.append(id)
        sql = f"UPDATE products SET {', '.join(set_clauses)} WHERE id = %s RETURNING id;"

        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, tuple(params))
            updated_id = cur.fetchone()
            if updated_id is None:
                raise HTTPException(status_code=404, detail="Item Not Found")
            conn.commit()
            return f"Item updated successfully: {updated_id['id']}"
    except HTTPException:
        # re-raise HTTPExceptions we intentionally raised
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")