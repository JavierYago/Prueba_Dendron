from shapely.geometry import mapping
from sqlalchemy import select

from app.config import CATASTRO_WFS_URL
from app.db import FincaDB, SessionLocal
from app.schemas import CapaOut, FincaCreate, FincaOut, FincaResumen, ParcelaOut
from geo.catastro import parcelas_por_bbox
from geo.cruce import cruzar
from geo.crs import transformar_crs, validar_crs
from geo.geometria import cargar_wkt, superficie_m2, validar_geometria

def crear_finca(datos: FincaCreate) -> FincaOut:
    validar_crs(datos.crs)
    crs = datos.crs.strip()
    finca = cargar_wkt(datos.geometria)
    validar_geometria(finca)

    finca_4258 = transformar_crs(finca, crs, "EPSG:4258")
    superficie_ha = superficie_m2(finca_4258) / 10000

    resultado = parcelas_por_bbox(CATASTRO_WFS_URL, finca_4258.bounds)
    parcelas = []
    if resultado.estado == "ok":
        for c in cruzar(finca_4258, resultado.parcelas):
            parcelas.append(
                {
                    "refcat": c.refcat,
                    "ha_dentro": round(c.ha_dentro, 4),
                    "pct_finca": round(c.pct_finca, 2),
                    "pct_parcela": round(c.pct_parcela, 2),
                    "geometria": mapping(c.geometria),
                }
            )

    fila = FincaDB(
        nombre = datos.nombre,
        crs = crs,
        superficie_ha = round(superficie_ha, 4),
        geometria = mapping(finca_4258),
        capa_estado = resultado.estado,
        capa_motivo = resultado.motivo,
        capa_parcelas = parcelas,
    )
    with SessionLocal() as session:
        session.add(fila)
        session.commit()
        session.refresh(fila)
        return a_salida(fila)

def listar_fincas() -> list[FincaResumen]:
    with SessionLocal() as sesion:
        filas = sesion.scalars(select(FincaDB).order_by(FincaDB.id)).all()
        return [
            FincaResumen(id=f.id, nombre=f.nombre, superficie_ha=f.superficie_ha)
            for f in filas
        ]

def obtener_finca(id: int) -> FincaOut | None:
    with SessionLocal() as sesion:
        fila = sesion.get(FincaDB, id)
        return a_salida(fila) if fila else None

def a_salida(fila: FincaDB) -> FincaOut:
    parcelas = [ParcelaOut(**p) for p in fila.capa_parcelas]
    capa = CapaOut(estado=fila.capa_estado, motivo=fila.capa_motivo, parcelas=parcelas)
    return FincaOut(
        id=fila.id,
        nombre=fila.nombre,
        crs=fila.crs,
        superficie_ha=fila.superficie_ha,
        geometria=fila.geometria,
        capa= capa,
        parcelas=parcelas,
        capas=[capa]
    )