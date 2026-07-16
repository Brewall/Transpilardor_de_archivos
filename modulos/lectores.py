import os
from bs4 import BeautifulSoup
from docx import Document
import pdfplumber

from modulos.modelos_ast import BloqueTexto, BloqueTitulo, BloqueIncompatible, BloqueVacio

def leer_html(ruta_archivo: str) -> list:
    """
    Lee un archivo HTML y lo transforma en una lista de nodos del AST.
    """
    if not os.path.exists(ruta_archivo):
        raise FileNotFoundError(f"No existe el archivo HTML: {ruta_archivo}")
        
    nodos = []
    with open(ruta_archivo, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        
    container = soup.body if soup.body else soup
    elementos = container.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "table"])
    
    for idx, el in enumerate(elementos):
        id_bloque = f"html-b{idx}"
        tag = el.name
        
        if tag.startswith("h"):
            try:
                nivel = int(tag[1])
            except ValueError:
                nivel = 1
            nodos.append(BloqueTitulo(id_bloque, el.get_text().strip(), nivel))
            
        elif tag == "p":
            # Verificar si contiene alguna sección en negrita (b o strong)
            es_negrita = bool(el.find(["strong", "b"]))
            text = el.get_text().strip()
            if text:
                nodos.append(BloqueTexto(id_bloque, text, es_negrita))
            
        elif tag == "table":
            # Extraer celdas de la tabla para la resolución Prolog
            celdas = []
            for td in el.find_all("td"):
                txt = td.get_text().strip()
                if txt and txt not in celdas:
                    celdas.append(txt)
            datos_internos = ", ".join(celdas)
            nodos.append(BloqueIncompatible(id_bloque, "tabla_compleja_anidada", {"datos_internos": datos_internos}))
            
    return nodos


def leer_docx(ruta_archivo: str) -> list:
    """
    Lee un archivo Word DOCX conservando el orden de párrafos y tablas,
    transformándolo en una lista de nodos del AST.
    """
    if not os.path.exists(ruta_archivo):
        raise FileNotFoundError(f"No existe el archivo DOCX: {ruta_archivo}")
        
    doc = Document(ruta_archivo)
    nodos = []
    
    idx = 0
    # Iterar por el cuerpo XML del documento para mantener el orden secuencial de párrafos y tablas
    for child in doc.element.body:
        tag = child.tag
        id_bloque = f"docx-b{idx}"
        idx += 1
        
        if tag.endswith("p"):
            from docx.text.paragraph import Paragraph
            p = Paragraph(child, doc)
            text = p.text.strip()
            if not text:
                continue
                
            style_name = p.style.name if p.style else ""
            if style_name.startswith("Heading"):
                try:
                    nivel = int(style_name.split()[-1])
                except (ValueError, IndexError):
                    nivel = 1
                nodos.append(BloqueTitulo(id_bloque, text, nivel))
            else:
                # Comprobar si algún fragmento (run) del párrafo es negrita
                es_negrita = any(run.bold for run in p.runs)
                nodos.append(BloqueTexto(id_bloque, text, es_negrita))
                
        elif tag.endswith("tbl"):
            from docx.table import Table
            t = Table(child, doc)
            celdas = []
            for row in t.rows:
                for cell in row.cells:
                    txt = cell.text.strip()
                    if txt and txt not in celdas:
                        celdas.append(txt)
            datos_internos = ", ".join(celdas)
            nodos.append(BloqueIncompatible(id_bloque, "tabla_compleja_anidada", {"datos_internos": datos_internos}))
            
    return nodos


def leer_pdf(ruta_archivo: str) -> list:
    """
    Lee un archivo PDF y extrae texto e información de tablas,
    devolviendo una lista de nodos del AST mediante heurísticas.
    """
    if not os.path.exists(ruta_archivo):
        raise FileNotFoundError(f"No existe el archivo PDF: {ruta_archivo}")
        
    nodos = []
    idx = 0
    
    with pdfplumber.open(ruta_archivo) as pdf:
        for page_num, page in enumerate(pdf.pages):
            # 1. Extraer texto por líneas
            text = page.extract_text()
            if text:
                lineas = text.split("\n")
                for line in lineas:
                    line = line.strip()
                    if not line:
                        continue
                    idx += 1
                    id_bloque = f"pdf-p{page_num}-l{idx}"
                    
                    # Heurística para títulos de PDF:
                    # - Primera línea del documento es Título 1.
                    # - Líneas todas en mayúsculas de longitud corta (< 60 caracteres) son Título 2.
                    es_titulo_principal = (page_num == 0 and idx == 1)
                    es_subtitulo = line.isupper() and len(line) < 60
                    
                    if es_titulo_principal:
                        nodos.append(BloqueTitulo(id_bloque, line, 1))
                    elif es_subtitulo:
                        nodos.append(BloqueTitulo(id_bloque, line, 2))
                    else:
                        nodos.append(BloqueTexto(id_bloque, line, es_negrita=False))
            
            # 2. Extraer tablas de la página
            tablas = page.extract_tables()
            for t_idx, tabla in enumerate(tablas):
                celdas = []
                for fila in tabla:
                    for celda in fila:
                        if celda:
                            val = str(celda).strip()
                            if val and val not in celdas:
                                celdas.append(val)
                datos_internos = ", ".join(celdas)
                id_bloque = f"pdf-p{page_num}-t{t_idx}"
                nodos.append(BloqueIncompatible(id_bloque, "tabla_compleja_anidada", {"datos_internos": datos_internos}))
                
    return nodos
