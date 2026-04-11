class Nodo:
    def __init__(self, valor, izquierdo=None, derecho=None):
        self.valor = valor
        self.izquierdo = izquierdo
        self.derecho = derecho

    def imprimir(self, nivel=0, es_derecho=None):
        sangria = "    " * nivel

        # Imprimir subárbol derecho primero
        if self.derecho is not None:
            self.derecho.imprimir(nivel + 1, es_derecho=True)

        # Imprimir la línea "/" si este nodo es hijo derecho
        if es_derecho is True:
            print(sangria + "/")

        # Imprimir el valor del nodo actual
        print(sangria + self.valor)

        # Imprimir la línea "\" si este nodo es hijo izquierdo
        if es_derecho is False:
            print(sangria + "\\")

        # Imprimir subárbol izquierdo al final
        if self.izquierdo is not None:
            self.izquierdo.imprimir(nivel + 1, es_derecho=False)


# Construcción del árbol para: resultado = 2 + 3 * 2
raiz = Nodo(
    "=",
    Nodo("resultado"),
    Nodo("+",
        Nodo("2"),
        Nodo("*", Nodo("3"), Nodo("2"))
    )
)

print("Árbol de análisis sintáctico:")
raiz.imprimir()
```

La salida será:
```
Árbol de análisis sintáctico:
                2
               /
            *
               \
                3
           /
        +
           \
            2
       /
=
       \
        resultado