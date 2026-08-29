from pydantic import BaseModel, ConfigDict
from database.models import AutonomousCommunity, InvoiceStatus
from datetime import datetime

class CompanyDataOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    street: str
    number: str
    floor: str | None
    door: str | None
    city: str
    postal_code: str
    community: AutonomousCommunity
    phone_number: str
    email: str
    nif: str


class MyCompanyOUT(CompanyDataOUT):
    logo_dir: str
    iban: str | None


class ClientOUT(CompanyDataOUT):
    notes: str|None


class UserOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    status: bool


class ProductOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: float
    description: str|None


class InvoiceItemOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    quantity: int
    unit_price: float
    total: float
    


class InvoiceOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_number: str
    company: MyCompanyOUT
    client: ClientOUT
    date: datetime
    due_date: datetime
    subtotal: float
    iva: float
    total: float
    status: InvoiceStatus
    items: list[InvoiceItemOUT]