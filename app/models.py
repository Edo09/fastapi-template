from typing import Optional
from pydantic import BaseModel

class Item(BaseModel):
    id: int | None = None
    name: str
    color: str | None = None
    price: float | None = None
    capacity: str | None = None

class ItemUpdate(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None
    price: Optional[float] = None
    capacity: Optional[str] = None