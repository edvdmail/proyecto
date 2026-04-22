# utils/pdf_engine.py
from jinja2 import Environment, FileSystemLoader
from utils.query_loader import ejecutar_query_id
from datetime import datetime
from xhtml2pdf import pisa
import pandas as pd
import io

env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=False
)

def generar_pdf_completo(header: dict, body: list, footer: dict) -> bytes:
    secciones_html = []

    for sec in body:
        tipo = sec.get("tipo", "").lower()

        # =============================================
        # 1. SECCIÓN: query_table → SQL desde archivo
        # =============================================
        if tipo == "query_table":
            query_id = sec.get("query_id")
            if not query_id:
                raise ValueError(f"Falta 'query_id' en sección: {sec}")

            params = sec.get("params", {})
            df = ejecutar_query_id(query_id, params)

            # Formateo automático de columnas monetarias
            for col in df.columns:
                col_upper = col.upper()
                if any(k in col_upper for k in ["VENTA", "MONTO", "TOTAL", "IMPORTE", "VALOR", "SALDO"]):
                    df[col] = df[col].apply(
                        lambda x: f"${x:,.0f}" if pd.notnull(x) and isinstance(x, (int, float)) else str(x)
                    )

            template = env.get_template("components/query_table.html")
            secciones_html.append(template.render(
                titulo=sec.get("titulo", f"Resultado: {query_id}"),
                columnas=df.columns.tolist(),
                datos=df.values.tolist(),
                filas=len(df),
                generado=datetime.now().strftime("%d/%m/%Y %H:%M")
            ))

        # =============================================
        # 2. SECCIÓN: KPI (opcional)
        # =============================================
        elif tipo == "kpi":
            template = env.get_template("components/kpi.html")
            secciones_html.append(template.render(**sec))

        # =============================================
        # 3. SECCIÓN: Texto libre
        # =============================================
        elif tipo == "texto":
            template = env.get_template("components/texto.html")
            secciones_html.append(template.render(contenido=sec.get("contenido", "")))

    # Render header y footer
    header_html = env.get_template(f"header/{header.get('tipo', 'standard')}.html").render(
        **header, hoy=datetime.now().strftime("%d de %B de %Y")
    )
    footer_html = env.get_template(f"footer/{footer.get('tipo', 'legal')}.html").render(
        **footer, ahora=datetime.now()
    )

    # Plantilla base
    final_html = env.get_template("base_report.html").render(
        header=header_html,
        contenido="".join(secciones_html),
        footer=footer_html,
        hoy=datetime.now().strftime("%d de %B de %Y a las %H:%M")
    )

    # Convertir HTML → PDF con xhtml2pdf
    pdf_buffer = io.BytesIO()
    pisa_status = pisa.CreatePDF(io.StringIO(final_html), dest=pdf_buffer)

    if pisa_status.err:
        raise RuntimeError("Error generando PDF con pisa/xhtml2pdf")

    return pdf_buffer.getvalue()
