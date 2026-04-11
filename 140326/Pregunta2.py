import re
# Cruz Francisco Estrada Gregorio 7690 5339
# Pregunta 2 Compiladores
# Se programa en python
# ─── Definición de tokens ───
TOKEN_SPEC = [
    ('RESERVADA',    r'\b(int|float|double|char|bool|string|if|else|while|for|return|void|true|false)\b'),
    ('FLOTANTE',     r'\d+\.\d+'),
    ('ENTERO',       r'\d+'),
    ('IDENTIFICADOR',r'[a-zA-Z_]\w*'),
    ('OP_ASIGNACION',r'=(?!=)'),
    ('OP_RELACIONAL', r'==|!=|<=|>=|<|>'),
    ('OP_ARITMETICO',r'[+\-*/%]'),
    ('OP_LOGICO',    r'&&|\|\||\!'),
    ('PUNTUACION',   r'[,.\(\)\{\}\[\]]'),
    ('fin',          r'[;]'),
    ('CADENA',       r'"[^"]*"'),
    ('ESPACIO',      r'[ \t]+'),
    ('NEWLINE',      r'\n'),
    ('DESCONOCIDO',  r'.'),
]

PATRON = re.compile('|'.join(f'(?P<{n}>{p})' for n, p in TOKEN_SPEC))

def analizar(codigo):
    tokens = []
    orden, fila, col_inicio_fila = 1, 1, 0

    for m in PATRON.finditer(codigo):
        tipo  = m.lastgroup
        texto = m.group()
        col   = m.start() - col_inicio_fila + 1

        if tipo == 'NEWLINE':
            fila += 1
            col_inicio_fila = m.end()
        elif tipo == 'ESPACIO':
            pass
        else:
            tokens.append((orden, texto, tipo, fila, col))
            orden += 1

    return tokens

def imprimir_tabla(tokens):
    print(f"\n{'#':<5} {'Texto':<15} {'Token':<18} {'Fila':<6} {'Columna'}")
    print('-' * 55)
    for orden, texto, tipo, fila, col in tokens:
        print(f"{orden:<5} {texto:<15} {tipo:<18} {fila:<6} {col}")

# ─── Programa principal ───
if __name__ == '__main__':
    codigo = input("Ingrese la cadena a analizar:\n> ")
    tokens = analizar(codigo)
    imprimir_tabla(tokens)