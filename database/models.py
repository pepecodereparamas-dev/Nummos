from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, Integer, Float, Date, Boolean, Enum as SQLEnum
from enum import Enum
from datetime import datetime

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


class MyCompany(Base):
    __tablename__ = "my_company"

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
    email : Mapped[str] = mapped_column(String(50), nullable=False)
    nif : Mapped[str] = mapped_column(String(9), nullable=False)
    logo_dir : Mapped[str|None] = mapped_column(String(255), nullable=True)
    iban : Mapped[str|None] = mapped_column(String(255), nullable=True)


class User(Base):
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    name : Mapped[str] = mapped_column(String(100), nullable=False)
    email : Mapped[str] = mapped_column(String(100), nullable=False)
    hashed_password : Mapped[str] = mapped_column(String(255), nullable=False)
    status : Mapped[bool] = mapped_column(Boolean, nullable=False)


class Client(Base):
    __tablename__ = "clients"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    name : Mapped[str] = mapped_column(String(255), nullable=False)
    street : Mapped[str] = mapped_column(String(100), nullable=False)
    number : Mapped[str] = mapped_column(String(25), default="S/N")
    floor : Mapped[str|None] = mapped_column(String(25), nullable=True)
    door : Mapped[str|None] = mapped_column(String(25), nullable=True)
    city : Mapped[str] = mapped_column(String(100), nullable=False)
    postal_code : Mapped[str] = mapped_column(String(5), nullable=False)
    community : Mapped[AutonomousCommunity] = mapped_column(SQLEnum(AutonomousCommunity), nullable=False)
    phone_number : Mapped[str] = mapped_column(String(9), nullable=False)
    email : Mapped[str] = mapped_column(String(50), nullable=False)
    nif : Mapped[str] = mapped_column(String(9), nullable=False)
    logo_dir : Mapped[str|None] = mapped_column(String(255), nullable=True)
    notes : Mapped[str|None] = mapped_column(String(255), nullable=True)

    invoices : Mapped[list["Invoice"]] = relationship(back_populates="client")


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    description : Mapped[str|None] = mapped_column(String(255), nullable=True)


class Invoice(Base):
    __tablename__ = "invoices"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_number : Mapped[str] = mapped_column(String(10), nullable=False)
    client_id : Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    date : Mapped[datetime] = mapped_column(Date, nullable=False)
    due_date : Mapped[datetime] = mapped_column(Date, nullable=False)
    subtotal : Mapped[float] = mapped_column(Float, nullable=False)
    iva : Mapped[float] = mapped_column(Float, nullable=False) # 21%
    total : Mapped[float] = mapped_column(Float, nullable=False)
    status : Mapped[InvoiceStatus] = mapped_column(SQLEnum(InvoiceStatus), default=InvoiceStatus.ALBARAN)

    items : Mapped[list["InvoiceItem"]] = relationship(back_populates="invoice")
    client : Mapped["Client"] = relationship(back_populates="invoices")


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