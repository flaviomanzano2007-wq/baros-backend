from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
import models
import schemas

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def calcular_estado(stock: int, minimo: int) -> str:
    if stock == 0:
        return "critical"
    elif stock <= minimo:
        return "warn"
    return "ok"


# ── INVENTARIO ────────────────────────────────────────────

@app.get("/inventario")
def obtener_inventario(db: Session = Depends(get_db)):
    productos = db.query(models.Producto).all()

    resultado = []
    for p in productos:
        resultado.append({
            "id":        p.id,
            "nombre":    p.nombre,
            "categoria": p.categoria,
            "stock":     p.stock,
            "minimo":    p.minimo,
            "unidad":    p.unidad,
            "estado":    calcular_estado(p.stock, p.minimo),
        })

    return resultado


@app.post("/inventario")
def agregar_producto(producto: schemas.ProductoCrear, db: Session = Depends(get_db)):
    nuevo = models.Producto(**producto.model_dump())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return {"mensaje": "Producto agregado", "id": nuevo.id}


@app.put("/inventario/{id}")
def editar_producto(id: int, datos: schemas.ProductoEditar, db: Session = Depends(get_db)):
    producto = db.query(models.Producto).filter(models.Producto.id == id).first()

    if producto is None:
        return {"error": "Producto no encontrado"}

    # actualizar solo los campos que llegaron (los que no son None)
    cambios = datos.model_dump(exclude_none=True)
    for campo, valor in cambios.items():
        setattr(producto, campo, valor)

    db.commit()
    db.refresh(producto)
    return {"mensaje": "Producto actualizado", "id": producto.id}


@app.delete("/inventario/{id}")
def eliminar_producto(id: int, db: Session = Depends(get_db)):
    producto = db.query(models.Producto).filter(models.Producto.id == id).first()

    if producto is None:
        return {"error": "Producto no encontrado"}

    db.delete(producto)
    db.commit()
    return {"mensaje": "Producto eliminado"}

# ── VENTAS ────────────────────────────────────────────────

@app.post("/ventas")
def registrar_venta(venta: schemas.VentaCrear, db: Session = Depends(get_db)):

    # 1. buscar los ingredientes de este cóctel
    ingredientes = db.query(models.RecetaIngrediente).filter(
        models.RecetaIngrediente.nombre_coctel == venta.nombre_coctel
    ).all()

    if not ingredientes:
        return {"error": f"No existe receta para '{venta.nombre_coctel}'"}

    # 2. descontar del stock por cada ingrediente
    for ing in ingredientes:
        producto = db.query(models.Producto).filter(
            models.Producto.id == ing.ingrediente_id
        ).first()

        if producto:
            consumo_ml = ing.cantidad_usada * venta.cantidad

            # convertir según la unidad del producto
            if producto.unidad == "botellas":
                # una botella estándar = 750ml
                consumo_final = consumo_ml / 750
            elif producto.unidad == "latas":
                # una lata estándar = 355ml
                consumo_final = consumo_ml / 355
            else:
                # ml, g, unidades — descontar directo
                consumo_final = consumo_ml

            # restar y no bajar de 0
            producto.stock = max(0, producto.stock - consumo_final)

    # 3. guardar la venta
    nueva_venta = models.Venta(
        nombre_coctel = venta.nombre_coctel,
        cantidad      = venta.cantidad,
        precio_total  = venta.precio_total,
    )
    db.add(nueva_venta)
    db.commit()
    db.refresh(nueva_venta)

    return {
        "mensaje":      "Venta registrada",
        "id":           nueva_venta.id,
        "nombre_coctel": nueva_venta.nombre_coctel,
        "cantidad":     nueva_venta.cantidad,
        "precio_total": nueva_venta.precio_total,
    }


@app.get("/ventas")
def obtener_ventas(db: Session = Depends(get_db)):
    ventas = db.query(models.Venta).all()
    return [
        {
            "id":            v.id,
            "nombre_coctel": v.nombre_coctel,
            "cantidad":      v.cantidad,
            "precio_total":  v.precio_total,
            "fecha":         v.fecha.strftime("%Y-%m-%d %H:%M"),
        }
        for v in ventas
    ]

# ── DASHBOARD ─────────────────────────────────────────────

@app.get("/dashboard")
def obtener_dashboard(db: Session = Depends(get_db)):
    from sqlalchemy import func
    from datetime import date

    # ventas de hoy
    hoy = date.today()
    ventas_hoy = db.query(models.Venta).filter(
        func.date(models.Venta.fecha) == hoy
    ).all()

    total_hoy      = sum(v.precio_total for v in ventas_hoy)
    cantidad_hoy   = sum(v.cantidad for v in ventas_hoy)

    # top cocteles de hoy
    conteo = {}
    for v in ventas_hoy:
        conteo[v.nombre_coctel] = conteo.get(v.nombre_coctel, 0) + v.cantidad
    top = sorted(conteo.items(), key=lambda x: x[1], reverse=True)[:5]

    # productos criticos
    productos = db.query(models.Producto).all()
    criticos  = [p for p in productos if p.stock == 0 or p.stock <= p.minimo]

    return {
        "total_hoy":    round(total_hoy, 2),
        "cantidad_hoy": cantidad_hoy,
        "top_cocteles": [{"nombre": n, "cantidad": c} for n, c in top],
        "criticos":     len([p for p in productos if p.stock == 0 or p.stock < p.minimo]),
        "en_atencion":  len([p for p in productos if p.stock == p.minimo]),
    }


@app.get("/estadisticas")
def obtener_estadisticas(db: Session = Depends(get_db)):
    from sqlalchemy import func

    ventas = db.query(models.Venta).all()

    # agrupar por coctel
    conteo = {}
    ingresos = {}
    for v in ventas:
        conteo[v.nombre_coctel]   = conteo.get(v.nombre_coctel, 0) + v.cantidad
        ingresos[v.nombre_coctel] = ingresos.get(v.nombre_coctel, 0) + v.precio_total

    # agrupar por hora
    por_hora = {}
    for v in ventas:
        hora = v.fecha.hour
        por_hora[hora] = por_hora.get(hora, 0) + v.cantidad

    total_ingresos = sum(v.precio_total for v in ventas)
    total_vendidos = sum(v.cantidad for v in ventas)

    return {
        "total_ingresos": round(total_ingresos, 2),
        "total_vendidos": total_vendidos,
        "por_coctel":     [{"nombre": k, "cantidad": v, "ingresos": round(ingresos[k], 2)} for k, v in sorted(conteo.items(), key=lambda x: x[1], reverse=True)],
        "por_hora":       [{"hora": k, "cantidad": v} for k, v in sorted(por_hora.items())],
    }

@app.get("/pedidos")
def obtener_pedidos(db: Session = Depends(get_db)):
    productos = db.query(models.Producto).all()

    pedidos = []
    for p in productos:
        if p.stock >= p.minimo:
            continue

        # cuánto falta para llegar al doble del mínimo
        cantidad_sugerida = (p.minimo * 2) - p.stock

        if p.stock == 0:
            prioridad = "alta"
        elif p.stock < p.minimo:
            prioridad = "media"
        else:
            prioridad = "baja"

        pedidos.append({
            "id":               p.id,
            "producto":         p.nombre,
            "categoria":        p.categoria,
            "stock_actual":     p.stock,
            "minimo":           p.minimo,
            "cantidad_sugerida": cantidad_sugerida,
            "unidad":           p.unidad,
            "prioridad":        prioridad,
        })

    # ordenar por prioridad: alta primero
    orden = {"alta": 0, "media": 1, "baja": 2}
    pedidos.sort(key=lambda x: orden[x["prioridad"]])

    return pedidos