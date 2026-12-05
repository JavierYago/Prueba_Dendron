import { useEffect, useState } from "react";
import {
  listarFincas,
  obtenerFinca,
  type FincaOut,
  type FincaResumen,
} from "./api/fincas";
import FincaForm from "./components/FincaForm";
import FincaLista from "./components/FincaLista";
import FincaMapa from "./components/FincaMapa";
import "./App.css";

export default function App() {
  const [fincas, setFincas] = useState<FincaResumen[]>([]);
  const [seleccionada, setSeleccionada] = useState<FincaOut | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listarFincas()
      .then(setFincas)
      .catch((e: Error) => setError(e.message));
  }, []);

  async function seleccionar(id: number) {
    try {
      setSeleccionada(await obtenerFinca(id));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error desconocido");
    }
  }

  function alCrear(finca: FincaOut) {
    setFincas((prev) => [
      ...prev,
      { id: finca.id, nombre: finca.nombre, superficie_ha: finca.superficie_ha },
    ]);
    setSeleccionada(finca);
  }

  return (
    <main className="layout">
      <section>
        <h1>Fincas</h1>
        <FincaForm onCreada={alCrear} />
        <h2>Fincas guardadas</h2>
        <FincaLista
          fincas={fincas}
          seleccionadaId={seleccionada?.id ?? null}
          onSeleccionar={seleccionar}
        />
        {error && <p role="alert" className="error">{error}</p>}
      </section>
      <section>
        <FincaMapa finca={seleccionada} />
        {seleccionada && (
          <p>
            Capa catastral: {seleccionada.capa.estado}
            {seleccionada.capa.motivo && ` — ${seleccionada.capa.motivo}`}
          </p>
        )}
      </section>
    </main>
  );
}