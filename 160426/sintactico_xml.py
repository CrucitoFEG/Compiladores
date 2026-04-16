#!/usr/bin/env python3
# =============================================================
#  ANALIZADOR SINTÁCTICO  –  XML simplificado
#  Entrada  : salida.token
#  Salida   : sintactico.xml
# =============================================================
#
#  Gramática XML simplificada:
#
#  documento   → decl_opt elemento EOF
#  decl_opt    → DECL_XML | ε
#  elemento    → ETIQUETA_AB contenido ETIQUETA_CE
#              | ETIQUETA_VACIA
#  contenido   → (elemento | TEXTO)*
#
#  Restricción: ETIQUETA_CE debe coincidir con la ETIQUETA_AB
#               que abrió el elemento actual.
#
# =============================================================

import sys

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
        return f"<{self.tipo}, {repr(self.valor)}, fila={self.fila}>"

# ─────────────────────────────────────────────
#  Nodos del Árbol Sintáctico Abstracto (AST)
# ─────────────────────────────────────────────
class NodoElemento:
    """Representa <nombre atribs>...contenido...</nombre>"""
    def __init__(self, nombre, atribs="", contenido=None):
        self.nombre    = nombre
        self.atribs    = atribs      # cadena de atributos (puede estar vacía)
        self.contenido = contenido   # lista de NodoElemento | NodoTexto | None

class NodoTexto:
    """Representa texto plano entre etiquetas."""
    def __init__(self, texto):
        self.texto = texto

class NodoVacio:
    """Representa <nombre/> (etiqueta auto-cerrada)."""
    def __init__(self, nombre, atribs=""):
        self.nombre = nombre
        self.atribs = atribs

class NodoDocumento:
    """Raíz del árbol."""
    def __init__(self, declaracion, raiz):
        self.declaracion = declaracion   # str o None
        self.raiz        = raiz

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
            try:
                valor = eval(valor_str)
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
                f"(valor={repr(tk.valor)}) en fila {tk.fila}"
            )
        self.pos += 1
        return tk

    # ── extraer nombre y atributos del valor del token ──
    def _separar_nombre_atribs(self, valor):
        partes = valor.split(' ', 1)
        nombre = partes[0]
        atribs = partes[1] if len(partes) > 1 else ""
        return nombre, atribs

    # ── reglas de la gramática ─────────────────

    def parse_documento(self):
        """documento → decl_opt elemento EOF"""
        declaracion = None
        if self._actual().tipo == TK_DECL_XML:
            tk = self._consumir(TK_DECL_XML)
            declaracion = tk.valor
        raiz = self.parse_elemento()
        self._consumir(TK_EOF)
        return NodoDocumento(declaracion, raiz)

    def parse_elemento(self):
        """elemento → ETIQUETA_AB contenido ETIQUETA_CE | ETIQUETA_VACIA"""
        tk = self._actual()

        if tk.tipo == TK_ETIQUETA_VACIA:
            self.pos += 1
            nombre, atribs = self._separar_nombre_atribs(tk.valor)
            return NodoVacio(nombre, atribs)

        if tk.tipo == TK_ETIQUETA_AB:
            tk_ab = self._consumir(TK_ETIQUETA_AB)
            nombre, atribs = self._separar_nombre_atribs(tk_ab.valor)

            contenido = self.parse_contenido()

            # consumir etiqueta de cierre y verificar que coincida
            tk_ce = self._consumir(TK_ETIQUETA_CE)
            if tk_ce.valor != nombre:
                raise SyntaxError(
                    f"[Sintáctico] Etiqueta de cierre </{tk_ce.valor}> "
                    f"no coincide con apertura <{nombre}> "
                    f"(fila {tk_ce.fila})"
                )
            return NodoElemento(nombre, atribs, contenido)

        raise SyntaxError(
            f"[Sintáctico] Se esperaba una etiqueta pero se encontró "
            f"{tk.tipo} (valor={repr(tk.valor)}) en fila {tk.fila}"
        )

    def parse_contenido(self):
        """contenido → (elemento | TEXTO)*"""
        nodos = []
        while True:
            tk = self._actual()
            if tk.tipo == TK_ETIQUETA_AB:
                nodos.append(self.parse_elemento())
            elif tk.tipo == TK_ETIQUETA_VACIA:
                nodos.append(self.parse_elemento())
            elif tk.tipo == TK_TEXTO:
                self.pos += 1
                nodos.append(NodoTexto(tk.valor))
            else:
                break
        return nodos

# ─────────────────────────────────────────────
#  Generador de XML desde el AST
# ─────────────────────────────────────────────
class GeneradorXML:
    def __init__(self, indentacion=2):
        self.ind = indentacion

    def generar(self, nodo_doc: NodoDocumento) -> str:
        lineas = []
        if nodo_doc.declaracion:
            lineas.append(f"<?xml {nodo_doc.declaracion}?>")
        lineas.append(self._nodo(nodo_doc.raiz, 0))
        return '\n'.join(lineas) + '\n'

    def _nodo(self, nodo, nivel: int) -> str:
        sangria = ' ' * (nivel * self.ind)

        if isinstance(nodo, NodoTexto):
            return f"{sangria}{nodo.texto}"

        if isinstance(nodo, NodoVacio):
            if nodo.atribs:
                return f"{sangria}<{nodo.nombre} {nodo.atribs}/>"
            return f"{sangria}<{nodo.nombre}/>"

        if isinstance(nodo, NodoElemento):
            apertura = f"<{nodo.nombre}"
            if nodo.atribs:
                apertura += f" {nodo.atribs}"
            apertura += ">"
            cierre = f"</{nodo.nombre}>"

            if not nodo.contenido:
                return f"{sangria}{apertura}{cierre}"

            # si el único hijo es texto → en línea
            if (len(nodo.contenido) == 1
                    and isinstance(nodo.contenido[0], NodoTexto)):
                return f"{sangria}{apertura}{nodo.contenido[0].texto}{cierre}"

            # hijos múltiples o elementos anidados
            hijos = [self._nodo(h, nivel + 1) for h in nodo.contenido]
            cuerpo = '\n'.join(hijos)
            return f"{sangria}{apertura}\n{cuerpo}\n{sangria}{cierre}"

        return ""

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    entrada = "salida.token"
    salida  = "sintactico.xml"

    if len(sys.argv) >= 2:
        entrada = sys.argv[1]
    if len(sys.argv) >= 3:
        salida  = sys.argv[2]

    try:
        tokens = leer_tokens(entrada)
    except FileNotFoundError:
        print(f"[Error] No se encontró '{entrada}'")
        sys.exit(1)

    parser = AnalizadorSintactico(tokens)
    try:
        arbol = parser.parse_documento()
    except SyntaxError as e:
        print(e)
        sys.exit(1)

    generador = GeneradorXML(indentacion=2)
    xml_salida = generador.generar(arbol)

    with open(salida, 'w', encoding='utf-8') as f:
        f.write(xml_salida)

    print(f"Análisis sintáctico completado.")
    print(f"  Entrada : {entrada}")
    print(f"  Salida  : {salida}")
    print()
    print("XML reconstruido:")
    print(xml_salida)