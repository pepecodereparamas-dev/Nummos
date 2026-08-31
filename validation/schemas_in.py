from pydantic import BaseModel, Field, EmailStr, PastDatetime, FutureDatetime, field_validator, PositiveFloat
from database.models import InvoiceStatus, AutonomousCommunity
from schwifty import IBAN


class CompanyData(BaseModel):
    name: str = Field(max_length=255)
    street: str = Field(max_length=100)
    number: str|None = Field(default="S/N", max_length=25)
    floor: str|None = Field(default=None, max_length=25)
    door: str|None = Field(default=None, max_length=25)
    city: str = Field(max_length=100)
    postal_code: str = Field(pattern=r"^\d{5}$")
    community: AutonomousCommunity
    phone_number: str = Field(pattern=r"^[6-9]\d{8}$")
    email: EmailStr
    nif: str = Field(pattern=r"^([A-Za-z]\d{8}|\d{8}[A-Za-z])$")


class MyCompanyIN(CompanyData):  

    logo_dir : str|None = Field(default=None, max_length=255)
    iban : str|None = None

    @field_validator("iban")
    @classmethod
    def validate_iban(cls, iban: str|None):
        if iban is None:
            return None
        
        try:
            IBAN(iban)

        except ValueError as e:
            raise e

        return iban



class UserIN(BaseModel):
    
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(min_length=8, max_length=255)
    status: bool = True



class ClientIN(CompanyData):

    notes : str|None = Field(default=None, max_length=255)
    


class ProductIN(BaseModel):
    
    name: str = Field(max_length=255)
    price: PositiveFloat
    description: str|None = Field(default=None, max_length=255)



class InvoiceItemIN(BaseModel):

    product_id: int
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)
    total: float = Field(ge=0)


class InvoiceIN(BaseModel):
    
    invoice_number: str = Field(pattern=r"^F\d{9}$")
    client_id: int
    date: PastDatetime
    due_date: FutureDatetime
    subtotal: float
    iva: float
    total: float
    status: InvoiceStatus|None = InvoiceStatus.ALBARAN
    items: list[InvoiceItemIN]