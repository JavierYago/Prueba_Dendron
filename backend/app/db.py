from sqlalchemy import JSON, Float, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass

class FincaDB(Base):
    __tablename__ = "fincas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(200))
    crs: Mapped[str] = mapped_column(String(50))
    superficie_ha: Mapped[float] = mapped_column(Float)
    geometria: Mapped[dict] = mapped_column(JSON)
    capa_estado: Mapped[str] = mapped_column(String(10))
    capa_motivo: Mapped[str | None] = mapped_column(String(500), nullable=True)
    capa_parcelas: Mapped[list] = mapped_column(JSON)

def crear_tablas() -> None:
    Base.metadata.create_all(engine)