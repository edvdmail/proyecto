# utils/query_loader.py
from pathlib import Path
from utils.oracle_ejecutor import ejecutar_query_segun_json

QUERIES_DIR = Path(__file__).parent.parent / "queries"

def cargar_sql(query_id: str) -> str:
    """
    Carga un archivo .sql desde la carpeta queries/
    Ej: query_id = '001_Usuarios_rol' -> queries/001_Usuarios_rol.sql
    """
    archivo = QUERIES_DIR / f"{query_id}.sql"
    if not archivo.exists():
        raise FileNotFoundError(f"Query no encontrada: {archivo}")
    return archivo.read_text(encoding="utf-8")

def ejecutar_query_id(query_id: str, params: dict = None):
    """
    Carga el SQL desde archivo y lo ejecuta con Oracle
    """
    sql = cargar_sql(query_id)
    config = {
        "sql": sql,
        "params": params or {}
    }
    return ejecutar_query_segun_json(config)
