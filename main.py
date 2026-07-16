import os
import sys
import json

# Determinar directorios de forma dinámica y agregarlos al path de Python
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from modulos.modelos_ast import BloqueTexto, BloqueTitulo, BloqueIncompatible, BloqueVacio
from modulos.procesador_funcional import filtrar_nodos, mapear_nodos, consolidar_markdown
from modulos.auditoria_datos import AuditoriaDatos

def cargar_documento_json(ruta: str) -> list:
    """
    Función imperativa para cargar los datos crudos en formato JSON de Bloques.
    """
    ruta_absoluta = os.path.join(BASE_DIR, ruta)
    if not os.path.exists(ruta_absoluta):
        raise FileNotFoundError(f"No se encontró el archivo de entrada en: {ruta_absoluta}")
        
    with open(ruta_absoluta, "r", encoding="utf-8") as f:
        return json.load(f)


def construir_ast(datos_json: list, auditor: AuditoriaDatos) -> list:
    """
    Orquesta la instanciación de objetos POO (AST) a partir del JSON de entrada.
    Registra simultáneamente la telemetría inicial en la bitácora mutable.
    """
    nodos_ast = []
    for bloque_datos in datos_json:
        id_bloque = bloque_datos.get("id", "")
        tipo = bloque_datos.get("tipo", "")
        propiedades = bloque_datos.get("propiedades", {})
        
        try:
            if tipo == "titulo":
                nivel = propiedades.get("nivel", 1)
                contenido = propiedades.get("contenido", "")
                nodo = BloqueTitulo(id_bloque, contenido, nivel)
                auditor.registrar_bloque(tipo, exitoso=True)
                
            elif tipo == "texto":
                contenido = propiedades.get("contenido", "")
                negrita = propiedades.get("negrita", False)
                nodo = BloqueTexto(id_bloque, contenido, negrita)
                auditor.registrar_bloque(tipo, exitoso=True)
                
            elif tipo == "vacio":
                nodo = BloqueVacio(id_bloque)
                auditor.registrar_bloque(tipo, exitoso=True)
                
            else:
                # Estructuras complejas o desconocidas -> BloqueIncompatible
                nodo = BloqueIncompatible(id_bloque, tipo, propiedades)
                auditor.registrar_bloque(tipo, exitoso=True, corregido_prolog=True)
                
            nodos_ast.append(nodo)
            
        except Exception as e:
            print(f"Error al instanciar nodo {id_bloque} ({tipo}): {e}")
            auditor.registrar_bloque(tipo, exitoso=False, error=True)
            
    return nodos_ast


def registrar_ast_en_auditor(lista_ast: list, auditor: AuditoriaDatos):
    """
    Registra en el auditor de telemetría los nodos generados por los lectores externos.
    """
    for nodo in lista_ast:
        if isinstance(nodo, BloqueTitulo):
            auditor.registrar_bloque("titulo", exitoso=True)
        elif isinstance(nodo, BloqueTexto):
            auditor.registrar_bloque("texto", exitoso=True)
        elif isinstance(nodo, BloqueVacio):
            auditor.registrar_bloque("vacio", exitoso=True)
        elif isinstance(nodo, BloqueIncompatible):
            auditor.registrar_bloque(nodo.tipo_elemento, exitoso=True, corregido_prolog=True)


def escribir_documento_final(contenido_markdown: str, ruta_salida: str):
    """
    Persiste el resultado transpilado en un archivo Markdown plano.
    """
    ruta_absoluta = os.path.join(BASE_DIR, ruta_salida)
    directorio = os.path.dirname(ruta_absoluta)
    if directorio and not os.path.exists(directorio):
        os.makedirs(directorio, exist_ok=True)
        
    with open(ruta_absoluta, "w", encoding="utf-8") as f:
        f.write(contenido_markdown)
    print(f"[OK] Archivo transpilado guardado con éxito en: {ruta_salida}")


def main():
    print("=========================================================")
    print("      TRANSPILADOR SEMÁNTICO MULTIPARADIGMA - MVP")
    print("=========================================================")
    
    # 1. Analizar argumentos y formato de entrada
    ruta_entrada = sys.argv[1] if len(sys.argv) > 1 else "entrada/documento_origen.json"
    nombre_base = os.path.splitext(os.path.basename(ruta_entrada))[0]
    extension = os.path.splitext(ruta_entrada)[1].lower()
    
    ruta_salida_md = f"salida/{nombre_base}.md"
    ruta_salida_csv = f"salida/reporte_auditoria_{nombre_base}.csv"
    
    print(f"Procesando: {ruta_entrada} (Formato: {extension})")
    
    auditor = AuditoriaDatos()
    lista_ast = []
    
    try:
        if extension == ".json":
            datos_crudos = cargar_documento_json(ruta_entrada)
            print(f"[OK] Carga del JSON finalizada. Bloques detectados: {len(datos_crudos)}")
            lista_ast = construir_ast(datos_crudos, auditor)
            
        elif extension in [".html", ".htm"]:
            from modulos.lectores import leer_html
            lista_ast = leer_html(os.path.join(BASE_DIR, ruta_entrada))
            print(f"[OK] Carga de HTML finalizada. Elementos leídos: {len(lista_ast)}")
            registrar_ast_en_auditor(lista_ast, auditor)
            
        elif extension == ".docx":
            from modulos.lectores import leer_docx
            lista_ast = leer_docx(os.path.join(BASE_DIR, ruta_entrada))
            print(f"[OK] Carga de DOCX finalizada. Elementos leídos: {len(lista_ast)}")
            registrar_ast_en_auditor(lista_ast, auditor)
            
        elif extension == ".pdf":
            from modulos.lectores import leer_pdf
            lista_ast = leer_pdf(os.path.join(BASE_DIR, ruta_entrada))
            print(f"[OK] Carga de PDF finalizada. Elementos leídos: {len(lista_ast)}")
            registrar_ast_en_auditor(lista_ast, auditor)
            
        else:
            print(f"[ERROR] Formato de archivo no soportado: {extension}")
            sys.exit(1)
            
    except Exception as e:
        print(f"[ERROR] Error durante la lectura del archivo de entrada: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
        
    print(f"[OK] AST universal creado en memoria. Nodos instanciados: {len(lista_ast)}")
    
    # 2. Limpieza y Transformación (Funcional)
    # a. Filtrado de vacíos
    ast_filtrado = filtrar_nodos(lista_ast)
    print(f"[OK] Filtrado finalizado. Nodos restantes (útiles): {len(ast_filtrado)}")
    
    # b. Mapeo Semántico (con puente lógico a Prolog para incompatibles)
    strings_markdown = mapear_nodos(ast_filtrado)
    print("[OK] Mapeo semántico completado (Lógica Prolog consultada con éxito).")
    
    # c. Consolidación del Markdown
    documento_markdown = consolidar_markdown(strings_markdown)
    print("[OK] Consolidación reduce finalizada.")
    
    # 3. Escribir resultado en archivo
    escribir_documento_final(documento_markdown, ruta_salida_md)
    
    # 4. Monitoreo y Análisis (NumPy/Pandas)
    df_reporte = auditor.generar_reporte_analitico(ruta_salida_csv)
    
    # 5. Desplegar reporte estadístico en consola
    print("\n=========================================================")
    print("  REPORTE ANALÍTICO DE RENDIMIENTO (PANDAS & NUMPY)")
    print("=========================================================")
    print(df_reporte.to_string())
    print(f"=========================================================")
    print(f"[OK] Reporte exportado a: {ruta_salida_csv}\n")

if __name__ == "__main__":
    main()
