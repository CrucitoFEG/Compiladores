
class Nodo:
    """
    Representa un nodo dentro del árbol sintáctico.
    Cada nodo almacena un valor (operador o operando)
    y referencias opcionales a sus hijos izquierdo y derecho.
    """

    def __init__(self, valor, izquierdo=None, derecho=None):
        # Almacena el valor del nodo: puede ser un operador (+, *, =)
        # o un operando (número o nombre de variable)
        self.valor = valor

        # Hijo izquierdo del nodo (subárbol izquierdo)
        # None si el nodo es una hoja (sin hijo izquierdo)
        self.izquierdo = izquierdo

        # Hijo derecho del nodo (subárbol derecho)
        # None si el nodo es una hoja (sin hijo derecho)
        self.derecho = derecho

    def imprimir(self, nivel=0):
        """
        Imprime el árbol sintáctico de forma jerárquica (rotado 90°).
        El subárbol derecho aparece arriba, la raíz al centro,
        y el subárbol izquierdo abajo, con sangría según la profundidad.

        Parámetro:
            nivel (int): profundidad actual del nodo en el árbol.
                         Se usa para calcular la sangría visual.
        """

        # Primero se imprime el subárbol DERECHO (aparece en la parte superior)
        if self.derecho is not None:
            self.derecho.imprimir(nivel + 1)  # Llamada recursiva con nivel incrementado

        # Se imprime el valor del nodo actual con sangría proporcional al nivel
        # Cada nivel agrega 4 espacios de indentación
        print(" " * (4 * nivel) + self.valor)

        # Luego se imprime el subárbol IZQUIERDO (aparece en la parte inferior)
        if self.izquierdo is not None:
            self.izquierdo.imprimir(nivel + 1)  # Llamada recursiva con nivel incrementado


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

# Construcción manual del árbol sintáctico para la expresión:
#   resultado = 2 + 3 * 2
#
# Estructura del árbol:
#          =
#        /   \
#  resultado   +
#             / \
#            2   *
#               / \
#              3   2
#
# La multiplicación tiene mayor precedencia, por eso está más profunda.

raiz = Nodo(
    "=",                                        # Nodo raíz: operador de asignación
    Nodo("resultado"),                          # Hijo izquierdo: variable destino
    Nodo(
        "+",                                    # Hijo derecho: operador suma
        Nodo("2"),                              # Operando izquierdo de la suma
        Nodo(
            "*",                                # Operador multiplicación (mayor precedencia)
            Nodo("3"),                          # Operando izquierdo de la multiplicación
            Nodo("2")                           # Operando derecho de la multiplicación
        )
    )
)

# Mostrar el árbol sintáctico en consola
print("Árbol de análisis sintáctico:")

# Se llama al método imprimir desde la raíz, nivel 0 por defecto
raiz.imprimir()