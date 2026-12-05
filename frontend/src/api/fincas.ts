import type { Geometry } from "geojson";

const API = "http://localhost:8000";

export type Estado = "ok" | "vacio" | "fallida";

export interface ParcelaOut {
  refcat: string;
  ha_dentro: number;
  pct_finca: number;
  pct_parcela: number;
  geometria: Geometry;
}

export interface CapaOut {
  estado: Estado;
  motivo: string | null;
  parcelas: ParcelaOut[];
}

export interface FincaOut {
  id: number;
  nombre: string;
  crs: string;
  superficie_ha: number;
  geometria: Geometry;
  capa: CapaOut;
}

export interface FincaResumen {
  id: number;
  nombre: string;
  superficie_ha: number;
}

export interface NuevaFinca {
  nombre: string;
  geometria: string;
  crs: string;
}

async function leer<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const cuerpo = await res.json().catch(() => null);
    const detalle = cuerpo?.detail;
    throw new Error(typeof detalle === "string" ? detalle : `Error ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function crearFinca(datos: NuevaFinca): Promise<FincaOut> {
  const res = await fetch(`${API}/fincas`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
  return leer<FincaOut>(res);
}

export async function listarFincas(): Promise<FincaResumen[]> {
  return leer<FincaResumen[]>(await fetch(`${API}/fincas`));
}

export async function obtenerFinca(id: number): Promise<FincaOut> {
  return leer<FincaOut>(await fetch(`${API}/fincas/${id}`));
}