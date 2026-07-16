# Transpilador Semántico Multiparadigma - MVP

Este proyecto es un **Motor de Transpilación Semántica Universal** en etapa de Producto Mínimo Viable (MVP). Su objetivo principal es resolver la problemática del aislamiento estructural de datos (Vendor Lock-in) al exportar documentos de plataformas basadas en bloques (como Notion) o formatos enriquecidos (.docx, HTML, PDF) hacia estándares abiertos de texto plano con marcado ligero (Markdown), garantizando que no exista pérdida de información.

La arquitectura del sistema destaca por la hibridación de paradigmas de programación en un pipeline desacoplado:
1.  **Programación Orientada a Objetos (POO):** Para el modelado jerárquico del documento en memoria a través de un Árbol de Sintaxis Abstracta (AST) universal.
2.  **Programación Funcional:** Para la depuración, mapeo semántico y consolidación final inmutable del documento.
3.  **Programación Lógica (Prolog):** Como motor de inferencia y resolución de conflictos de formato mediante backtracking (búsqueda con retroceso).
4.  **Ciencia de Datos (Pandas & NumPy):** Para auditar la integridad del proceso de conversión y calcular tasas estadísticas de éxito de forma vectorizada.

---

## Estructura del Proyecto

La estructura del proyecto está organizada de la siguiente manera:

```text
├── entrada/                   # Carpeta para archivos origen (.json, .html, .docx, .pdf)
├── salida/                    # Carpeta de salida para documentos .md y reportes analíticos .csv
├── modulos/                   # Módulos del núcleo del transpilador (Python)
│   ├── __init__.py
│   ├── auditoria_datos.py     # Auditoría del proceso (Pandas + NumPy)
│   ├── lectores.py            # Lectores de archivos fuente (BS4, python-docx, pdfplumber)
│   ├── modelos_ast.py         # Clases y jerarquía de nodos del AST (POO)
│   └── procesador_funcional.py# Pipeline inmutable de transformación (filter, map, reduce)
├── swipl_local/               # Binarios y archivos de biblioteca locales de SWI-Prolog (para Windows)
├── main.py                    # Orquestador y punto de entrada de la aplicación
├── motor_logico.py            # Puente de comunicación de Python a Prolog (via PySwip)
├── reglas_formato.pl          # Base de conocimiento y reglas lógicas (Prolog)
├── .gitignore                 # Configuración de exclusión para Git
└── README.md                  # Documentación del proyecto
```

---

## Requisitos Previos

1.  **Python 3.10 o superior**
2.  **SWI-Prolog (64-bit):**
    *   Este proyecto ya incluye una instalación portable y local de SWI-Prolog en la carpeta `swipl_local/` para facilitar su ejecución en entornos Windows sin necesidad de configuraciones globales en el sistema.
    *   Si ejecutas el proyecto en otro sistema operativo (Linux/macOS), deberás instalar SWI-Prolog y asegurarte de configurar las variables de entorno `SWI_HOME_DIR` y `LIBSWIPL_PATH` en el archivo `motor_logico.py`.

---

## Instalación y Configuración

Sigue estos pasos para preparar el entorno de ejecución:

1.  **Clonar el repositorio:**
    ```bash
    git clone https://github.com/tu-usuario/nombre-repositorio.git
    cd nombre-repositorio
    ```

2.  **Crear y activar un entorno virtual de Python:**
    *   En **Windows (PowerShell):**
        ```powershell
        python -m venv .venv
        .venv\Scripts\Activate.ps1
        ```
    *   En **macOS/Linux:**
        ```bash
        python3 -m venv .venv
        source .venv/bin/activate
        ```

3.  **Instalar dependencias necesarias:**
    ```bash
    pip install pandas numpy beautifulsoup4 python-docx pdfplumber pyswip
    ```

---

## Ejecución del Transpilador

El transpilador se ejecuta desde la consola pasando como argumento la ruta del archivo que deseas convertir. Soporta formatos `.json`, `.html`, `.docx` y `.pdf`.

### Ejemplos de uso:

*   **Procesar un archivo JSON:**
    ```bash
    python main.py entrada/documento_origen.json
    ```

*   **Procesar un archivo de Word (.docx):**
    ```bash
    python main.py entrada/documento.docx
    ```

*   **Procesar un documento PDF:**
    ```bash
    python main.py entrada/documento.pdf
    ```

*   **Procesar una página HTML:**
    ```bash
    python main.py entrada/documento.html
    ```

### Resultados de la Ejecución:
Al terminar de ejecutarse, el transpilador generará dos archivos en la carpeta `salida/`:
1.  **`salida/<nombre_archivo>.md`:** El archivo resultante convertido a Markdown plano.
2.  **`salida/reporte_auditoria_<nombre_archivo>.csv`:** Reporte analítico detallado con las métricas de rendimiento y conversión de cada bloque.

---

## Integración de Paradigmas en el Código

*   **Lectores y Carga (`modulos/lectores.py`):** Utilizan librerías especializadas para leer código binario o de marcado y lo convierten en instancias del modelo POO.
*   **AST (`modulos/modelos_ast.py`):** Define clases concretas que heredan de una clase base abstracta `NodoDocumento`.
*   **Pipeline Funcional (`modulos/procesador_funcional.py`):** Aplica transformaciones inmutables sobre el AST. Usa `filter()` para remover bloques vacíos, `map()` para invocar la traducción de formato y `reduce()` para unir las piezas en un solo string Markdown.
*   **Resolución Lógica (`motor_logico.py` y `reglas_formato.pl`):** En caso de detectar bloques marcados como "incompatibles" (como tablas o elementos anidados complejos), el transpilador interrumpe la ejecución lineal y consulta a la base de conocimientos Prolog. El motor lógico unifica el tipo de bloque y devuelve si es compatible o si debe aplicarse una regla de retroceso (backtracking) para aplanar la estructura sin perder información.
*   **Reportes Estadísticos (`modulos/auditoria_datos.py`):** Un DataFrame de Pandas consolida la bitácora de telemetría y calcula porcentajes de conversión de forma vectorizada usando NumPy para asegurar eficiencia.
