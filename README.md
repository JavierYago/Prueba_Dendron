# Fincas: prueba técnica Full Stack (DENDRON)

Aplicación para registrar fincas a partir de su límite en WKT. Calcula la superficie, cruza el límite con las parcelas del Catastro (servicio WFS INSPIRE) y muestra el resultado en un mapa.

## Estructura

- `backend/geo/`: cálculo geoespacial (sistemas de referencia, geometría, cliente del Catastro, cruce).
- `backend/app/`: API con FastAPI y SQLAlchemy (persistencia en Postgres).
- `backend/scripts/generar_resultados.py`: genera `resultados.json` (Parte A).
- `backend/tests/`: tests automáticos.
- `frontend/`: React + Vite + react-leaflet.
- `RESULTADOS.md`: respuestas de la Parte A y decisiones tomadas.
- `AI_LOG.md`: uso de herramientas de IA durante la prueba.

## Requisitos

- Python 3.11 o superior (probado con 3.12).
- Node.js 20 o superior.
- PostgreSQL 16, con Docker y el `docker-compose.yml` de `backend/`.

## Puesta en marcha

Todos los comandos se ejecutan en PowerShell.

### 1. Base de datos

```powershell
cd backend
docker compose up -d
```

### 2. Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

La API queda en `http://localhost:8000`. Documentación interactiva en `http://localhost:8000/docs`.

Variables de entorno (opcionales):

| Variable | Por defecto | Uso |
|---|---|---|
| `DATABASE_URL` | `postgresql+psycopg://postgres:postgres@localhost:5432/fincas` | Base de datos |
| `CATASTRO_WFS_URL` | `http://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx` | Servicio del Catastro |

### 3. Frontend

En otra terminal, con el backend en marcha:

```powershell
cd frontend
npm install
npm run dev
```

La aplicación queda en `http://localhost:5173`. La URL de la API está fija en `src/api/fincas.ts` como `http://localhost:8000`.

El frontend necesita la API en marcha. Si ves "Failed to fetch", la API no está levantada.

### 4. Tests

```powershell
cd backend
python -m pytest
```

Los 32 tests no dependen del Catastro real: las respuestas se simulan con `respx` o se leen de `tests/fixtures/`. La API de los tests usa SQLite y no necesita Docker.

### 5. Parte A

```powershell
cd backend
python -m scripts.generar_resultados
```

Consulta el Catastro en tiempo real y escribe `resultados.json` en la raíz. Los resultados y su explicación están en `RESULTADOS.md`.

## Decisiones principales

- **Rejilla del IGN** (`geo/proj_data/es_ign_SPED2ETV2.tif`) para ED50 → ETRS89. Va incluida en el repositorio para no depender de internet. Ver `RESULTADOS.md`, sección 1.
- **Huso UTM por centroide.** Las mediciones se hacen en el huso de la finca. Solo se aceptan husos 28 a 31 (cubren Canarias, la España peninsular y Baleares).
- **Porcentaje de parcela** calculado con la superficie geométrica de la parcela, no con `areaValue`, para que numerador y denominador se midan igual.
- **Geometría inválida o CRS ausente:** la finca se rechaza con 422 y un mensaje en español. No se repara automáticamente, porque cambiaría la superficie sin avisar.
- **Catastro no disponible:** la finca se guarda igualmente (201) con la capa catastral en estado `fallida` o `vacio`, para no perder los datos del usuario.
- **Persistencia:** columnas JSON en Postgres, sin PostGIS. La geometría se guarda en GeoJSON en `EPSG:4258`.

## Limitaciones

- El cálculo depende del Catastro en tiempo real y tiene un timeout de 20 segundos. Una caída del servicio deja la capa en `fallida`.
- Las fincas que cruzan dos husos se miden en el huso de su centroide. No se mide el error que eso introduce.
- La comprobación de "España" es solo por longitud (husos 28 a 31). No comprueba que la finca esté en tierra.
- No hay autenticación ni control de acceso.
- El frontend no tiene tests automáticos.
- Los mensajes de validación de Pydantic (por ejemplo, nombre vacío) salen en inglés.
- La URL de la API está fija en el frontend.
- El formulario siempre envía un sistema de coordenadas (por defecto ED50). El caso sin sistema se comprueba desde la API, no desde la interfaz.

## Qué falta y qué haría con más tiempo

- Tests de integración contra el Catastro real, marcados para no ejecutarse por defecto.
- Tests del frontend (Vitest y React Testing Library).
- Configurable la URL de la API desde `.env` del frontend.
- Aviso al usuario cuando la finca cruce husos, con el error estimado.
- Paginación de la lista de fincas.

## Tiempo dedicado

Unas 5:45 horas, repartidas entre lectura del enunciado, cálculo geoespacial, API, frontend y documentación.