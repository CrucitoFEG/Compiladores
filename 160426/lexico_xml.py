#!/usr/bin/env python3
# =============================================================
#  ANALIZADOR LÉXICO  –  XML simplificado
#  Entrada  : original.xml
#  Salida   : salida.token
# =============================================================
#
#  Tokens reconocidos:
#
#  ETIQUETA_AB    <nombre>        etiqueta de apertura
#  ETIQUETA_CE    </nombre>       etiqueta de cierre
#  ETIQUETA_VACIA <nombre/>       etiqueta auto-cerrada
#  TEXTO          contenido entre etiquetas
#  DECL_XML       <?xml ... ?>    declaración XML (opcional)
#  EOF
#
# =============================================================

import sys
import re

# ─────────────────────────────────────────────
#  Tipos de token
# ─────────────────────────────────────────────
TK_ETIQUETA_AB    = "ETIQUETA_AB"
TK_ETIQUETA_CE    = "ETIQUETA_CE"
TK_ETIQUETA_VACIA = "ETIQUETA_VACIA"
TK_TEXTO          = "TEXTO"
TK_DECL_XML       = "DECL_XML"
TK_EOF            = "EOF"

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

    # ── utilidades ────────────────────────────
    def _actual(self):
        return self.fuente[self.pos] if self.pos < len(self.fuente) else None

    def _avanzar(self):
        ch = self.fuente[self.pos]
        self.pos += 1
        if ch == '\n':
            self.fila    += 1
            self.columna  = 1
        else:
            self.columna += 1
        return ch

    def _peek(self, offset=1):
        idx = self.pos + offset
        return self.fuente[idx] if idx < len(self.fuente) else None

    # ── leer hasta patrón ─────────────────────
    def _leer_hasta(self, fin: str):
        buf = []
        while self.pos < len(self.fuente):
            if self.fuente[self.pos:self.pos+len(fin)] == fin:
                for _ in fin:
                    self._avanzar()
                break
            buf.append(self._avanzar())
        return ''.join(buf)

    # ── leer nombre de etiqueta ───────────────
    def _leer_nombre(self):
        buf = []
        while self.pos < len(self.fuente):
            ch = self._actual()
            if ch and (ch.isalnum() or ch in '-_:.'):
                buf.append(self._avanzar())
            else:
                break
        return ''.join(buf)

    # ── leer atributos (los almacenamos tal cual) ─
    def _leer_atributos(self):
        buf = []
        while self.pos < len(self.fuente):
            ch = self._actual()
            if ch == '>':
                break
            if ch == '/' and self._peek() == '>':
                break
            if ch == '"':
                buf.append(self._avanzar())
                while self.pos < len(self.fuente) and self._actual() != '"':
                    buf.append(self._avanzar())
                if self.pos < len(self.fuente):
                    buf.append(self._avanzar())
            else:
                buf.append(self._avanzar())
        return ''.join(buf).strip()

    # ── tokenizar etiqueta completa ───────────
    def _leer_etiqueta(self, fila_ini, col_ini):
        self._avanzar()   # consume '<'

        # declaración XML <?xml ... ?>
        if self._actual() == '?':
            self._avanzar()
            contenido = self._leer_hasta('?>')
            return Token(TK_DECL_XML, contenido.strip(), fila_ini, col_ini)

        # comentario <!-- ... -->
        if self.fuente[self.pos:self.pos+3] == '!--':
            self._leer_hasta('-->')
            return None   # los comentarios se descartan

        # etiqueta de cierre </nombre>
        if self._actual() == '/':
            self._avanzar()
            nombre = self._leer_nombre()
            # saltar hasta '>'
            while self.pos < len(self.fuente) and self._actual() != '>':
                self._avanzar()
            if self.pos < len(self.fuente):
                self._avanzar()   # consume '>'
            return Token(TK_ETIQUETA_CE, nombre, fila_ini, col_ini)

        # etiqueta de apertura o auto-cerrada
        nombre = self._leer_nombre()
        atribs = self._leer_atributos()

        # auto-cerrada <nombre/>
        if self.pos < len(self.fuente) and self._actual() == '/':
            self._avanzar()   # '/'
        if self.pos < len(self.fuente) and self._actual() == '>':
            self._avanzar()   # '>'

        # decidir tipo
        valor = nombre
        if atribs:
            valor = f"{nombre} {atribs}"

        # si era auto-cerrada lo detectamos por el '/' antes del '>'
        # lo verificamos en el avance: si en el buf de atributos hay '/' al final → vacia
        if atribs.endswith('/') or (not atribs and
                self.fuente[self.pos-2:self.pos] in ('/>', ' /')):
            return Token(TK_ETIQUETA_VACIA, nombre, fila_ini, col_ini)

        return Token(TK_ETIQUETA_AB, valor, fila_ini, col_ini)

    # ── leer texto entre etiquetas ────────────
    def _leer_texto(self, fila_ini, col_ini):
        buf = []
        while self.pos < len(self.fuente) and self._actual() != '<':
            buf.append(self._avanzar())
        texto = ''.join(buf)
        # ignorar texto que sea solo espacios/saltos
        if texto.strip() == '':
            return None
        return Token(TK_TEXTO, texto.strip(), fila_ini, col_ini)

    # ── tokenizar todo ─────────────────────────
    def tokenizar(self):
        while self.pos < len(self.fuente):
            fila_ini = self.fila
            col_ini  = self.columna
            ch = self._actual()

            if ch == '<':
                tk = self._leer_etiqueta(fila_ini, col_ini)
                if tk:
                    self.tokens.append(tk)
            else:
                tk = self._leer_texto(fila_ini, col_ini)
                if tk:
                    self.tokens.append(tk)

        self.tokens.append(Token(TK_EOF, None, self.fila, self.columna))
        return self.tokens

# ─────────────────────────────────────────────
#  Guardar tokens en archivo .token
# ─────────────────────────────────────────────
def guardar_tokens(tokens, ruta):
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write("# Archivo de tokens generado por el Analizador Léxico (XML)\n")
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
    entrada = "original.xml"
    salida  = "salida.token"

    if len(sys.argv) >= 2:
        entrada = sys.argv[1]
    if len(sys.argv) >= 3:
        salida  = sys.argv[2]

    try:
        with open(entrada, 'r', encoding='utf-8') as f:
            fuente = f.read()
    except FileNotFoundError:
        print(f"[Error] No se encontró '{entrada}'")
        sys.exit(1)

    lexico = AnalizadorLexico(fuente)
    try:
        tokens = lexico.tokenizar()
    except Exception as e:
        print(f"[Error léxico] {e}")
        sys.exit(1)

    guardar_tokens(tokens, salida)

    print(f"Análisis léxico completado.")
    print(f"  Entrada : {entrada}")
    print(f"  Salida  : {salida}")
    print(f"  Tokens  : {len(tokens)}")
    print()
    print("Tokens encontrados:")
    for tk in tokens:
        print(f"  {tk}")