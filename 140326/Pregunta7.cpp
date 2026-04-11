#include <iostream>
#include <vector>
#include <cctype>
using namespace std;

/*=====================================================
  ESTRUCTURA TOKEN
=====================================================*/
struct Token {
    string tipo;
    string valor;
};

/*=====================================================
  FUNCIONES AUXILIARES (sin cambios)
=====================================================*/
bool esIdentificadorInicio(char c){
    return isalpha(c) || c == '_';
}

bool esIdentificadorParte(char c){
    return isalnum(c) || c == '_';
}

/*=====================================================
  ANALIZADOR LEXICO
=====================================================*/
vector<Token> analizarLexico(string entrada){

    vector<Token> tokens;

    for(int i = 0; i < entrada.length(); ){
        char c = entrada[i];

        /*=========================================
          IGNORAR ESPACIOS
        =========================================*/
        if(isspace(c)){
            i++;
            continue;
        }

        /*=========================================
          IDENTIFICADORES
        =========================================*/
        if(esIdentificadorInicio(c)){
            string identificador = "";
            while(i < entrada.length() && esIdentificadorParte(entrada[i])){
                identificador += entrada[i];
                i++;
            }
            tokens.push_back({"IDENTIFICADOR", identificador});
            continue;
        }

        /*=========================================
          NUMEROS
        =========================================*/
        if(isdigit(c)){
            string numero = "";
            while(i < entrada.length() && isdigit(entrada[i])){
                numero += entrada[i];
                i++;
            }
            tokens.push_back({"NUMERO", numero});
            continue;
        }

        //==========================================
        //<<<<<<<<<<< CAMBIO 2: POTENCIA  **
        //==========================================
        if(c == '*' && i+1 < entrada.length() && entrada[i+1] == '*'){
            tokens.push_back({"OP_POTENCIA", "**"});
            i += 2;
            continue;
        }

        /*=========================================
          OPERADORES ARITMETICOS
        =========================================*/
        if(c == '+' || c == '-' || c == '*' || c == '/'){
            tokens.push_back({"OPERADOR", string(1,c)});
            i++;
            continue;
        }

        /*=========================================
          ASIGNACION
        =========================================*/
        if(c == '='){
            tokens.push_back({"ASIGNACION", "="});
            i++;
            continue;
        }

        /*=========================================
          PARENTESIS
        =========================================*/
        if(c == '('){
            tokens.push_back({"PARENTESIS_ABRE", "("});
            i++;
            continue;
        }

        if(c == ')'){
            tokens.push_back({"PARENTESIS_CIERRA", ")"});
            i++;
            continue;
        }

        /*=========================================
          COMA
        =========================================*/
        if(c == ','){
            tokens.push_back({"COMA", ","});
            i++;
            continue;
        }

        /*=========================================
          PUNTO Y COMA
        =========================================*/
        if(c == ';'){
            tokens.push_back({"PUNTO_COMA", ";"});
            i++;
            continue;
        }

        //==========================================
        //<<<<<<<<<<< CAMBIO 3: CARACTER ESPECIAL  "\"
        //==========================================
        if(c == '\\'){
            tokens.push_back({"CARACTER_ESPECIAL", "\\"});
            i++;
            continue;
        }

        /*=========================================
          DESCONOCIDO
        =========================================*/
        tokens.push_back({"DESCONOCIDO", string(1,c)});
        i++;
    }

    return tokens;
}

/*=====================================================
  MOSTRAR TABLA
=====================================================*/
void mostrarTokens(vector<Token> tokens){
    cout << "-----------------------------------\n";
    cout << "TIPO\t\tVALOR\n";
    cout << "-----------------------------------\n";
    for(auto &t : tokens){
        cout << t.tipo << "\t\t" << t.valor << endl;
    }
}

/*=====================================================
  MAIN
=====================================================*/
int main(){

    //==========================================
    //<<<<<<<<<<< CAMBIO 1: LEER CADENA DEL USUARIO
    //==========================================
    string entrada;
    cout << "Ingrese la cadena a analizar:\n> ";
    getline(cin, entrada);

    vector<Token> tokens = analizarLexico(entrada);
    mostrarTokens(tokens);

    return 0;
}