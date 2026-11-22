from pydantic import (
    BaseModel, Field, EmailStr, field_validator, PositiveFloat, AwareDatetime
    )
from database.models import InvoiceStatus, AutonomousCommunity, PaymentMethod
from schwifty import IBAN
from datetime import date as date_type
from typing import Annotated
from pydantic import AfterValidator


def _not_in_the_past(value: date_type) -> date_type:
    if value < date_type.today():
        raise ValueError("La fecha debe ser hoy o una fecha futura")

    return value


def _not_in_the_future(value: date_type) -> date_type:
    if value > date_type.today():
        raise ValueError("La fecha debe ser hoy o una fecha pasada")
    return value

TodayOrFutureDate = Annotated[date_type, AfterValidator(_not_in_the_past)]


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

#---------------------------------------------------------------------------------------------------------------------#
                                            ### MY COMPANY ### 
#---------------------------------------------------------------------------------------------------------------------#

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

#---------------------------------------------------------------------------------------------------------------------#
                                            ### USER ### 
#---------------------------------------------------------------------------------------------------------------------#

class UserIN(BaseModel):
    
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    hashed_password: str = Field(min_length=8, max_length=255)
    status: bool = True

#---------------------------------------------------------------------------------------------------------------------#
                                            ### CLIENT ### 
#---------------------------------------------------------------------------------------------------------------------#

class ClientIN(CompanyData):

    notes : str|None = Field(default=None, max_length=255)
    
#---------------------------------------------------------------------------------------------------------------------#
                                            ### PRODUCT ### 
#---------------------------------------------------------------------------------------------------------------------#

class ProductIN(BaseModel):
    
    name: str = Field(max_length=255)
    price: PositiveFloat
    description: str|None = Field(default=None, max_length=255)

#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ITEM ### 
#---------------------------------------------------------------------------------------------------------------------#

class InvoiceItemIN(BaseModel):

    product_id: int
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)
    total: float = Field(ge=0)

#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ### 
#---------------------------------------------------------------------------------------------------------------------#

class InvoiceIN(BaseModel):
    
    invoice_number: str|None = None
    client_id: int
    date: TodayOrFutureDate
    due_date: TodayOrFutureDate|None = None
    subtotal: float
    iva: float
    discount: float | None = None
    payment_method: PaymentMethod
    total: float
    status: InvoiceStatus|None = InvoiceStatus.ALBARAN
    items: list[InvoiceItemIN]

#---------------------------------------------------------------------------------------------------------------------#
                                            ### JOB ### 
#---------------------------------------------------------------------------------------------------------------------#

class JobIN(BaseModel):
    client_id: int
    date: TodayOrFutureDate
    budget: float | None = None
    notes: str | None = ""
    done: bool = False

#---------------------------------------------------------------------------------------------------------------------#
                                            ### OPERATION ### 
#---------------------------------------------------------------------------------------------------------------------#

class OperationIN(BaseModel):
    date: AwareDatetime
    #user_id: int
    description: dict