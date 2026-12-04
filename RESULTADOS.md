# Resultados – Parte A

## Cómo reproducirlo

Desde `backend/`, con el entorno virtual activado:

    python -m scripts.generar_resultados   # genera resultados.json en la raíz
    python -m pytest                       # tests (no dependen del Catastro real)

El script consulta el Catastro en tiempo real. La URL se puede cambiar con la variable `CATASTRO_WFS_URL`.

---

## 1. Superficie de la finca

**Resultado: 13,60 ha** (136.000,60 m²).

**Cómo se obtiene**
1. Se valida el CRS (`EPSG:23030`) y la geometría (polígono válido, sin autointersecciones) **antes** de transformar.
2. Se transforma de ED50 / UTM 30 a ETRS89 (`EPSG:4258`) con pyproj.
   Transformación usada: **ED50 to ETRS89 (12)**, la rejilla oficial del IGN `es_ign_SPED2ETV2.tif`
   (precisión nominal 0,2 m). El fichero de rejilla va incluido en el repositorio (ver "Decisión: rejilla" más abajo).
3. Se mide en metros en la proyección UTM del huso donde cae la finca (huso 30, `EPSG:25830`).
   El huso se calcula a partir del centroide, no está fijado en el código.

**Cómo se ha comprobado**
- **El cambio de datum se aplica:** tras la transformación, la esquina suroeste de la finca se desplaza −109,30 m en X
  y −208,51 m en Y, es decir, **~235,4 m**, que coincide con lo indicado en el enunciado.
- **La forma no se deforma:** la superficie en ED50 es 136.000,00 m² y en ETRS89 136.000,60 m² (diferencia de 0,60 m²).
- **Cuadra con el cruce:** la suma de las hectáreas de todas las parcelas recortadas es 13,60 ha (ver pregunta 2).
- Test automático: `test_superficie_pinarejos`.

**Decisión: rejilla del IGN**
- pyproj tiene varias transformaciones ED50→ETRS89. Sin la rejilla del IGN usa una por parámetros (precisión 1–2 m).
- Se ha comparado: entre una y otra la finca se mueve ~18 cm, y el reparto entre parcelas cambia hasta 37 m²
  (0,14 puntos en algún % de parcela; por ejemplo, la 16255A50909015 pasa de 0,2984 ha con rejilla a 0,3021 ha sin ella).
  Es poco, pero se ve con los decimales que se entregan, así que se usa la rejilla oficial.
- Se probó también dejar que PROJ la descargue sola de internet (`pyproj.network.set_network_enabled(True)`), pero en
  un entorno con la red restringida la transformación devuelve `inf` **sin dar error**. Por eso el fichero de rejilla
  se incluye en el repositorio y no depende de la red.

---

## 2. Parcelas que ocupa la finca

| Referencia | ha dentro | % de la finca | % de la parcela |
|---|---|---|---|
| 16255A50900041 | 2,7651 | 20,33 | 56,26 |
| 16255A50900027 | 1,9451 | 14,30 | 39,70 |
| 16255A50909011 | 1,6971 | 12,48 | 17,39 |
| 16255A50900048 | 1,4590 | 10,73 | 99,64 |
| 16255A50900049 | 1,3255 | 9,75 | 92,09 |
| 16255A50900043 | 1,3144 | 9,67 | 100,00 |
| 16255A50900026 | 1,0920 | 8,03 | 52,12 |
| 16255A50900042 | 0,6885 | 5,06 | 100,00 |
| 16255A50900050 | 0,5919 | 4,35 | 36,18 |
| 16255A50900025 | 0,3674 | 2,70 | 13,53 |
| 16255A50909015 | 0,2984 | 2,19 | 11,19 |
| 16255A50900051 | 0,0209 | 0,15 | 1,02 |
| 16255A51000079 | 0,0183 | 0,13 | 1,77 |
| 16255A51000080 | 0,0163 | 0,12 | 0,79 |

**Cómo se obtiene**
1. Se pide al Catastro el rectángulo que envuelve la finca (en `EPSG:4258`, con la latitud primero, como exige el servicio).
   Devuelve **19 parcelas**.
2. Cada parcela se recorta con el polígono exacto de la finca. Todo se mide en el huso UTM de la finca
   para que las áreas sean comparables. Quedan **14 parcelas**: las otras 5 tocan el rectángulo, pero no la finca
   (la finca tiene forma de L).
3. Se descartan intersecciones menores de 1 m², que serían roces de borde por precisión numérica.

**Decisiones**
- **% de la parcela = parte común / superficie *calculada* de la parcela**, no `areaValue`. Así numerador y
  denominador se miden con el mismo método. Con `areaValue`, una parcela entera dentro de la finca podría dar más
  del 100 % (por ejemplo, la 16255A50900027 se mide 48.993 m² frente a 48.981 m² declarados).
- Se redondea solo al escribir el JSON (4 decimales en hectáreas, 2 en porcentajes); los cálculos usan todos los decimales.

**¿Cuadra la suma con la pregunta 1? Sí.**
- Suma de % de la finca: **100,00 %** sin redondear. Sumando los valores ya redondeados del JSON da 99,99 %,
  que es solo efecto del redondeo de 14 valores a 2 decimales.
- Suma de hectáreas: **13,60 ha**, igual que la superficie de la finca. La finca está cubierta por parcelas sin huecos.

**Observaciones**
- Las parcelas 16255A50900042 y 16255A50900043 quedan enteras dentro de la finca.
- Las parcelas 51, 79 y 80 entran solo 160–210 m². No son errores numéricos (esos serían < 1 m²),
  sino esquinas reales que la finca pisa.
- Las parcelas con numeración 9000+ (09011, 09015) son alargadas; por su numeración, en el Catastro rústico
  suelen corresponder a caminos o arroyos.
- Se ha comprobado también, parcela por parcela, que la superficie calculada a partir de la geometría coincide con
  `areaValue` con diferencias de 0 a 19 m² (< 0,1 %).
- Test automático: `test_cruce_pinarejos` (14 parcelas, suma 100 %, suma 13,6 ha).

---

## 3. Parcelas de Lugo y Tenerife

| Referencia | Huso | Calculada (m²) | Catastro (m²) | Diferencia |
|---|---|---|---|---|
| 27023A14100219 (Lugo) | 29 | 18.412,72 | 18.409 | +3,7 m² (0,02 %) |
| 38043A01700438 (Tenerife) | 28 | 1.944.105,31 | 1.944.084 | +21 m² (0,001 %) |

**Cómo se obtiene:** se pide cada parcela por su referencia y se mide en la proyección UTM **de su propio huso**
(29 para Lugo, 28 para Tenerife), elegido automáticamente a partir de la longitud de la parcela.

**Por qué importa el huso:** midiendo las dos parcelas con el huso 30 (el de Cuenca) se obtiene:

| | Huso 30 | Error frente al Catastro |
|---|---|---|
| Lugo | 18.471,43 m² | +0,34 % |
| Tenerife | 2.027.764,65 m² | **+4,3 % (~8,4 ha de más)** |

Cada huso UTM solo es preciso dentro de su franja de 6°; cuanto más lejos del meridiano central, más se deforma.
Fijar `EPSG:25830` para toda España daría superficies erróneas fuera del centro peninsular.

**Explicación de la diferencia que queda:** en su huso, las diferencias son mínimas (0,001–0,02 %). Se deben a que:
- las coordenadas del GML vienen redondeadas a 6 decimales (~10 cm);
- el Catastro calcula `areaValue` con su cartografía original, no con esas coordenadas redondeadas.

**Verificación cruzada con el área geodésica** (sobre el elipsoide GRS80, sin proyectar):
Lugo 18.421,70 m² y Tenerife 1.944.766,11 m², un 0,03–0,05 % mayores que en UTM. Es lo esperado: UTM reduce
ligeramente las distancias cerca del meridiano central de cada huso (factor de escala 0,9996).
Como observación, `areaValue` se parece más al valor UTM que al geodésico, lo que **sugiere** que el Catastro
calcula sus superficies sobre la proyección UTM.

---

## 4. Finca dudosa

**Decisión: no se acepta** (`"aceptada": false`, `"superficie_ha": null`).

**Motivos** (se comprueban los dos por separado, para informar de todos los problemas y no solo del primero):
1. **No indica sistema de coordenadas.** Los números parecen metros UTM del huso 30, pero podrían estar en ED50
   (`EPSG:23030`) o en ETRS89 (`EPSG:25830`). Entre una opción y otra la finca se desplaza ~235 m y se cruzaría con
   parcelas distintas. Suponer uno sería inventarse el dato, así que se rechaza.
2. **El límite se cruza consigo mismo** en el punto (578150, 4456150). El orden de los vértices dibuja una "pajarita"
   (dos triángulos unidos por un vértice) en lugar de un polígono.

**Por qué no se repara automáticamente:** cualquier reparación cambia la superficie sin avisar. Con esta geometría:
- calculada sin validar, la superficie sale **0 m²** (los dos triángulos tienen sentidos de giro opuestos y se anulan);
- "reparada" como dos triángulos, saldría **4,5 ha**;
- y si el propietario quería un cuadrado de 300 × 300 m y solo se equivocó en el orden, serían **9 ha**.

No hay forma de saber cuál era la intención, así que se devuelve un mensaje que explica el problema y dónde está,
para que el propietario corrija los datos.

**Mensaje devuelto:**
> No se ha indicado el sistema de coordenadas de la finca. El límite de la finca no es válido: el límite se cruza
> consigo mismo (cerca del punto 578150 4456150). Revisa el orden de los vértices.

Tests automáticos: `test_crs_nulo` (en `test_crs.py`) y `test_finca_que_se_cruza` (en `test_geometria.py`).
