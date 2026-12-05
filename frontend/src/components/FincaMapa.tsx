import { useEffect } from "react";
import L from "leaflet";
import type { Feature } from "geojson";
import { GeoJSON, MapContainer, TileLayer, useMap } from "react-leaflet";
import type { FincaOut } from "../api/fincas";

function AjustarVista({ finca }: { finca: FincaOut }) {
  const map = useMap();
  useEffect(() => {
    const limites = L.geoJSON(finca.geometria).getBounds();
    map.fitBounds(limites, { padding: [20, 20] });
  }, [finca, map]);
  return null;
}

export default function FincaMapa({ finca }: { finca: FincaOut | null }) {
  return (
    <MapContainer center={[40, -3]} zoom={6} style={{ height: "600px", width: "100%" }}>
      <TileLayer
        attribution="&copy; OpenStreetMap"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {finca && (
        <>
          <AjustarVista finca={finca} />
          <GeoJSON
            key={`finca-${finca.id}`}
            data={finca.geometria}
            style={{ color: "#2b8a3e", weight: 3, fillOpacity: 0.1 }}
          />
          {finca.capa.parcelas.map((p) => (
            <GeoJSON
              key={`${finca.id}-${p.refcat}`}
              data={p.geometria}
              style={{ color: "#1c7ed6", weight: 1, fillOpacity: 0.3 }}
              onEachFeature={(_feature: Feature, capa: L.Layer) =>
                capa.bindPopup(`${p.refcat}<br/>${p.pct_finca.toFixed(2)} % de la finca`)
              }
            />
          ))}
        </>
      )}
    </MapContainer>
  );
}