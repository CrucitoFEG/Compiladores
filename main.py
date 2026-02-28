import re

# ── Tabla de palabras reservadas ─────────────────────────────
KEYWORDS = {
    "int","float","double","char","bool","string",
    "if","else","while","for","do","switch","case",
    "return","void","class","public","private","true","false"
}

# ── Patrones de Expresiones Regulares (Paso 4) ───────────────
PATRONES = [
    ("NUMERO_REAL",      r"[0-9]+\.[0-9]+"),
    ("NUMERO_ENTERO",    r"[0-9]+"),
    ("IDENTIFICADOR",    r"[a-zA-Z_][a-zA-Z0-9_]*"),
    ("CADENA",           r'"[^"]*"'),
    ("OP_COMPUESTO",     r"==|!=|>=|<=|\+\+|--"),
    ("OPERADOR",         r"[=+\-*/><]"),
    ("DELIMITADOR",      r"[;,(){}\[\]]"),
]

# ── Función principal: analizar_lexico() ─────────────────────
def analizar_lexico(cadena):
    tokens, tabla_simbolos = [], {}
    pos, linea, col = 0, 1, 1

    while pos < len(cadena):
        char = cadena[pos]

        # Paso 2 — Ignorar espacios y tabulaciones
        if char in ' \t':
            pos += 1; col += 1; continue

        # Saltos de línea
        if char == '\n':
            pos += 1; linea += 1; col = 1; continue

        # Comentarios de línea //
        if cadena[pos:pos+2] == '//':
            while pos < len(cadena) and cadena[pos] != '\n':
                pos += 1
            continue

        # Pasos 3-4: intentar cada patrón
        matched = False
        for tipo, patron in PATRONES:
            m = re.match(patron, cadena[pos:])
            if m:
                lexema = m.group(0)

                # Paso 5: verificar keyword
                if tipo == 'IDENTIFICADOR' and lexema in KEYWORDS:
                    tipo = 'KEYWORD'

                token = (tipo, lexema, linea, col)
                tokens.append(token)

                # Paso 8: tabla de símbolos
                if tipo in ('IDENTIFICADOR', 'KEYWORD'):
                    tabla_simbolos[lexema] = {'tipo': tipo, 'linea': linea, 'col': col}

                col += len(lexema)
                pos += len(lexema)
                matched = True
                break

        if not matched:
            print(f'ERROR LÉXICO: carácter inválido "{char}" L{linea}:C{col}')
            pos += 1; col += 1

    return tokens, tabla_simbolos

# ── Mostrar resultados ───────────────────────────────────────
def mostrar_tabla(tokens, tabla_simbolos):
    print(f'\n{"="*60}')
    print(f'{"TABLA DE TOKENS":^60}')
    print(f'{"="*60}')
    print(f'{"ITER":<6}{"LEXEMA":<14}{"TIPO":<22}{"LINEA":<7}{"COL"}')
    print('-'*60)
    for i, (tipo, lex, ln, cl) in enumerate(tokens, 1):
        print(f'{i:<6}{lex:<14}{tipo:<22}{ln:<7}{cl}')

    print(f'\n{"="*60}')
    print(f'{"TABLA DE SÍMBOLOS":^60}')
    print(f'{"="*60}')
    print(f'{"NOMBRE":<16}{"TIPO":<20}{"LINEA":<7}{"COL"}')
    print('-'*60)
    for nombre, info in tabla_simbolos.items():
        print(f'{nombre:<16}{info["tipo"]:<20}{info["linea"]:<7}{info["col"]}')

# ── Ejecución principal ──────────────────────────────────────
if __name__ == '__main__':
    entrada = input('Ingrese expresión: ')
    tokens, tabla = analizar_lexico(entrada)
    mostrar_tabla(tokens, tabla)
