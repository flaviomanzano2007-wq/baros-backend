from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Producto(Base):
    __tablename__ = "productos"

    id        = Column(Integer, primary_key=True, index=True)
    nombre    = Column(String, nullable=False)
    categoria = Column(String, nullable=False)
    stock     = Column(Integer, default=0)
    minimo    = Column(Integer, default=0)
    unidad    = Column(String, default="unidades")

    # un producto puede aparecer en muchas recetas
    apariciones = relationship("RecetaIngrediente", back_populates="producto")


class RecetaIngrediente(Base):
    __tablename__ = "recetas"

    id               = Column(Integer, primary_key=True, index=True)
    nombre_coctel    = Column(String, nullable=False)
    ingrediente_id   = Column(Integer, ForeignKey("productos.id"))
    cantidad_usada   = Column(Float, nullable=False)
    unidad           = Column(String, nullable=False)

    # relación hacia el producto
    producto = relationship("Producto", back_populates="apariciones")


class Venta(Base):
    __tablename__ = "ventas"

    id             = Column(Integer, primary_key=True, index=True)
    nombre_coctel  = Column(String, nullable=False)
    cantidad       = Column(Integer, default=1)
    precio_total   = Column(Float, nullable=False)
    fecha          = Column(DateTime, default=datetime.now)