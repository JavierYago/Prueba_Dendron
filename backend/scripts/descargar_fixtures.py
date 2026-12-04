import httpx

URL = "http://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx"


def descargar(nombre_archivo, bbox, typenames="cp:CadastralParcel"):
    params = {
        "service": "wfs",
        "version": "2",
        "request": "getfeature",
        "typenames": typenames,
        "srsname": "EPSG::4258",
        "bbox": bbox,
    }
    r = httpx.get(URL, params=params, timeout=30)
    print(f"--- {nombre_archivo}: HTTP {r.status_code}")
    print(r.text[:500])
    with open(f"tests/fixtures/{nombre_archivo}", "wb") as f:
        f.write(r.content)


if __name__ == "__main__":
    # Zona en el mar, sin parcelas → «No records founded»
    descargar("vacio.xml", "39.0,0.8,39.01,0.81")
    # Tipo de dato inexistente → ExceptionReport con otro error
    descargar("error.xml", "39.0,0.8,39.01,0.81", typenames="cp:Inventado")