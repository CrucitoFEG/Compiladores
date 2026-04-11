# ══════════════════════════════════════════════════════════════════
#  ANALIZADOR LÉXICO + DESPEJE DE VARIABLE
#  Fórmula: vf = vi + a * t
#  Estructura basada en el código C++ del curso
#  Lenguaje: Python 3
# ══════════════════════════════════════════════════════════════════

# ── 1. ESTRUCTURA TOKEN (equivalente a struct Token en C++) ────────
#      En C++:  struct Token { string tipo; string valor; }
#      En Python: clase simple con tipo y valor
class Token:
    def __init__(self, tipo, valor):
        self.tipo  = tipo
        self.valor = valor

# ── 2. PALABRAS RESERVADAS (equivalente a set<string> en C++) ──────
#      En C++:  set<string> palabrasReservadas = {"if","while",...}
#      En Python: set() con la misma búsqueda eficiente O(log n)
palabrasReservadas = {
    "if", "else", "while", "for", "do", "switch", "case",
    "return", "int", "float", "double", "char", "bool",
    "void", "string", "true", "false", "break", "continue"
}

# ── 3. VERIFICAR INICIO DE IDENTIFICADOR ──────────────────────────
#      En C++:  bool esIdentificadorInicio(char c)
#               { return isalpha(c) || c=='_'; }
def esIdentificadorInicio(c):
    return c.isalpha() or c == '_'

# ── 4. VERIFICAR PARTE DE IDENTIFICADOR ───────────────────────────
#      En C++:  bool esIdentificadorParte(char c)
#               { return isalnum(c) || c=='_'; }
def esIdentificadorParte(c):
    return c.isalnum() or c == '_'

# ── 5. ANALIZADOR LÉXICO (equivalente a analizarLexico() en C++) ───
#      Recorre la entrada carácter por carácter con índice i
#      igual que el for(int i=0; i<entrada.length();) del C++
def analizarLexico(entrada):

    tokens = []          # vector<Token> tokens en C++
    i      = 0           # índice igual que en C++

    while i < len(entrada):

        c = entrada[i]

        # ── Ignorar espacios ──────────────────────────────────────
        #    En C++: if(isspace(c)){ i++; continue; }
        if c == ' ' or c == '\t':
            i += 1
            continue

        # ── Identificadores y palabras reservadas ─────────────────
        #    En C++: if(esIdentificadorInicio(c)){ ... }
        if esIdentificadorInicio(c):
            palabra = ""
            while i < len(entrada) and esIdentificadorParte(entrada[i]):
                palabra += entrada[i]
                i += 1
            # verificar si es palabra reservada
            # En C++: if(palabrasReservadas.count(palabra))
            if palabra in palabrasReservadas:
                tokens.append(Token("PALABRA_RESERVADA", palabra))
            else:
                tokens.append(Token("IDENTIFICADOR", palabra))
            continue

        # ── Números enteros y reales ──────────────────────────────
        #    En C++: if(isdigit(c)){ ... }
        if c.isdigit():
            numero = ""
            while i < len(entrada) and entrada[i].isdigit():
                numero += entrada[i]
                i += 1
            # verificar si es número real (tiene punto decimal)
            if (i < len(entrada) and entrada[i] == '.' and
                    i+1 < len(entrada) and entrada[i+1].isdigit()):
                numero += entrada[i]
                i += 1
                while i < len(entrada) and entrada[i].isdigit():
                    numero += entrada[i]
                    i += 1
                tokens.append(Token("NUMERO_REAL", numero))
            else:
                tokens.append(Token("NUMERO_ENTERO", numero))
            continue

        # ── Operadores relacionales DOBLES (antes que simples) ────
        #    En C++: if(c=='=' && entrada[i+1]=='='){ ... }
        #    IMPORTANTE: compuestos PRIMERO, igual que en el C++
        if c == '=' and i+1 < len(entrada) and entrada[i+1] == '=':
            tokens.append(Token("OP_RELACIONAL", "=="))
            i += 2; continue

        if c == '!' and i+1 < len(entrada) and entrada[i+1] == '=':
            tokens.append(Token("OP_RELACIONAL", "!="))
            i += 2; continue

        if c == '<' and i+1 < len(entrada) and entrada[i+1] == '=':
            tokens.append(Token("OP_RELACIONAL", "<="))
            i += 2; continue

        if c == '>' and i+1 < len(entrada) and entrada[i+1] == '=':
            tokens.append(Token("OP_RELACIONAL", ">="))
            i += 2; continue

        # ── Operadores relacionales SIMPLES ───────────────────────
        #    En C++: if(c=='<' || c=='>'){...}
        if c == '<' or c == '>':
            tokens.append(Token("OP_RELACIONAL", c))
            i += 1; continue

        # ── Operador de asignación ────────────────────────────────
        #    En C++: if(c=='='){ tokens.push_back({"ASIGNACION","="}); }
        if c == '=':
            tokens.append(Token("ASIGNACION", "="))
            i += 1; continue

        # ── Operadores aritméticos ────────────────────────────────
        #    En C++: if(c=='+' || c=='-' || c=='*' || c=='/'){...}
        if c in ('+', '-', '*', '/'):
            tokens.append(Token("OP_ARITMETICO", c))
            i += 1; continue

        # ── Paréntesis ────────────────────────────────────────────
        if c == '(':
            tokens.append(Token("PARENTESIS_ABRE",   "("))
            i += 1; continue
        if c == ')':
            tokens.append(Token("PARENTESIS_CIERRA", ")"))
            i += 1; continue

        # ── Otros delimitadores ───────────────────────────────────
        if c == ';':
            tokens.append(Token("PUNTO_COMA", ";"))
            i += 1; continue
        if c == ',':
            tokens.append(Token("COMA", ","))
            i += 1; continue

        # ── Carácter desconocido ──────────────────────────────────
        #    En C++: tokens.push_back({"DESCONOCIDO",string(1,c)});
        tokens.append(Token("DESCONOCIDO", c))
        i += 1

    return tokens

# ── 6. MOSTRAR TABLA DE TOKENS ─────────────────────────────────────
#      En C++: usaba \t  →  aquí usamos format() para alinear bien
def mostrarTokens(tokens):
    sep = "+" + "-"*6 + "+" + "-"*22 + "+" + "-"*16 + "+"
    print(sep)
    print(f"| {'N':<4} | {'TIPO':<20} | {'VALOR':<14} |")
    print(sep)
    for i, t in enumerate(tokens, 1):
        print(f"| {i:<4} | {t.tipo:<20} | {t.valor:<14} |")
    print(sep)
    print(f"  Total de tokens: {len(tokens)}")

# ── 7. TABLA DE PASOS DEL DESPEJE ─────────────────────────────────
DESPEJES = {
    "vf": {
        "resultado": "vf = vi + a * t",
        "pasos": [
            ("Formula original",               "vf = vi + a * t"),
            ("vf ya esta despejada",            "vf = vi + a * t"),
            ("Resultado final",                 "vf = vi + a * t"),
        ]
    },
    "vi": {
        "resultado": "vi = vf - a * t",
        "pasos": [
            ("Formula original",               "vf = vi + a * t"),
            ("Restar (a*t) en ambos lados",    "vf - a*t = vi + a*t - a*t"),
            ("Simplificar lado derecho",        "vf - a*t = vi"),
            ("Reordenar vi a la izquierda",     "vi = vf - a * t"),
            ("Resultado final",                 "vi = vf - a * t"),
        ]
    },
    "a": {
        "resultado": "a = (vf - vi) / t",
        "pasos": [
            ("Formula original",               "vf = vi + a * t"),
            ("Restar vi en ambos lados",        "vf - vi = vi - vi + a * t"),
            ("Simplificar lado derecho",        "vf - vi = a * t"),
            ("Dividir ambos lados entre t",     "(vf - vi) / t = a * t / t"),
            ("Simplificar lado derecho",        "(vf - vi) / t = a"),
            ("Reordenar a a la izquierda",      "a = (vf - vi) / t"),
            ("Resultado final",                 "a = (vf - vi) / t"),
        ]
    },
    "t": {
        "resultado": "t = (vf - vi) / a",
        "pasos": [
            ("Formula original",               "vf = vi + a * t"),
            ("Restar vi en ambos lados",        "vf - vi = vi - vi + a * t"),
            ("Simplificar lado derecho",        "vf - vi = a * t"),
            ("Dividir ambos lados entre a",     "(vf - vi) / a = a * t / a"),
            ("Simplificar lado derecho",        "(vf - vi) / a = t"),
            ("Reordenar t a la izquierda",      "t = (vf - vi) / a"),
            ("Resultado final",                 "t = (vf - vi) / a"),
        ]
    },
}

def mostrarPasos(variable):
    if variable not in DESPEJES:
        print(f"\n  Variable '{variable}' no existe en la formula.")
        print("  Variables validas: vf, vi, a, t")
        return False
    info = DESPEJES[variable]
    sep  = "+" + "-"*6 + "+" + "-"*40 + "+" + "-"*26 + "+"
    print(sep)
    print(f"| {'PASO':<4} | {'DESCRIPCION':<38} | {'FORMULA':<24} |")
    print(sep)
    for i, (desc, formula) in enumerate(info["pasos"], 1):
        print(f"| {i:<4} | {desc:<38} | {formula:<24} |")
    print(sep)
    print(f"\n  Resultado: {info['resultado']}")
    return True

# ── 8. CÁLCULO NUMÉRICO ────────────────────────────────────────────
def calcular(variable, valores):
    vf = valores.get("vf")
    vi = valores.get("vi")
    a  = valores.get("a")
    t  = valores.get("t")
    if variable == "vf": return vi + a * t
    if variable == "vi": return vf - a * t
    if variable == "a":  return (vf - vi) / t
    if variable == "t":  return (vf - vi) / a

# ── 9. PROGRAMA PRINCIPAL (equivalente a int main() en C++) ───────
def main():

    FORMULA = "vf = vi + a * t"

    print("=" * 60)
    print("   ANALIZADOR LEXICO + DESPEJE DE VARIABLE")
    print("   Formula base: vf = vi + a * t")
    print("=" * 60)

    # Análisis léxico — igual que en C++:
    # vector<Token> tokens = analizarLexico(entrada)
    print("\n[1] ANALISIS LEXICO")
    print(f"    Entrada: {FORMULA}\n")
    tokens = analizarLexico(FORMULA)
    mostrarTokens(tokens)

    # Despejar variable
    print("\n[2] DESPEJE DE VARIABLE")
    print("    Variables disponibles: vf, vi, a, t")
    variable = input("    Variable a despejar >> ").strip().lower()

    print(f"\n    Pasos para despejar '{variable}':\n")
    ok = mostrarPasos(variable)

    # Cálculo numérico opcional
    if ok:
        print("\n[3] CALCULO NUMERICO")
        op = input("    Desea calcular el valor numerico? (s/n) >> ").strip().lower()
        if op == "s":
            necesarias = {
                "vf": ["vi","a","t"], "vi": ["vf","a","t"],
                "a":  ["vf","vi","t"],"t":  ["vf","vi","a"],
            }
            valores = {}
            print(f"\n    Ingrese los valores conocidos:")
            for var in necesarias.get(variable, []):
                while True:
                    try:
                        valores[var] = float(input(f"    {var} = "))
                        break
                    except ValueError:
                        print("    Ingrese un numero valido.")
            resultado = calcular(variable, valores)
            print(f"\n    {variable} = {resultado}")

    print("\n" + "=" * 60)
    print("   Programa finalizado.")
    print("=" * 60)

if __name__ == "__main__":
    main()