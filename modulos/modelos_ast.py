from abc import ABC, abstractmethod

class NodoDocumento(ABC):
    """
    Clase Abstracta Base que representa un nodo en el Árbol de Sintaxis Abstracta (AST)
    del documento.
    """
    def __init__(self, id_bloque: str, tipo_elemento: str):
        self.id_bloque = id_bloque
        self.tipo_elemento = tipo_elemento

    @abstractmethod
    def obtener_sintaxis_base(self) -> str:
        """
        Método abstracto para obtener la sintaxis nativa directa de Markdown.
        Si el bloque no posee traducción directa, lanzará NotImplementedError.
        """
        pass


class BloqueTexto(NodoDocumento):
    """
    Representa un párrafo estándar de texto, opcionalmente formateado en negrita.
    """
    def __init__(self, id_bloque: str, contenido: str, es_negrita: bool = False):
        super().__init__(id_bloque, "texto")
        self.contenido = contenido
        self.es_negrita = es_negrita

    def obtener_sintaxis_base(self) -> str:
        if self.es_negrita:
            return f"**{self.contenido}**"
        return self.contenido


class BloqueTitulo(NodoDocumento):
    """
    Representa un encabezado jerárquico (ej. # Título, ## Subtítulo).
    """
    def __init__(self, id_bloque: str, contenido: str, nivel: int):
        super().__init__(id_bloque, "titulo")
        self.contenido = contenido
        self.nivel = nivel

    def obtener_sintaxis_base(self) -> str:
        # Generar los caracteres '#' correspondientes al nivel del título
        prefijo = "#" * self.nivel
        return f"{prefijo} {self.contenido}"


class BloqueIncompatible(NodoDocumento):
    """
    Representa estructuras complejas o anidadas (ej. tablas, bases de datos)
    que no poseen una traducción de sintaxis base directa a Markdown.
    """
    def __init__(self, id_bloque: str, tipo_elemento: str, metadatos_complejos: dict):
        super().__init__(id_bloque, tipo_elemento)
        self.metadatos_complejos = metadatos_complejos

    def obtener_sintaxis_base(self) -> str:
        raise NotImplementedError(
            f"El bloque de tipo '{self.tipo_elemento}' es incompatible y no posee traducción directa. "
            "Debe resolverse mediante la capa de resolución de conflictos lógicos."
        )


class BloqueVacio(NodoDocumento):
    """
    Representa un bloque vacío o marcador de depuración que será filtrado.
    """
    def __init__(self, id_bloque: str):
        super().__init__(id_bloque, "vacio")

    def obtener_sintaxis_base(self) -> str:
        return ""
