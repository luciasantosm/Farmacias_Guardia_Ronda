import html
import json
import re
from urllib.parse import quote_plus

def generar_html(archivo_entrada="farmacias.json", archivo_salida="index.html"):
    with open(archivo_entrada, "r", encoding="utf-8") as f:
        paquete = json.load(f)

    fecha_iso = paquete.get("fecha", "")
    poblacion = paquete.get("poblacion", "Ronda")
    raw_data = paquete.get("datos", [])

    # Formatear fecha a DD/MM/YYYY
    partes = fecha_iso.split("-")
    fecha_bonita = f"{partes[2]}/{partes[1]}/{partes[0]}" if len(partes) == 3 else fecha_iso

    # Localizar la lista de tipos de guardia
    if isinstance(raw_data, list):
        tipos_guardia = raw_data
    elif isinstance(raw_data, dict):
        clave_lista = next((k for k, v in raw_data.items() if isinstance(v, list)), None)
        tipos_guardia = raw_data[clave_lista] if clave_lista else [raw_data]
    else:
        tipos_guardia = []

    filas_html = []

    for tg in tipos_guardia:
        if not isinstance(tg, dict):
            continue
        tipo_nombre = tg.get("tipo_guardia", "GUARDIA")
        horarios = tg.get("horarios", [])

        for h in horarios:
            if not isinstance(h, dict):
                continue
            horario_texto = h.get("horario", "—")
            sectores = h.get("sectores", [])

            for s in sectores:
                if not isinstance(s, dict):
                    continue
                farmacias = s.get("farmacias", [])

                for farm in farmacias:
                    if not isinstance(farm, dict):
                        continue

                    direccion = farm.get("direccion_ficha") or farm.get("direccion_guardia") or "—"
                    localidad = farm.get("localidad_ficha") or poblacion
                    cp = farm.get("codigo_postal", "")
                    titular = (farm.get("titular") or "").strip()
                    telefono = (farm.get("telefono") or "").strip()
                    observaciones = (farm.get("observaciones") or "").strip()

                    # Dirección completa y enlace a Google Maps
                    dir_completa = f"{direccion}, {cp} {localidad}".strip()
                    maps_url = f"https://www.google.com/maps/search/?api=1&query={quote_plus(dir_completa)}"
                    dir_html = f'<a class="link-dato" href="{maps_url}" target="_blank" rel="noopener">{html.escape(direccion)}</a>'
                    if cp or localidad:
                        dir_html += f'<div class="subdato">{html.escape(f"{cp} {localidad}".strip())}</div>'

                    # Teléfono clicable si existe
                    if telefono:
                        tel_limpio = re.sub(r"\s+", "", telefono)
                        tel_html = f'<a class="link-dato" href="tel:{html.escape(tel_limpio)}">{html.escape(telefono)}</a>'
                    else:
                        tel_html = "—"

                    # Notas extra (titular u observaciones) si existen
                    extras = []
                    if titular:
                        extras.append(f"<strong>Titular:</strong> {html.escape(titular)}")
                    if observaciones:
                        extras.append(f"<strong>Obs.:</strong> {html.escape(observaciones)}")
                    extra_html = "<br>".join(extras) if extras else "—"

                    filas_html.append(f"""
                    <tr>
                      <td>
                        <div class="badge">{html.escape(tipo_nombre)}</div>
                        <div class="horario">{html.escape(horario_texto)}</div>
                      </td>
                      <td>{dir_html}</td>
                      <td>{tel_html}</td>
                      <td>{extra_html}</td>
                    </tr>
                    """)

    if not filas_html:
        contenido_tabla = '<div class="status">No se encontraron farmacias de guardia para hoy.</div>'
    else:
        contenido_tabla = f"""
        <table>
          <thead>
            <tr>
              <th>Tipo y Horario</th>
              <th>Dirección</th>
              <th>Teléfono</th>
              <th>Información</th>
            </tr>
          </thead>
          <tbody>
            {''.join(filas_html)}
          </tbody>
        </table>
        """

    pagina_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Farmacias de Guardia - {html.escape(poblacion)}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background-color: #f4f7f6;
      color: #222;
      padding: 16px;
      line-height: 1.5;
    }}
    .container {{ max-width: 900px; margin: 0 auto; }}
    header {{
      background: #007a5e;
      color: #fff;
      padding: 20px;
      border-radius: 12px;
      margin-bottom: 16px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }}
    header h1 {{ font-size: 1.4rem; margin-bottom: 4px; }}
    header p {{ font-size: 0.95rem; opacity: 0.9; }}
    .table-wrapper {{
      background: #fff;
      border-radius: 12px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.08);
      overflow-x: auto;
      padding: 12px;
    }}
    table {{ width: 100%; border-collapse: collapse; min-width: 520px; }}
    th, td {{
      padding: 14px 12px;
      text-align: left;
      border-bottom: 1px solid #e6ecea;
      font-size: 0.92rem;
      vertical-align: top;
    }}
    th {{
      background-color: #eaf3f0;
      color: #005b46;
      font-weight: 600;
    }}
    tr:last-child td {{ border-bottom: none; }}
    .badge {{
      display: inline-block;
      background: #e3f2ed;
      color: #00614a;
      font-weight: 600;
      font-size: 0.78rem;
      padding: 3px 8px;
      border-radius: 6px;
      margin-bottom: 4px;
    }}
    .horario {{ font-size: 0.88rem; color: #444; }}
    .subdato {{ font-size: 0.84rem; color: #666; margin-top: 2px; }}
    .status {{ text-align: center; padding: 24px; color: #555; }}
    a.link-dato {{ color: #007a5e; text-decoration: none; font-weight: 600; }}
    a.link-dato:hover {{ text-decoration: underline; }}
    footer {{ text-align: center; margin-top: 20px; }}
    .btn {{
      display: inline-block;
      padding: 10px 18px;
      background: #007a5e;
      color: #fff;
      text-decoration: none;
      border-radius: 8px;
      font-size: 0.9rem;
      font-weight: 500;
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Farmacias de Guardia — {html.escape(poblacion)}</h1>
      <p>Guardias para el {html.escape(fecha_bonita)}</p>
    </header>
    <div class="table-wrapper">
      {contenido_tabla}
    </div>
    <footer>
      <a class="btn" href="https://www.icofma.es/farmacias-guardia/" target="_blank" rel="noopener">
        Abrir buscador oficial de ICOFMA
      </a>
    </footer>
  </div>
</body>
</html>
"""

    with open(archivo_salida, "w", encoding="utf-8") as f:
        f.write(pagina_html)

    print(f"OK: Reporte generado en '{archivo_salida}'.")

if __name__ == "__main__":
    generar_html()