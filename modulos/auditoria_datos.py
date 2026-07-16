import os
import pandas as pd
# pyrefly: ignore [missing-import]
import numpy as np

class AuditoriaDatos:
    """
    Capa de Monitoreo y Análisis (Data Science).
    Registra la telemetría del proceso de conversión y genera un reporte tabular
    de rendimiento utilizando Pandas y cálculos vectorizados con NumPy.
    """
    def __init__(self):
        # Bitácora mutable: {tipo: {procesados, exitosos, corregidos_prolog, errores}}
        self.bitacora = {}

    def registrar_bloque(self, tipo: str, exitoso: bool = True, corregido_prolog: bool = False, error: bool = False):
        """
        Registra la telemetría de un bloque en la bitácora mutable.
        """
        if tipo not in self.bitacora:
            self.bitacora[tipo] = {
                "procesados": 0,
                "exitosos": 0,
                "corregidos_prolog": 0,
                "errores": 0
            }
        
        self.bitacora[tipo]["procesados"] += 1
        if exitoso:
            self.bitacora[tipo]["exitosos"] += 1
        if corregido_prolog:
            self.bitacora[tipo]["corregidos_prolog"] += 1
        if error:
            self.bitacora[tipo]["errores"] += 1

    def generar_reporte_analitico(self, ruta_salida_csv: str) -> pd.DataFrame:
        """
        Genera el DataFrame analítico, calcula métricas de rendimiento de manera
        vectorizada usando NumPy y exporta el reporte a un archivo CSV.
        """
        # Generar DataFrame a partir del diccionario de bitácora
        df = pd.DataFrame.from_dict(self.bitacora, orient="index")
        
        if df.empty:
            df = pd.DataFrame(columns=["procesados", "exitosos", "corregidos_prolog", "errores"])
            df.index.name = "tipo"
            return df
            
        df.index.name = "tipo_bloque"
        
        # Extraer arrays de NumPy para realizar operaciones vectorizadas
        array_procesados = df["procesados"].to_numpy().astype(float)
        array_exitosos = df["exitosos"].to_numpy().astype(float)
        array_corregidos = df["corregidos_prolog"].to_numpy().astype(float)
        
        # Calcular tasa de éxito vectorizada (exitosos / procesados * 100)
        # np.where previene división por cero
        tasa_exito = np.where(
            array_procesados > 0,
            (array_exitosos / array_procesados) * 100.0,
            0.0
        )
        
        # Calcular tasa de corrección por Prolog (corregidos_prolog / procesados * 100)
        tasa_correccion = np.where(
            array_procesados > 0,
            (array_corregidos / array_procesados) * 100.0,
            0.0
        )
        
        # Agregar los resultados vectorizados como nuevas columnas al DataFrame de Pandas
        df["tasa_exito_porcentaje"] = np.round(tasa_exito, 2)
        df["tasa_correccion_prolog_porcentaje"] = np.round(tasa_correccion, 2)
        
        # Crear directorios si no existen y guardar a CSV
        directorio = os.path.dirname(ruta_salida_csv)
        if directorio and not os.path.exists(directorio):
            os.makedirs(directorio, exist_ok=True)
            
        df.to_csv(ruta_salida_csv, encoding="utf-8")
        
        return df
