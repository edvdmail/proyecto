# utils/oracle_executor.py
from conexion import OracleEnterpriseConnection
import pandas as pd

# Instancia global (se crea una sola vez)
_db = None

def get_oracle_connection():
    global _db
    if _db is None:
        _db = OracleEnterpriseConnection()
        if not _db.connect():
            raise ConnectionError("No se pudo conectar a Oracle. Ejecuta python conexion.py --setup primero")
    return _db

def ejecutar_query_segun_json(query_config: dict) -> pd.DataFrame:
    """
    Recibe algo como:
    {
      "tipo": "query_table",
      "titulo": "Ventas por Región",
      "sql": "SELECT REGION, SUM(MONTO) FROM VENTAS WHERE FECHA >= :fecha_desde GROUP BY REGION",
      "params": {"fecha_desde": "2025-01-01"}
    }
    """
    db = get_oracle_connection()
    
    sql = query_config.get("sql", "").strip()
    params = query_config.get("params", {})
    
    if not sql:
        raise ValueError("Falta el campo 'sql' en la sección query_table")
    
    # Ejecutamos con tu método seguro
    resultados = db.execute_query(sql, params)
    
    if resultados is None:
        raise RuntimeError("Error ejecutando consulta Oracle")
    
    # Convertimos a DataFrame para mejor manejo
    columnas = [desc[0] for desc in db.cursor.description]
    df = pd.DataFrame(resultados, columns=columnas)
    
    return df