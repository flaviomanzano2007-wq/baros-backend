# schemas.py — define la forma exacta de los datos que entran y salen de la API

from pydantic import BaseModel
from typing import Optional

# datos que el frontend manda para CREAR un producto
class ProductoCrear(BaseModel):
    nombre:    str
    categoria: str
    stock:     int
    minimo:    int
    unidad:    str

# datos que el frontend manda para EDITAR (todos opcionales)
class ProductoEditar(BaseModel):
    nombre:    Optional[str] = None
    categoria: Optional[str] = None
    stock:     Optional[int] = None
    minimo:    Optional[int] = None
    unidad:    Optional[str] = None

# datos que la API devuelve al frontend
class ProductoRespuesta(BaseModel):
    id:        int
    nombre:    str
    categoria: str
    stock:     int
    minimo:    int
    unidad:    str
    estado:    str

    # esto permite que Pydantic lea objetos de SQLAlchemy directamente
    model_config = {"from_attributes": True}

# schema para registrar una venta
class VentaCrear(BaseModel):
    nombre_coctel: str
    cantidad:      int
    precio_total:  float

# schema de respuesta de venta
class VentaRespuesta(BaseModel):
    id:            int
    nombre_coctel: str
    cantidad:      int
    precio_total:  float
    fecha:         str

    model_config = {"from_attributes": True}