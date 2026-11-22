from sqlalchemy.orm import (
    DeclarativeBase, Mapped, mapped_column, relationship
    )
from sqlalchemy import (
    ForeignKey, String, Integer, Float, DateTime,
    Date, Boolean, JSON, event, Enum as SQLEnum
    )
from enum import Enum
from datetime import datetime, date


class PaymentMethod(Enum):
    CASH = "Efectivo"
    CARD = "Tarjeta"
    TRANSFER = "Transferencia bancaria"
    BIZUM = "Bizum"


class InvoiceStatus(Enum):
    PAGADA = "Pagada"
    IMPAGADA = "Impagada"
    PENDIENTE = "Pendiente"
    ALBARAN = "Albarán"


class AutonomousCommunity(Enum):
    ANDALUCIA = "Andalucía"
    ARAGON = "Aragón"
    ASTURIAS = "Asturias"
    BALEARES = "Islas Baleares"
    CANARIAS = "Islas Canarias"
    CANTABRIA = "Cantabria"
    CASTILLA_LA_MANCHA = "Castilla-La Mancha"
    CASTILLA_Y_LEON = "Castilla y León"
    CATALUNA = "Cataluña"
    EXTREMADURA = "Extremadura"
    GALICIA = "Galicia"
    MADRID = "Madrid"
    MURCIA = "Murcia"
    NAVARRA = "Navarra"
    PAIS_VASCO = "País Vasco"
    RIOJA = "La Rioja"
    VALENCIA = "Comunidad Valenciana"
    CEUTA = "Ceuta"
    MELILLA = "Melilla"


class Base(DeclarativeBase):
    pass



class Company(Base):
    __abstract__ = True

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    name : Mapped[str] = mapped_column(String(100), nullable=False)
    street : Mapped[str] = mapped_column(String(100), nullable=False)
    number : Mapped[str] = mapped_column(String(25), default="S/N")
    floor : Mapped[str|None] = mapped_column(String(25), nullable=True)
    door : Mapped[str|None] = mapped_column(String(25), nullable=True)
    city : Mapped[str] = mapped_column(String(100), nullable=False)
    postal_code : Mapped[str] = mapped_column(String(5), nullable=False)
    community : Mapped[AutonomousCommunity] = mapped_column(SQLEnum(AutonomousCommunity), nullable=False)
    phone_number : Mapped[str] = mapped_column(String(9), nullable=False)
    email : Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    nif : Mapped[str] = mapped_column(String(9), nullable=False, unique=True)

#---------------------------------------------------------------------------------------------------------------------#
                                            ### MY COMPANY ### 
#---------------------------------------------------------------------------------------------------------------------#

class MyCompany(Company):
    __tablename__ = "my_company"

    logo_dir : Mapped[str|None] = mapped_column(String(255), nullable=True)
    iban : Mapped[str|None] = mapped_column(String(255), nullable=True)

#---------------------------------------------------------------------------------------------------------------------#
                                            ### USER ### 
#---------------------------------------------------------------------------------------------------------------------#
'''
class User(Base):
        __tablename__ = "users"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    name : Mapped[str] = mapped_column(String(100), nullable=False)
    email : Mapped[str] = mapped_column(String(100), nullable=False)
    hashed_password : Mapped[str] = mapped_column(String(255), nullable=False)
    status : Mapped[bool] = mapped_column(Boolean, nullable=False)
    failed_attempts : Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    locked_until : Mapped[datetime | None] = mapped_column(nullable=True)

    operations: Mapped[list["Operation"]] = relationship(back_populates="user") 
'''
#---------------------------------------------------------------------------------------------------------------------#
                                            ### CLIENT ### 
#---------------------------------------------------------------------------------------------------------------------#

class Client(Company):
    __tablename__ = "clients"

    notes : Mapped[str|None] = mapped_column(String(255), nullable=True)

    invoices : Mapped[list["Invoice"]] = relationship(back_populates="client")
    jobs: Mapped[list["Job"]] = relationship(back_populates="client")

#---------------------------------------------------------------------------------------------------------------------#
                                            ### PRODUCT ### 
#---------------------------------------------------------------------------------------------------------------------#

class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    description : Mapped[str|None] = mapped_column(String(255), nullable=True)

#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ### 
#---------------------------------------------------------------------------------------------------------------------#

class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_number: Mapped[str] = mapped_column(String(10), nullable=True) #really not null, autogenerated, but needs null first
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    date: Mapped[datetime] = mapped_column(Date, nullable=False)
    due_date: Mapped[datetime|None] = mapped_column(Date, nullable=True)
    subtotal: Mapped[float] = mapped_column(Float, nullable=False)
    iva: Mapped[float] = mapped_column(Float, nullable=False) # 21%
    discount: Mapped[float] = mapped_column(Float, nullable=True)
    payment_method: Mapped[PaymentMethod] = mapped_column(SQLEnum(PaymentMethod), default=PaymentMethod.CASH)
    total: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[InvoiceStatus] = mapped_column(SQLEnum(InvoiceStatus), default=InvoiceStatus.ALBARAN)

    items: Mapped[list["InvoiceItem"]] = relationship(back_populates="invoice", cascade="all, delete-orphan")
    client: Mapped["Client"] = relationship(back_populates="invoices")

#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ITEM ### 
#---------------------------------------------------------------------------------------------------------------------#

class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id : Mapped[int] = mapped_column(primary_key=True)
    invoice_id : Mapped[int] = mapped_column(ForeignKey("invoices.id"), nullable=False)
    product_id : Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False)
    quantity : Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price : Mapped[float] = mapped_column(Float, nullable=False)
    total : Mapped[float] = mapped_column(Float, nullable=False)
    
    invoice : Mapped["Invoice"] = relationship(back_populates="items")
    product : Mapped["Product"] = relationship() 

#---------------------------------------------------------------------------------------------------------------------#
                                            ### JOB ### 
#---------------------------------------------------------------------------------------------------------------------#

class Job(Base):
    __tablename__ = "jobs"

    id : Mapped[int] = mapped_column(primary_key=True)
    date : Mapped[datetime] = mapped_column(Date, nullable=False)
    budget: Mapped[float] = mapped_column(Float, nullable=True)
    client_id : Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    notes : Mapped[str|None] = mapped_column(String(255), nullable=True)
    done: Mapped[bool] = mapped_column(Boolean, nullable=False)

    client : Mapped["Client"] = relationship(back_populates="jobs")

#---------------------------------------------------------------------------------------------------------------------#
                                            ### OPERATION ### 
#---------------------------------------------------------------------------------------------------------------------#

class Operation(Base):
    __tablename__ = "operations"

    id : Mapped[int] = mapped_column(primary_key=True)
    date : Mapped[datetime] = mapped_column(DateTime, nullable=False)
    #user_id : Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    description : Mapped[dict] = mapped_column(JSON, nullable=False)

    #user : Mapped["User"] = relationship(back_populates="operations")

#---------------------------------------------------------------------------------------------------------------------#

@event.listens_for(Invoice, "after_insert")
def _set_invoice_number(mapper, connection, target):
    if not target.invoice_number:
        number = "F" + date.today().strftime('%y%m%d') + f"{target.id:03d}"
        connection.execute(
            Invoice.__table__.update()
            .where(Invoice.id == target.id)
            .values(invoice_number=number)
        )


#############################TEMPORARY########################3
class User():
    pass