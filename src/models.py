from pydantic import BaseModel


class Item(BaseModel):
    id: int | None = None
    name: str
    price: float
    remark: str   
    
class DeidentifyModel(BaseModel):
    text: str
