from typing import Optional,List
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from db import cur,conn

app = FastAPI()

class Item (BaseModel):
    name: str
    color: Optional[str] = None
    price: Optional[float] = None
    capacity: Optional[str] = None

@app.post("/items",response_model=List[Item] )

def get_items(limit: int | None = None) -> List[Item]:

    try:
        items: List[Item] = []

        cur.execute("SELECT name, color, price, capacity FROM products ORDER BY id ASC LIMIT %s ;",(limit,))
        rows = cur.fetchall()

        if not rows:
            raise HTTPException(status_code=404, detail="No Items Found")
    
        for row in rows:

            items.append(Item(name=row["name"],color=row["color"],price=row["price"],capacity=row["capacity"]))

        return items

    except Exception as e:

        conn.rollback()

        raise HTTPException(status_code=500,detail=f"DataBase Error: {str(e)}")



@app.post("/item/{id}")

def get_item(id:int) -> Item:

    try:
        item: Item
        cur.execute("SELECT name, color, price, capacity FROM products WHERE id = %s",(id,))
        row = cur.fetchone()

        if row:
            item=(Item(name=row["name"],color=row["color"],price=row["price"],capacity=row["capacity"]))
            return item
        else:
            raise HTTPException(status_code=404,detail="Not Item Found")
    except Exception as e:
        raise


@app.post('/item')

def insert_item(item: Item) -> str:

    try:

        cur.execute("INSERT INTO products (name, price, capacity, color) VALUES (%s,%s,%s,%s) RETURNING id;",(item.name, item.price, item.capacity,item.color))
        item_id=cur.fetchone()
        conn.commit()

        return f"Item added successfully{item_id}"

    except Exception as e:

        conn.rollback()
        raise HTTPException(status_code=500,detail=f"DataBase Error: {str(e)}")