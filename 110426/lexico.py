#!/usr/bin/env python3
# =============================================================
#  ANALIZADOR LÉXICO  –  JSON simplificado
#  Entrada  : original.json
#  Salida   : salida.token
# =============================================================

import sys

# ─────────────────────────────────────────────
#  Tipos de token reconocidos
# ─────────────────────────────────────────────
TK_LLAVE_AB  = "LLAVE_AB"    # {
TK_LLAVE_CE  = "LLAVE_CE"    # }
TK_CORCH_AB  = "CORCH_AB"    # [
TK_CORCH_CE  = "CORCH_CE"    # ]
TK_DOSPUNTOS = "DOSPUNTOS"   # :
TK_COMA      = "COMA"        # ,
TK_CADENA    = "CADENA"      # "texto"
TK_ENTERO    = "ENTERO"      # 123
TK_DECIMAL   = "DECIMAL"     # 3.14
TK_BOOL      = "BOOLEANO"    # true / false
TK_NULO      = "NULO"        # null
TK_EOF       = "EOF"

# ─────────────────────────────────────────────
#  Clase Token
# ─────────────────────────────────────────────
class Token:
    def __init__(self, tipo, valor, fila, columna):
        self.tipo    = tipo
        self.valor   = valor
        self.fila    = fila
        self.columna = columna

    def __str__(self):
        return f"<{self.tipo}, {repr(self.valor)}, fila={self.fila}, col={self.columna}>"

# ─────────────────────────────────────────────
#  Analizador Léxico
# ─────────────────────────────────────────────
class AnalizadorLexico:
    def __init__(self, fuente: str):
        self.fuente  = fuente
        self.pos     = 0
        self.fila    = 1
        self.columna = 1
        self.tokens  = []

    # ── utilidades de lectura ──────────────────
    def _actual(self):
        if self.pos < len(self.fuente):
            return self.fuente[self.pos]
        return None

    def _avanzar(self):
        ch = self.fuente[self.pos]
        self.pos += 1
        if ch == '\n':
            self.fila += 1
            self.columna = 1
        else:
            self.columna += 1
        return ch

    def _saltar_blancos(self):
        while self.pos < len(self.fuente) and self._actual() in ' \t\r\n':
            self._avanzar()

    # ── leer cadena entre comillas ─────────────
    def _leer_cadena(self):
        col_ini = self.columna
        fil_ini = self.fila
        self._avanzar()          # consume "
        resultado = []
        while self.pos < len(self.fuente):
            ch = self._avanzar()
            if ch == '\\':       # escape
                sig = self._avanzar()
                escapes = {'"': '"', '\\': '\\', '/': '/',
                           'n': '\n', 'r': '\r', 't': '\t',
                           'b': '\b', 'f': '\f'}
                resultado.append(escapes.get(sig, sig))
            elif ch == '"':
                break
            else:
                resultado.append(ch)
        return Token(TK_CADENA, ''.join(resultado), fil_ini, col_ini)

    # ── leer número ────────────────────────────
    def _leer_numero(self):
        col_ini = self.columna
        fil_ini = self.fila
        buf = []
        es_decimal = False
        if self._actual() == '-':
            buf.append(self._avanzar())
        while self.pos < len(self.fuente) and self._actual().isdigit():
            buf.append(self._avanzar())
        if self.pos < len(self.fuente) and self._actual() == '.':
            es_decimal = True
            buf.append(self._avanzar())
            while self.pos < len(self.fuente) and self._actual().isdigit():
                buf.append(self._avanzar())
        texto = ''.join(buf)
        tipo  = TK_DECIMAL if es_decimal else TK_ENTERO
        valor = float(texto) if es_decimal else int(texto)
        return Token(tipo, valor, fil_ini, col_ini)

    # ── leer literal (true/false/null) ─────────
    def _leer_literal(self):
        col_ini = self.columna
        fil_ini = self.fila
        buf = []
        while self.pos < len(self.fuente) and self._actual().isalpha():
            buf.append(self._avanzar())
        texto = ''.join(buf)
        if texto == 'true':
            return Token(TK_BOOL, True,  fil_ini, col_ini)
        elif texto == 'false':
            return Token(TK_BOOL, False, fil_ini, col_ini)
        elif texto == 'null':
            return Token(TK_NULO, None,  fil_ini, col_ini)
        else:
            raise SyntaxError(f"[Léxico] Literal desconocido '{texto}' en fila {fil_ini}, col {col_ini}")

    # ── tokenizar todo ─────────────────────────
    def tokenizar(self):
        simples = {
            '{': TK_LLAVE_AB,
            '}': TK_LLAVE_CE,
            '[': TK_CORCH_AB,
            ']': TK_CORCH_CE,
            ':': TK_DOSPUNTOS,
            ',': TK_COMA,
        }
        while self.pos < len(self.fuente):
            self._saltar_blancos()
            if self.pos >= len(self.fuente):
                break
            ch = self._actual()
            fil = self.fila
            col = self.columna

            if ch in simples:
                self._avanzar()
                self.tokens.append(Token(simples[ch], ch, fil, col))
            elif ch == '"':
                self.tokens.append(self._leer_cadena())
            elif ch == '-' or ch.isdigit():
                self.tokens.append(self._leer_numero())
            elif ch.isalpha():
                self.tokens.append(self._leer_literal())
            else:
                raise SyntaxError(f"[Léxico] Carácter inesperado '{ch}' en fila {fil}, col {col}")

        self.tokens.append(Token(TK_EOF, None, self.fila, self.columna))
        return self.tokens

# ─────────────────────────────────────────────
#  Guardar tokens en archivo .token
# ─────────────────────────────────────────────
def guardar_tokens(tokens, ruta_salida):
    with open(ruta_salida, 'w', encoding='utf-8') as f:
        f.write("# Archivo de tokens generado por el Analizador Léxico\n")
        f.write(f"# Total de tokens: {len(tokens)}\n")
        f.write("#\n")
        f.write("# FORMATO:  TIPO | VALOR | FILA | COLUMNA\n")
        f.write("#\n")
        for tk in tokens:
            valor_str = repr(tk.valor) if tk.valor is not None else "None"
            f.write(f"{tk.tipo}|{valor_str}|{tk.fila}|{tk.columna}\n")

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    entrada = "original.json"
    salida  = "salida.token"

    if len(sys.argv) >= 2:
        entrada = sys.argv[1]
    if len(sys.argv) >= 3:
        salida = sys.argv[2]

    try:
        with open(entrada, 'r', encoding='utf-8') as f:
            fuente = f.read()
    except FileNotFoundError:
        print(f"[Error] No se encontró el archivo '{entrada}'")
        sys.exit(1)

    lexico = AnalizadorLexico(fuente)
    try:
        tokens = lexico.tokenizar()
    except SyntaxError as e:
        print(e)
        sys.exit(1)

    guardar_tokens(tokens, salida)

    print(f"Análisis léxico completado.")
    print(f"  Entrada : {entrada}")
    print(f"  Salida  : {salida}")
    print(f"  Tokens generados: {len(tokens)}")
    print()
    print("Tokens encontrados:")
    for tk in tokens:
        print(f"  {tk}")