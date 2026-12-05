import { useState, type FormEvent } from "react";
import { crearFinca, type FincaOut } from "../api/fincas";

const SISTEMAS = [
  { valor: "EPSG:23030", texto: "ED50 / UTM 30N (23030)" },
  { valor: "EPSG:25828", texto: "ETRS89 / UTM 28N (25828)" },
  { valor: "EPSG:25829", texto: "ETRS89 / UTM 29N (25829)" },
  { valor: "EPSG:25830", texto: "ETRS89 / UTM 30N (25830)" },
  { valor: "EPSG:25831", texto: "ETRS89 / UTM 31N (25831)" },
  { valor: "EPSG:4258", texto: "ETRS89 geográficas (4258)" },
];

interface Props {
  onCreada: (finca: FincaOut) => void;
}

export default function FincaForm({ onCreada }: Props) {
  const [nombre, setNombre] = useState("");
  const [geometria, setGeometria] = useState("");
  const [crs, setCrs] = useState("EPSG:23030");
  const [error, setError] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  async function enviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError(null);
    setEnviando(true);
    try {
      const finca = await crearFinca({ nombre, geometria, crs });
      onCreada(finca);
      setNombre("");
      setGeometria("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error desconocido");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={enviar}>
      <label>
        Nombre
        <input value={nombre} onChange={(e) => setNombre(e.target.value)} required />
      </label>
      <label>
        Sistema de coordenadas
        <select value={crs} onChange={(e) => setCrs(e.target.value)}>
          {SISTEMAS.map((s) => (
            <option key={s.valor} value={s.valor}>
              {s.texto}
            </option>
          ))}
        </select>
      </label>
      <label>
        Límite (WKT)
        <textarea
          rows={6}
          value={geometria}
          onChange={(e) => setGeometria(e.target.value)}
          placeholder="POLYGON ((...))"
        />
      </label>
      <button type="submit" disabled={enviando}>
        {enviando ? "Calculando..." : "Crear finca"}
      </button>
      {error && <p role="alert" className="error">{error}</p>}
    </form>
  );
}