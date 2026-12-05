from typing import Literal
from pydantic import BaseModel, Field

class FincaCreate(BaseModel):
    nombre: str = Field(min_length=1, max_length=200)
    geometria: str | None = None
    crs: str | None = None

class ParcelaOut(BaseModel):
    refcat: str
    ha_dentro: float
    pct_finca: float
    pct_parcela: float
    geometria: dict

class CapaOut(BaseModel):
    capa: str = "catastro"
    estado: Literal["ok", "vacio", "fallida"]
    motivo: str | None = None
    parcelas: list[ParcelaOut] = []

class FincaOut(BaseModel):
    id: int
    nombre: str
    crs: str
    superficie_ha: float
    geometria: dict
    capa: CapaOut
    parcelas: list[ParcelaOut] = []
    capas: list[CapaOut] = []

class FincaResumen(BaseModel):
    id: int
    nombre: str
    superficie_ha: float