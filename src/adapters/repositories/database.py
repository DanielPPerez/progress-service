# src/adapters/repositories/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config import settings
from .base import Base

# Crear el motor de conexión
engine = create_engine(settings.get_db_url())

# Fábrica de sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Dependencia de FastAPI para obtener una sesión de base de datos."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Inicializa las tablas en la base de datos."""
    Base.metadata.create_all(bind=engine)

