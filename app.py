# app.py
import streamlit as st
import json
from pathlib import Path
from datetime import datetime
from utils.pdf_engine import generar_pdf_completo

# ================================================
# CONFIGURACIÓN STREAMLIT
# ================================================
st.set_page_config(page_title="Reporteador Oracle PRO", layout="wide")
st.title("📄 Reporteador Empresarial Oracle PRO")
st.markdown("## Selecciona un reporte JSON para generar el PDF")

# ================================================
# CARGA DE ARCHIVOS JSON DE /reportes
# ================================================
reportes_dir = Path("reportes")

if not reportes_dir.exists():
    st.error("❌ La carpeta 'reportes/' no existe. Debes crearla.")
    st.stop()

lista_json = list(reportes_dir.glob("*.json"))

if not lista_json:
    st.warning("⚠️ No hay archivos JSON en la carpeta 'reportes/'.")
    st.stop()

# Nombres sin extensión
opciones = [f.stem for f in lista_json]
reporte_elegido = st.selectbox("Selecciona un reporte", opciones)

# ================================================
# BOTÓN PARA GENERAR PDF
# ================================================
if st.button("GENERAR PDF PROFESIONAL", type="primary", use_container_width=True):

    try:
        archivo = reportes_dir / f"{reporte_elegido}.json"

        if not archivo.exists():
            st.error(f"❌ No se encontró el archivo {archivo}")
            st.stop()

        # Leer archivo JSON
        config = json.loads(archivo.read_text(encoding="utf-8"))

        header = config.get("header", {})
        body = config.get("body", [])
        footer = config.get("footer", {})

        if not body:
            st.error("❌ El JSON no contiene una sección 'body'.")
            st.stop()

        # ======================================================
        # GENERAR PDF
        # ======================================================
        with st.spinner("Generando PDF, ejecutando queries..."):
            pdf_bytes = generar_pdf_completo(header, body, footer)

        # ======================================================
        # DESCARGA PDF
        # ======================================================
        nombre_pdf = f"{header.get('titulo','Reporte').replace(' ','_')}_{datetime.now().strftime('%Y%m%d')}.pdf"

        st.success("🎉 PDF generado correctamente")
        st.download_button(
            label="📥 DESCARGAR REPORTE PDF",
            data=pdf_bytes,
            file_name=nombre_pdf,
            mime="application/pdf",
            type="primary"
        )
        st.balloons()

    except Exception as e:
        st.error(f"❌ Error: {e}")
        st.exception(e)
