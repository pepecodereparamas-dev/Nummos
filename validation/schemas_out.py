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

#---------------------------------------------------------------------------------------------------------------------#
                                            ### MY COMPANY ### 
#---------------------------------------------------------------------------------------------------------------------#

class MyCompanyOUT(CompanyDataOUT):
    logo_dir: str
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
                                            ### INVOICE ITEM ### 
#---------------------------------------------------------------------------------------------------------------------#

class InvoiceItemOUT(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    quantity: int
    unit_price: float
    total: float
    
#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ### 
#---------------------------------------------------------------------------------------------------------------------#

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
    user_id: int
    description: dict