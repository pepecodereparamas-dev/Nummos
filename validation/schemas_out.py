from pydantic import BaseModel, ConfigDict, model_validator
from database.models import AutonomousCommunity, InvoiceStatus, PaymentMethod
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

#---------------------------------------------------------------------------------------------------------------------#
                                            ### MY COMPANY ### 
#---------------------------------------------------------------------------------------------------------------------#

class MyCompanyOUT(CompanyDataOUT):
    logo_dir: str | None
    iban: str | None

#---------------------------------------------------------------------------------------------------------------------#
                                            ### CLIENT ### 
#---------------------------------------------------------------------------------------------------------------------#

class ClientOUT(CompanyDataOUT):
    notes: str|None

#---------------------------------------------------------------------------------------------------------------------#
                                            ### USER ### 
#---------------------------------------------------------------------------------------------------------------------#

class UserOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    status: bool

#---------------------------------------------------------------------------------------------------------------------#
                                            ### PRODUCT ### 
#---------------------------------------------------------------------------------------------------------------------#

class ProductOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: float
    description: str|None

#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ### 
#---------------------------------------------------------------------------------------------------------------------#

class InvoiceItemOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    product_name: str
    quantity: int
    unit_price: float
    total: float

    @model_validator(mode="before")
    @classmethod
    def _resolve_product_name(cls, data):
        if hasattr(data, "product"):
            return {
                "id": data.id,
                "product_id": data.product_id,
                "product_name": data.product.name,
                "quantity": data.quantity,
                "unit_price": data.unit_price,
                "total": data.total,
            }
        return data

#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ITEM ### 
#---------------------------------------------------------------------------------------------------------------------#

class InvoiceOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_number: str
    client: ClientOUT
    date: datetime 
    due_date: datetime|None
    subtotal: float
    iva: float
    total: float
    payment_method: PaymentMethod
    status: InvoiceStatus
    items: list[InvoiceItemOUT]
    
#---------------------------------------------------------------------------------------------------------------------#
                                            ### JOB ### 
#---------------------------------------------------------------------------------------------------------------------#

class JobOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    date: datetime
    client: ClientOUT
    budget: float|None
    notes: str|None
    done: bool

#---------------------------------------------------------------------------------------------------------------------#
                                            ### OPERATION ### 
#---------------------------------------------------------------------------------------------------------------------#

class OperationOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    date: datetime
    #user_id: int
    description: dict