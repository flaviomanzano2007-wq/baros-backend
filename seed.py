# seed.py — datos iniciales de BarOS
# correr con: python seed.py

from database import engine, SessionLocal, Base
import models

Base.metadata.create_all(bind=engine)

db = SessionLocal()

# ── PRODUCTOS ─────────────────────────────────────────────
productos_data = [
    {"nombre": "Ron Añejo Zacapa",  "categoria": "Destilados", "stock": 3,   "minimo": 2,   "unidad": "botellas"},
    {"nombre": "Vodka Absolut",     "categoria": "Destilados", "stock": 1,   "minimo": 3,   "unidad": "botellas"},
    {"nombre": "Gin Hendricks",     "categoria": "Destilados", "stock": 4,   "minimo": 2,   "unidad": "botellas"},
    {"nombre": "Tequila Patrón",    "categoria": "Destilados", "stock": 2,   "minimo": 2,   "unidad": "botellas"},
    {"nombre": "Jugo de Limón",     "categoria": "Jugos",      "stock": 800, "minimo": 500, "unidad": "ml"},
    {"nombre": "Jarabe Simple",     "categoria": "Siropes",    "stock": 200, "minimo": 300, "unidad": "ml"},
    {"nombre": "Menta Fresca",      "categoria": "Botánicos",  "stock": 30,  "minimo": 20,  "unidad": "g"},
    {"nombre": "Angostura Bitters", "categoria": "Amargos",    "stock": 1,   "minimo": 1,   "unidad": "botellas"},
    {"nombre": "Agua Tónica",       "categoria": "Mixers",     "stock": 24,  "minimo": 12,  "unidad": "latas"},
    {"nombre": "Maracuyá",          "categoria": "Frutas",     "stock": 5,   "minimo": 10,  "unidad": "unidades"},
]

if db.query(models.Producto).count() == 0:
    for datos in productos_data:
        db.add(models.Producto(**datos))
    db.commit()
    print(f"{len(productos_data)} productos cargados.")
else:
    print("Productos ya cargados, saltando.")

# ── RECETAS ───────────────────────────────────────────────
# cada entrada es: (nombre_coctel, nombre_producto, cantidad, unidad)
recetas_data = [
    ("Mojito", "Ron Añejo Zacapa",  45,  "ml"),
    ("Mojito", "Jugo de Limón",     30,  "ml"),
    ("Mojito", "Jarabe Simple",     15,  "ml"),
    ("Mojito", "Menta Fresca",      8,   "g"),

    ("Negroni", "Gin Hendricks",    30,  "ml"),
    ("Negroni", "Jugo de Limón",    30,  "ml"),

    ("Margarita", "Tequila Patrón", 45,  "ml"),
    ("Margarita", "Jugo de Limón",  30,  "ml"),
    ("Margarita", "Jarabe Simple",  15,  "ml"),

    ("Gin Tonic", "Gin Hendricks",  45,  "ml"),
    ("Gin Tonic", "Agua Tónica",    150, "ml"),
]

if db.query(models.RecetaIngrediente).count() == 0:
    for nombre_coctel, nombre_producto, cantidad, unidad in recetas_data:

        # buscar el id del producto por nombre
        producto = db.query(models.Producto).filter(
            models.Producto.nombre == nombre_producto
        ).first()

        if producto:
            db.add(models.RecetaIngrediente(
                nombre_coctel  = nombre_coctel,
                ingrediente_id = producto.id,
                cantidad_usada = cantidad,
                unidad         = unidad,
            ))
        else:
            print(f"  Producto no encontrado: {nombre_producto}")

    db.commit()
    print(f"{len(recetas_data)} ingredientes de recetas cargados.")
else:
    print("Recetas ya cargadas, saltando.")

db.close()
print("Listo.")