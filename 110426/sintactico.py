#!/usr/bin/env python3
# =============================================================
#  ANALIZADOR SINTÁCTICO  –  JSON simplificado
#  Entrada  : salida.token
#  Salida   : sintactico.json
# =============================================================
#
#  Gramática JSON simplificada:
#
#  json     → valor
#  valor    → objeto | arreglo | CADENA | ENTERO | DECIMAL
#           | BOOLEANO | NULO
#  objeto   → LLAVE_AB pares LLAVE_CE
#           | LLAVE_AB LLAVE_CE
#  pares    → par (COMA par)*
#  par      → CADENA DOSPUNTOS valor
#  arreglo  → CORCH_AB elementos CORCH_CE
#           | CORCH_AB CORCH_CE
#  elementos→ valor (COMA valor)*
#
# =============================================================

import sys
import json

# ─────────────────────────────────────────────
#  Tipos de token (deben coincidir con lexico.py)
# ─────────────────────────────────────────────
TK_LLAVE_AB  = "LLAVE_AB"
TK_LLAVE_CE  = "LLAVE_CE"
TK_CORCH_AB  = "CORCH_AB"
TK_CORCH_CE  = "CORCH_CE"
TK_DOSPUNTOS = "DOSPUNTOS"
TK_COMA      = "COMA"
TK_CADENA    = "CADENA"
TK_ENTERO    = "ENTERO"
TK_DECIMAL   = "DECIMAL"
TK_BOOL      = "BOOLEANO"
TK_NULO      = "NULO"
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
#  Leer archivo .token
# ─────────────────────────────────────────────
def leer_tokens(ruta):
    tokens = []
    with open(ruta, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.rstrip('\n')
            if linea.startswith('#') or linea.strip() == '':
                continue
            partes = linea.split('|')
            if len(partes) != 4:
                continue
            tipo, valor_str, fila_str, col_str = partes
            fila    = int(fila_str)
            columna = int(col_str)

            # Convertir valor_str al tipo Python correcto
            try:
                valor = eval(valor_str)   # repr() → eval() es seguro aquí (datos propios)
            except Exception:
                valor = valor_str

            tokens.append(Token(tipo, valor, fila, columna))
    return tokens

# ─────────────────────────────────────────────
#  Analizador Sintáctico (descenso recursivo)
# ─────────────────────────────────────────────
class AnalizadorSintactico:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0

    # ── utilidades ────────────────────────────
    def _actual(self):
        return self.tokens[self.pos]

    def _consumir(self, tipo_esperado):
        tk = self._actual()
        if tk.tipo != tipo_esperado:
            raise SyntaxError(
                f"[Sintáctico] Se esperaba {tipo_esperado} "
                f"pero se encontró {tk.tipo} "
                f"(valor={repr(tk.valor)}) "
                f"en fila {tk.fila}, col {tk.columna}"
            )
        self.pos += 1
        return tk

    # ── reglas de la gramática ─────────────────

    def parse_json(self):
        """json → valor"""
        resultado = self.parse_valor()
        self._consumir(TK_EOF)
        return resultado

    def parse_valor(self):
        """valor → objeto | arreglo | CADENA | ENTERO | DECIMAL | BOOLEANO | NULO"""
        tk = self._actual()

        if tk.tipo == TK_LLAVE_AB:
            return self.parse_objeto()
        elif tk.tipo == TK_CORCH_AB:
            return self.parse_arreglo()
        elif tk.tipo == TK_CADENA:
            self.pos += 1
            return tk.valor
        elif tk.tipo == TK_ENTERO:
            self.pos += 1
            return tk.valor
        elif tk.tipo == TK_DECIMAL:
            self.pos += 1
            return tk.valor
        elif tk.tipo == TK_BOOL:
            self.pos += 1
            return tk.valor
        elif tk.tipo == TK_NULO:
            self.pos += 1
            return None
        else:
            raise SyntaxError(
                f"[Sintáctico] Valor inesperado: {tk.tipo} "
                f"(valor={repr(tk.valor)}) "
                f"en fila {tk.fila}, col {tk.columna}"
            )

    def parse_objeto(self):
        """objeto → LLAVE_AB pares LLAVE_CE | LLAVE_AB LLAVE_CE"""
        self._consumir(TK_LLAVE_AB)
        obj = {}
        if self._actual().tipo != TK_LLAVE_CE:
            obj = self.parse_pares()
        self._consumir(TK_LLAVE_CE)
        return obj

    def parse_pares(self):
        """pares → par (COMA par)*"""
        resultado = {}
        clave, valor = self.parse_par()
        resultado[clave] = valor
        while self._actual().tipo == TK_COMA:
            self._consumir(TK_COMA)
            clave, valor = self.parse_par()
            resultado[clave] = valor
        return resultado

    def parse_par(self):
        """par → CADENA DOSPUNTOS valor"""
        tk_clave = self._consumir(TK_CADENA)
        self._consumir(TK_DOSPUNTOS)
        valor = self.parse_valor()
        return tk_clave.valor, valor

    def parse_arreglo(self):
        """arreglo → CORCH_AB elementos CORCH_CE | CORCH_AB CORCH_CE"""
        self._consumir(TK_CORCH_AB)
        arreglo = []
        if self._actual().tipo != TK_CORCH_CE:
            arreglo = self.parse_elementos()
        self._consumir(TK_CORCH_CE)
        return arreglo

    def parse_elementos(self):
        """elementos → valor (COMA valor)*"""
        resultado = [self.parse_valor()]
        while self._actual().tipo == TK_COMA:
            self._consumir(TK_COMA)
            resultado.append(self.parse_valor())
        return resultado

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    entrada = "salida.token"
    salida  = "sintactico.json"

    if len(sys.argv) >= 2:
        entrada = sys.argv[1]
    if len(sys.argv) >= 3:
        salida = sys.argv[2]

    try:
        tokens = leer_tokens(entrada)
    except FileNotFoundError:
        print(f"[Error] No se encontró el archivo '{entrada}'")
        sys.exit(1)

    parser = AnalizadorSintactico(tokens)
    try:
        arbol = parser.parse_json()
    except SyntaxError as e:
        print(e)
        sys.exit(1)

    with open(salida, 'w', encoding='utf-8') as f:
        json.dump(arbol, f, ensure_ascii=False, indent=4)

    print(f"Análisis sintáctico completado.")
    print(f"  Entrada : {entrada}")
    print(f"  Salida  : {salida}")
    print(f"  Árbol parseado:")
    print(json.dumps(arbol, ensure_ascii=False, indent=4))