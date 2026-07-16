import os
import sys

# Determinar directorios del proyecto de forma dinámica
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROLOG_LOCAL_DIR = os.path.join(BASE_DIR, "swipl_local")

# Configurar variables de entorno antes de importar pyswip
os.environ["SWI_HOME_DIR"] = PROLOG_LOCAL_DIR
os.environ["LIBSWIPL_PATH"] = os.path.join(PROLOG_LOCAL_DIR, "bin", "libswipl.dll")
os.environ["PATH"] = os.path.join(PROLOG_LOCAL_DIR, "bin") + os.pathsep + os.environ.get("PATH", "")

# Agregar el directorio bin al path del sistema
sys.path.append(os.path.join(PROLOG_LOCAL_DIR, "bin"))

try:
    # pyrefly: ignore [missing-import]
    from pyswip import Prolog
    prolog = Prolog()
    
    # Prolog requiere barras inclinadas '/' para las rutas de archivos en Windows
    path_pl = os.path.join(BASE_DIR, "reglas_formato.pl").replace("\\", "/")
    prolog.consult(path_pl)
except Exception as e:
    print(f"Error crítico al inicializar el puente PySwip con SWI-Prolog local: {e}")
    sys.exit(1)


def consultar_compatibilidad(tipo_elemento: str) -> str:
    """
    Realiza una consulta lógica a Prolog para evaluar la compatibilidad del nodo.
    Retorna la acción: 'procesar_directo' o 'aplanar_estructura'.
    """
    try:
        # Consulta: evaluar_nodo(Tipo, Accion)
        consulta = f"evaluar_nodo('{tipo_elemento}', Accion)"
        resultados = list(prolog.query(consulta))
        if resultados:
            accion = resultados[0]["Accion"]
            # PySwip a veces unifica las variables como strings de bytes
            if isinstance(accion, bytes):
                return accion.decode("utf-8")
            return str(accion)
        # Si la consulta no unifica (falla), por seguridad aplanamos
        return "aplanar_estructura"
    except Exception as e:
        print(f"Advertencia: Fallo en consulta lógica Prolog para '{tipo_elemento}': {e}")
        return "aplanar_estructura"


def aplanar_estructura(metadatos_complejos: dict) -> str:
    """
    Sub-rutina imperativa en Python para desanidar datos de estructuras complejas.
    Transforma un diccionario anidado en un string plano de texto Markdown, 
    asegurando que no se pierdan datos durante la transpilación.
    """
    if not metadatos_complejos:
        return ""
    
    # Intentar obtener el campo 'datos_internos' o recorrer todo el diccionario
    datos = metadatos_complejos.get("datos_internos", "")
    if not datos:
        # Caso genérico: recopilar todos los valores no vacíos
        valores = []
        for v in metadatos_complejos.values():
            if isinstance(v, (list, tuple)):
                valores.extend(str(x) for x in v)
            elif isinstance(v, dict):
                valores.extend(str(x) for x in v.values())
            else:
                valores.append(str(v))
        datos = " - ".join(valores)
        
    if isinstance(datos, list):
        return " - ".join(str(x).strip() for x in datos)
    elif isinstance(datos, dict):
        return " - ".join(str(x).strip() for x in datos.values())
    else:
        # Si es un string u otro tipo básico, aplanamos separando comas con guiones
        datos_str = str(datos)
        if "," in datos_str:
            return " - ".join(part.strip() for part in datos_str.split(","))
        return datos_str
