from pydantic import BaseModel


class Item(BaseModel):
    id: int | None = None
    name: str
    price: float
    remark: str   
    
class DeidentifyModel(BaseModel):
    text: str


class PiiEntity(BaseModel):
    type: str
    start: int  # position in the original text
    end: int
    score: float


class PiiDeidentifyResponse(BaseModel):
    text: str  # original text with each value replaced by <TYPE>
    entities: list[PiiEntity]