#include <iostream>
#include <vector>
#include <cctype>
#include <set>
#include <cmath>        // *** NUEVO *** para pow() y sqrt()
using namespace std;

/*=====================================================
  ESTRUCTURA TOKEN
  Guarda el tipo, valor, fila y columna
=====================================================*/
struct Token {
    string tipo;
    string valor;
    int fila;           // *** NUEVO ***
    int columna;        // *** NUEVO ***
};

/*=====================================================
  LISTA DE PALABRAS RESERVADAS
=====================================================*/
set<string> palabrasReservadas = {
    "if","while","return","for",
    "float","double","char","bool",
    "int",          // *** NUEVO ***
    "class",        // *** NUEVO ***
    "void"          // *** NUEVO ***
};

/*=====================================================
  VERIFICA SI UN CARACTER PUEDE INICIAR IDENTIFICADOR
=====================================================*/
bool esIdentificadorInicio(char c){
    return isalpha(c) || c=='_';
}

/*=====================================================
  VERIFICA SI UN CARACTER PUEDE FORMAR PARTE
  DE UN IDENTIFICADOR
=====================================================*/
bool esIdentificadorParte(char c){
    return isalnum(c) || c=='_';
}

/*=====================================================
  ANALIZADOR LEXICO PRINCIPAL
=====================================================*/
vector<Token> analizarLexico(string entrada){

    vector<Token> tokens;
    int fila    = 1;        // *** NUEVO ***
    int columna = 1;        // *** NUEVO ***

    for(int i=0; i<entrada.length();){
        char c = entrada[i];

        /*--------------------------------------------
          SALTO DE LINEA
        --------------------------------------------*/
        if(c == '\n'){                  // *** NUEVO ***
            fila++;                     // *** NUEVO ***
            columna = 1;               // *** NUEVO ***
            i++;                        // *** NUEVO ***
            continue;                   // *** NUEVO ***
        }                               // *** NUEVO ***

        /*--------------------------------------------
          IGNORAR ESPACIOS
        --------------------------------------------*/
        if(isspace(c)){
            columna++;                  // *** NUEVO ***
            i++;
            continue;
        }

        /*--------------------------------------------
          IDENTIFICADORES O PALABRAS RESERVADAS
        --------------------------------------------*/
        if(esIdentificadorInicio(c)){

            string palabra="";
            int colInicio = columna;    // *** NUEVO ***

            while(i<entrada.length() && esIdentificadorParte(entrada[i])){
                palabra+=entrada[i];
                i++;
                columna++;              // *** NUEVO ***
            }

            if(palabrasReservadas.count(palabra))
                tokens.push_back({"PALABRA_RESERVADA", palabra, fila, colInicio});
            else
                tokens.push_back({"IDENTIFICADOR", palabra, fila, colInicio});

            continue;
        }

        /*--------------------------------------------
          NUMEROS ENTEROS Y FLOTANTES
        --------------------------------------------*/
        if(isdigit(c)){

            string numero="";
            int colInicio = columna;    // *** NUEVO ***

            while(i<entrada.length() && (isdigit(entrada[i]) || entrada[i]=='.')){
                numero+=entrada[i];
                i++;
                columna++;              // *** NUEVO ***
            }

            tokens.push_back({"NUMERO", numero, fila, colInicio});
            continue;
        }

        /*--------------------------------------------
          POTENCIA  **                  *** NUEVO ***
        --------------------------------------------*/
        if(c=='*' && i+1<entrada.length() && entrada[i+1]=='*'){
            tokens.push_back({"OP_POTENCIA", "**", fila, columna});
            i+=2;
            columna+=2;                 // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          RAIZ CUADRADA  sqrt(...)      *** NUEVO ***
          Se reconoce la palabra sqrt como token propio
        --------------------------------------------*/
        if(entrada.substr(i,4)=="sqrt"){
            tokens.push_back({"OP_RAIZ", "sqrt", fila, columna});
            i+=4;
            columna+=4;                 // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          OPERADORES RELACIONALES DOBLES
        --------------------------------------------*/
        if(c=='=' && i+1<entrada.length() && entrada[i+1]=='='){
            tokens.push_back({"OP_RELACIONAL", "==", fila, columna});
            i+=2; columna+=2;          // *** NUEVO ***
            continue;
        }

        if(c=='!' && i+1<entrada.length() && entrada[i+1]=='='){
            tokens.push_back({"OP_RELACIONAL", "!=", fila, columna});
            i+=2; columna+=2;          // *** NUEVO ***
            continue;
        }

        if(c=='<' && i+1<entrada.length() && entrada[i+1]=='='){
            tokens.push_back({"OP_RELACIONAL", "<=", fila, columna});
            i+=2; columna+=2;          // *** NUEVO ***
            continue;
        }

        if(c=='>' && i+1<entrada.length() && entrada[i+1]=='='){
            tokens.push_back({"OP_RELACIONAL", ">=", fila, columna});
            i+=2; columna+=2;          // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          OPERADORES RELACIONALES SIMPLES
        --------------------------------------------*/
        if(c=='<' || c=='>'){
            tokens.push_back({"OP_RELACIONAL", string(1,c), fila, columna});
            i++; columna++;            // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          OPERADOR DE ASIGNACION
        --------------------------------------------*/
        if(c=='='){
            tokens.push_back({"ASIGNACION", "=", fila, columna});
            i++; columna++;            // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          OPERADORES ARITMETICOS
        --------------------------------------------*/
        if(c=='+' || c=='-' || c=='*' || c=='/'){
            tokens.push_back({"OPERADOR_ARITMETICO", string(1,c), fila, columna});
            i++; columna++;            // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          PARENTESIS
        --------------------------------------------*/
        if(c=='('){
            tokens.push_back({"PARENTESIS_ABRE", "(", fila, columna});
            i++; columna++;            // *** NUEVO ***
            continue;
        }

        if(c==')'){
            tokens.push_back({"PARENTESIS_CIERRA", ")", fila, columna});
            i++; columna++;            // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          COMA
        --------------------------------------------*/
        if(c==','){
            tokens.push_back({"COMA", ",", fila, columna});
            i++; columna++;            // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          PUNTO Y COMA
        --------------------------------------------*/
        if(c==';'){
            tokens.push_back({"PUNTO_COMA", ";", fila, columna});
            i++; columna++;            // *** NUEVO ***
            continue;
        }

        /*--------------------------------------------
          CARACTER DESCONOCIDO
        --------------------------------------------*/
        tokens.push_back({"DESCONOCIDO", string(1,c), fila, columna});
        i++; columna++;                // *** NUEVO ***
    }

    return tokens;
}

/*=====================================================
  MOSTRAR TABLA DE TOKENS
=====================================================*/
void mostrarTokens(vector<Token> tokens){

    cout << "\n";
    cout << left;
    cout << "---------------------------------------------------------------\n";
    cout << "TIPO TOKEN            VALOR     FILA    COLUMNA\n";   // *** NUEVO ***
    cout << "---------------------------------------------------------------\n";

    for(auto &t : tokens){
        cout << left;
        cout.width(22); cout << t.tipo;
        cout.width(10); cout << t.valor;
        cout.width(8);  cout << t.fila;     // *** NUEVO ***
        cout.width(8);  cout << t.columna;  // *** NUEVO ***
        cout << "\n";
    }
}

/*=====================================================
  PROGRAMA PRINCIPAL
=====================================================*/
int main(){

    string entrada;
    cout << "Ingrese una expresion o codigo a analizar:\n";
    getline(cin, entrada);

    vector<Token> tokens = analizarLexico(entrada);
    mostrarTokens(tokens);

    return 0;
}