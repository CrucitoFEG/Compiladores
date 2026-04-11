# 🔍 Analizador Léxico
### Compiladores — Semana 01

---

## 📥 Especificación

| Campo    | Detalle                        |
|----------|--------------------------------|
| Entrada  | Cadena de texto (código fuente)|
| Salida   | Tabla de tokens                |
| Lenguaje | Python 3                       |

---

## 📋 Algoritmo

### INICIO

**Paso 1 — Leer entrada**
> Solicitar al usuario la cadena de código fuente a analizar.

---pp

**Paso 2 — Inicializar variables**
> Establecer los valores de inicio del analizador:
- `pos = 0` → posición actual en la cadena
- `linea = 1` → contador de líneas
- `col = 1` → contador de columnas
- `tokens = []` → lista vacía de tokens

---

**Paso 3 — Bucle principal**
> Repetir **MIENTRAS** `pos < longitud(cadena)`:

#### 3a. Leer carácter actual
```
char = cadena[pos]
```

#### 3b. Ignorar espacios y tabulaciones
```
SI char == ' ' o char == '\t':
    pos++, col++, continuar
```

#### 3c. Ignorar saltos de línea
```
SI char == '\n':
    pos++, linea++, col=1, continuar
```

#### 3d. Ignorar comentarios
```
SI cadena[pos:pos+2] == '//':
    ignorar todo hasta fin de línea
    continuar
```

#### 3e. Clasificar con Expresiones Regulares

| Patrón                      | Tipo asignado    |
|-----------------------------|------------------|
| `[0-9]+\.[0-9]+`            | NUMERO_REAL      |
| `[0-9]+`                    | NUMERO_ENTERO    |
| `[a-zA-Z_][a-zA-Z0-9_]*`   | IDENTIFICADOR    |
| `"[^"]*"`                   | CADENA           |
| `== != >= <= ++ --`         | OP_COMPUESTO     |
| `= + - * / > <`             | OPERADOR         |
| `; , ( ) { } [ ]`          | DELIMITADOR      |

#### 3f. Verificar palabras reservadas
```
SI tipo == IDENTIFICADOR:
    SI lexema está en KEYWORDS:
        tipo = KEYWORD
```

#### 3g. Manejo de errores léxicos
```
SI ningún patrón coincide:
    registrar ERROR LÉXICO
    indicar línea y columna del error
```

#### 3h. Crear y registrar token
```
token = { TIPO, LEXEMA, LÍNEA, COLUMNA }
agregar token a la lista de tokens
avanzar pos y col
```

---

**Paso 4 — Mostrar resultados**
> Al terminar el bucle, presentar:
- ✅ Tabla de tokens generada
- ✅ Tabla de símbolos

---

### FIN