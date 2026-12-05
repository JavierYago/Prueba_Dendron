import type { FincaResumen } from "../api/fincas";

interface Props {
  fincas: FincaResumen[];
  seleccionadaId: number | null;
  onSeleccionar: (id: number) => void;
}

export default function FincaLista({ fincas, seleccionadaId, onSeleccionar }: Props) {
  if (fincas.length === 0) return <p>Todavía no hay fincas.</p>;

  return (
    <ul>
      {fincas.map((f) => (
        <li key={f.id}>
          <button onClick={() => onSeleccionar(f.id)} aria-pressed={f.id === seleccionadaId}>
            {f.nombre} — {f.superficie_ha.toFixed(4)} ha
          </button>
        </li>
      ))}
    </ul>
  );
}