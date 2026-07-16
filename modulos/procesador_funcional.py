import functools
import motor_logico
from modulos.modelos_ast import NodoDocumento, BloqueTexto, BloqueTitulo, BloqueIncompatible

def filtrar_nodos(lista_ast: list) -> list:
    """
    Rutina de Filtrado (filter): Remueve bloques vacíos o metadatos de depuración
    del AST utilizando una expresión lambda y la función de orden superior filter().
    """
    return list(filter(lambda nodo: nodo.tipo_elemento != 'vacio', lista_ast))


def traducir_nodo(nodo: NodoDocumento) -> str:
    """
    Función pura de mapeo semántico. Convierte un nodo del AST a su representación
    en Markdown. Si encuentra un BloqueIncompatible, desvía el flujo al motor lógico
    para resolver el conflicto antes de retornar la cadena de Markdown.
    """
    if isinstance(nodo, BloqueTitulo):
        return nodo.obtener_sintaxis_base()
    
    elif isinstance(nodo, BloqueTexto):
        return nodo.obtener_sintaxis_base()
    
    elif isinstance(nodo, BloqueIncompatible):
        # Desvío de flujo a Prolog
        accion = motor_logico.consultar_compatibilidad(nodo.tipo_elemento)
        if accion == 'aplanar_estructura':
            return motor_logico.aplanar_estructura(nodo.metadatos_complejos)
        else:
            try:
                return nodo.obtener_sintaxis_base()
            except NotImplementedError:
                # Si Prolog no unifica o hay error, aplanamos por seguridad
                return motor_logico.aplanar_estructura(nodo.metadatos_complejos)
                
    # Comportamiento por defecto
    return ""


def mapear_nodos(lista_ast: list) -> list:
    """
    Rutina de Mapeo Semántico (map): Aplica la función pura traducir_nodo a cada
    elemento de la lista AST, transformándola en una lista de cadenas Markdown.
    """
    return list(map(lambda nodo: traducir_nodo(nodo), lista_ast))


def consolidar_markdown(lista_strings: list) -> str:
    """
    Rutina de Consolidación (reduce): Utiliza functools.reduce() para concatenar
    todas las cadenas de texto Markdown resultantes en un único bloque de texto.
    """
    if not lista_strings:
        return ""
    # Concatenamos separando los bloques por doble salto de línea para formatear Markdown
    return functools.reduce(lambda ac, x: ac + "\n\n" + x, lista_strings)
