```mermaid
flowchart TD
    A([INICIO]) --> B[Leer cadena de entrada]
    B --> C[Inicializar: pos=0, linea=1, col=1, tokens=lista vacía]
    C --> D{¿pos menor que longitud cadena?}
    D -->|NO| Z([FIN - Mostrar tabla de tokens])
    D -->|SÍ| E[char = cadena pos actual]
    E --> F{¿Es espacio\no tabulación?}
    F -->|SÍ| G[pos++ col++ ]
    G --> D
    F -->|NO| H{¿Es salto\nde línea?}
    H -->|SÍ| I[pos++ linea++ col=1]
    I --> D
    H -->|NO| J{¿Es comentario\n// ?}
    J -->|SÍ| K[Ignorar hasta\nfin de línea]
    K --> D
    J -->|NO| L[Aplicar expresiones\nregulares al lexema]
    L --> M{¿Coincide\nalgún patrón?}
    M -->|NO| N[Registrar\nERROR LÉXICO\nlínea y columna]
    N --> D
    M -->|SÍ| O[Obtener tipo y lexema]
    O --> P{¿Tipo es\nIDENTIFICADOR?}
    P -->|SÍ| Q{¿Lexema está\nen KEYWORDS?}
    Q -->|SÍ| R[Cambiar tipo\na KEYWORD]
    Q -->|NO| S[Mantener tipo\nIDENTIFICADOR]
    R --> T[Crear token\nTIPO - LEXEMA - LINEA - COLUMNA]
    S --> T
    P -->|NO| T
    T --> U[Agregar token\na la lista]
    U --> V[Avanzar pos y col]
    V --> D
```