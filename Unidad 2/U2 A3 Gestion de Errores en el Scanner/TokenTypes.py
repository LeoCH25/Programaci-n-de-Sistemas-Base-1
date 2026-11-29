from enum import Enum, auto
from typing import Dict


class TokenType(Enum):
    # Instrucciones de Turtle
    SENTENCIA = auto()

    # Tipos de datos primitivos
    NUMERO = auto()
    CADENA = auto()
    BOOLEANO = auto()

    # Delimitadores
    COMA = auto()
    DOS_PUNTOS = auto()
    PUNTO = auto()
    PUNTO_COMA = auto()

    # Operadores aritméticos
    SUMA = auto()
    RESTA = auto()
    MULTIPLICACION = auto()
    DIVISION = auto()
    MODULO = auto()

    # Operador de asignación
    ASIGNACION = auto()

    # Operadores de comparación
    IGUAL = auto()
    DIFERENTE = auto()
    MENOR = auto()
    MAYOR = auto()
    MENOR_IGUAL = auto()
    MAYOR_IGUAL = auto()

    # Operadores lógicos
    AND = auto()
    OR = auto()
    NOT = auto()

    # Estructuras de control
    SI = auto()
    ENTONCES = auto()
    SINO = auto()
    FIN_SI = auto()
    MIENTRAS = auto()
    FIN_MIENTRAS = auto()
    PARA = auto()
    FIN_PARA = auto()
    REPETIR = auto()
    FIN_REPETIR = auto()

    # Símbolos de agrupación
    LLAVE_IZQ = auto()
    LLAVE_DER = auto()
    CORCHETE_IZQ = auto()
    CORCHETE_DER = auto()
    PAREN_IZQ = auto()
    PAREN_DER = auto()

    # Identificadores y funciones
    ID = auto()
    FUNCION = auto()

    # Literales especiales
    COLOR = auto()
    DIRECCION = auto()

    # Especiales
    COMENTARIO = auto()
    NUEVA_LINEA = auto()
    INDENT = auto()
    DEDENT = auto()
    EOF = auto()

    # Tokens adicionales
    PREGUNTA = auto()
    AMPERSAND = auto()


# ---------------------------------------------------------------------------
# Catálogos: cada tipo de token con el lexema que le corresponde.
# Los usan los validadores de Token y la verificación del Scanner, así el
# lexema de cada token se define en un solo lugar.
# ---------------------------------------------------------------------------

OPERADORES_ARITMETICOS: Dict[TokenType, str] = {
    TokenType.SUMA: '+',
    TokenType.RESTA: '-',
    TokenType.MULTIPLICACION: '*',
    TokenType.DIVISION: '/',
    TokenType.MODULO: '%',
}

OPERADORES_COMPARACION: Dict[TokenType, str] = {
    TokenType.IGUAL: '==',
    TokenType.DIFERENTE: '!=',
    TokenType.MENOR: '<',
    TokenType.MAYOR: '>',
    TokenType.MENOR_IGUAL: '<=',
    TokenType.MAYOR_IGUAL: '>=',
}

# 'y' y 'o' son palabras; '!' es un símbolo
OPERADORES_LOGICOS: Dict[TokenType, str] = {
    TokenType.AND: 'y',
    TokenType.OR: 'o',
    TokenType.NOT: '!',
}

OPERADOR_ASIGNACION: Dict[TokenType, str] = {
    TokenType.ASIGNACION: '=',
}

DELIMITADORES: Dict[TokenType, str] = {
    TokenType.COMA: ',',
    TokenType.PUNTO: '.',
    TokenType.PUNTO_COMA: ';',
    TokenType.DOS_PUNTOS: ':',
}

SIMBOLOS_APERTURA: Dict[TokenType, str] = {
    TokenType.PAREN_IZQ: '(',
    TokenType.LLAVE_IZQ: '{',
    TokenType.CORCHETE_IZQ: '[',
}

SIMBOLOS_CIERRE: Dict[TokenType, str] = {
    TokenType.PAREN_DER: ')',
    TokenType.LLAVE_DER: '}',
    TokenType.CORCHETE_DER: ']',
}

SIMBOLOS_AGRUPACION: Dict[TokenType, str] = {**SIMBOLOS_APERTURA, **SIMBOLOS_CIERRE}

# Símbolo de apertura -> su símbolo de cierre
PARES_AGRUPACION: Dict[TokenType, TokenType] = {
    TokenType.PAREN_IZQ: TokenType.PAREN_DER,
    TokenType.LLAVE_IZQ: TokenType.LLAVE_DER,
    TokenType.CORCHETE_IZQ: TokenType.CORCHETE_DER,
}

PALABRAS_CIERRE: Dict[TokenType, str] = {
    TokenType.FIN_SI: 'fin_si',
    TokenType.FIN_MIENTRAS: 'fin_mientras',
    TokenType.FIN_PARA: 'fin_para',
    TokenType.FIN_REPETIR: 'fin_repetir',
}

# Estructura de control -> la palabra que la cierra
CIERRE_DE_ESTRUCTURA: Dict[TokenType, TokenType] = {
    TokenType.SI: TokenType.FIN_SI,
    TokenType.MIENTRAS: TokenType.FIN_MIENTRAS,
    TokenType.PARA: TokenType.FIN_PARA,
    TokenType.REPETIR: TokenType.FIN_REPETIR,
}
