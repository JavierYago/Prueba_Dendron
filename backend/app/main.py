from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import servicio
from app.db import crear_tablas
from app.schemas import FincaCreate, FincaOut, FincaResumen
from geo.errores import EntradaInvalida

@asynccontextmanager
async def lifespan(app: FastAPI):
    crear_tablas()
    yield

app = FastAPI(title="Fincas API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(EntradaInvalida)
async def entrada_invalida(request: Request, exc: EntradaInvalida):
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc)},
    )

@app.exception_handler(RequestValidationError)
async def validacion(request: Request, exc: RequestValidationError):
    texto = "; ".join(
        f"{'.'.join(str(p) for p in e['loc'][1:])}: {e['msg']}" for e in exc.errors()
    )
    return JSONResponse(
        status_code=422,
        content={"detail": texto or "Datos de entrada inválidos"},
    )

@app.post("/fincas", status_code=201, response_model=FincaOut)
def crear(datos: FincaCreate):
    return servicio.crear_finca(datos)

@app.get("/fincas", response_model=list[FincaResumen])
def listar():
    return servicio.listar_fincas()

@app.get("/fincas/{finca_id}", response_model=FincaOut)
def detalle(finca_id: int):
    finca = servicio.obtener_finca(finca_id)
    if finca is None:
        raise HTTPException(status_code=404, detail="No existe la finca")
    return finca