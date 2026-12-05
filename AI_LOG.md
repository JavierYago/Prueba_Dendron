# Uso de IA durante la prueba

## Herramientas

- **Claude** (chat): explicaciones, depuración, revisión de código y redacción de los borradores de README y de este registro.
- **GitHub Copilot** (VS Code): autocompletado y sugerencias de código mientras escribía.

## Cómo las he usado

- **Explicaciones**: entender sistemas de referencia, la estructura de un WFS, el funcionamiento de pyproj y de shapely.
- **Depuración**: localizar errores concretos a partir de trazas y mensajes de consola.
- **Revisión**: comprobar código que yo había escrito antes de darlo por bueno.
- **Redacción**: el borrador inicial de este README y de este registro se preparó con Claude. Lo he revisado y corregido yo.

Varias funciones partieron de sugerencias de la IA que he tenido que corregir. La estructura del cálculo y las comprobaciones las he revisado y probado yo. Los casos siguientes son fallos que detecté, y algunos los cometió la propia IA.

## Casos

### 1. Función obsoleta en shapely
- **Qué pasó**: la primera versión usaba `shapely.ops.transform`, que genera un `DeprecationWarning`.
- **Cómo lo detecté**: el aviso en los tests, que además tardaban 4,2 s.
- **Qué cambié**: `shapely.transform(geom, func, interleaved=False)`. Los tests bajaron a 0,24 s.

### 2. Cálculo de área en grados (Copilot)
- **Qué pasó**: Copilot propuso un cruce que medía el área de la intersección en grados. Todas las parcelas quedaban descartadas por tener área casi cero.
- **Cómo lo detecté**: la finca salía sin parcelas, aunque sabía que las tenía.
- **Qué cambié**: transformar a UTM antes de medir. No usé la propuesta tal cual.

### 3. Método que no existe (Claude)
- **Qué pasó**: yo le di a `transformar_crs` una versión con `crs.to_crs(...)`, que es un método de geopandas y no de pyproj. También le di un comando incorrecto para mostrar la descripción del transformador.
- **Cómo lo detecté**: el error de atributo al ejecutar el código.
- **Qué cambié**: `Transformer.from_crs(..., always_xy=True)` con `shapely.transform`, y un comando que lista los candidatos de transformación.

### 4. Transformación silenciosa a `inf`
- **Qué pasó**: al activar la descarga de rejillas de PROJ en red (`set_network_enabled(True)`), pyproj devolvió `inf` sin dar error.
- **Cómo lo detecté**: la superficie salía infinita al comprobarla a mano.
- **Qué cambié**: incluir la rejilla del IGN en el repositorio y cargarla localmente.

### 5. Parseo sin protección (Claude, señalado al revisar)
- **Qué pasó**: el código que leía las parcelas del Catastro podía lanzar `TypeError`, `AttributeError` o `IndexError` ante una respuesta incompleta, aunque la documentación decía que la función nunca lanzaba excepciones.
- **Cómo lo detecté**: al revisar el código con la IA, que señaló la contradicción.
- **Qué cambié**: `try/except` que devuelve estado `fallida` y un mensaje en español.

### 6. Parámetros sin tipo en TypeScript (Claude)
- **Qué pasó**: el `onEachFeature` de `FincaMapa.tsx` tenía parámetros sin tipar. Lo generé con la IA y no lo revisé antes de usarlo.
- **Cómo lo detecté**: el compilador de TypeScript en modo estricto.
- **Qué cambié**: tipos explícitos (`Feature` y `L.Layer`).

### 7. Comando ejecutado en la carpeta equivocada (Claude)
- **Qué pasó**: las instrucciones que me dio la IA para instalar react-leaflet no indicaban un `cd` explícito. Se instalaron en la raíz y React quedó duplicado.
- **Cómo lo detecté**: los errores "Invalid hook call" y "Cannot read properties of null (reading 'useState')" en la consola.
- **Qué cambié**: reinstalar desde `frontend/`. Lo documento como fallo de mis instrucciones, no de la herramienta.