from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# esto crea el archivo baros.db en tu carpeta
RUTA_BASE_DE_DATOS = "sqlite:///baros.db"

# el motor es el que maneja la conexión real
engine = create_engine(
    RUTA_BASE_DE_DATOS,
    connect_args={"check_same_thread": False}
)

# la sesión es como una conversación con la base de datos
# cada request del frontend abre una sesión y la cierra al terminar
SessionLocal = sessionmaker(bind=engine)

# clase base que van a heredar todos nuestros modelos
class Base(DeclarativeBase):
    pass