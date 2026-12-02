from pydantic import BaseModel, Field

CODE_PATTERN = r"^[A-Z]{2}-[0-9]{4}$"


class ProductCreate(BaseModel):
    code: str = Field(pattern=CODE_PATTERN)
    name: str = Field(min_length=1, max_length=100)
    price: int = Field(ge=0, le=10_000_000)
    stock: int = Field(default=0, ge=0, le=100_000)
