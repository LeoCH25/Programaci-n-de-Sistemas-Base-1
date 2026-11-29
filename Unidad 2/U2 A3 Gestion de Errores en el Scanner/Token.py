from dataclasses import dataclass
from typing import Any, Dict, Optional

from TokenTypes import (
    TokenType,
    OPERADORES_ARITMETICOS,
    OPERADORES_COMPARACION,
    OPERADORES_LOGICOS,
    OPERADOR_ASIGNACION,
    DELIMITADORES,
    SIMBOLOS_APERTURA,
    SIMBOLOS_CIERRE,
    SIMBOLOS_AGRUPACION,
    PARES_AGRUPACION,
    PALABRAS_CIERRE,
    CIERRE_DE_ESTRUCTURA,
)


@dataclass
class Token:
    type: TokenType
    value: Any
    linea: int
    columna: int = 1
    posicion: int = 0

    def __str__(self) -> str:
        return f"Token({self.type}, {repr(self.value)}, linea={self.linea}, col={self.columna})"

    def __repr__(self) -> str:
        return (f"Token(type={self.type}, value={self.value!r}, "
                f"linea={self.linea}, columna={self.columna}, posicion={self.posicion})")

    def __eq__(self, other) -> bool:
        if not isinstance(other, Token):
            return False
        return self.type == other.type and self.value == other.value

    # token.is_type(TokenType.NUMERO)
    def is_type(self, token_type: TokenType) -> bool:
        return self.type == token_type

    # token.has_value("avanzar")
    def has_value(self, expected_value: Any) -> bool:
        return self.value == expected_value

    # token.matches(TokenType.NUMERO, 100)
    def matches(self, token_type: TokenType, value: Any = None) -> bool:
        if value is None:
            return self.is_type(token_type)
        return self.is_type(token_type) and self.has_value(value)

    def _valida(self, catalogo: Dict[TokenType, str], *tipos: TokenType) -> bool:
        """Valida el token contra un catálogo de TokenTypes.py.

        Es válido si su tipo está en el catálogo (y en 'tipos', si se indican)
        y su lexema es exactamente el que el catálogo asigna a ese tipo.
        Así, Token(SUMA, '-') no pasa como suma aunque su tipo sea SUMA.
        """
        if tipos and self.type not in tipos:
            return False
        return self.type in catalogo and self.value == catalogo[self.type]

    # Métodos específicos para tipos comunes
    def is_sentence(self) -> bool:
        return self.is_type(TokenType.SENTENCIA)

    def is_numeric(self) -> bool:
        return self.is_type(TokenType.NUMERO)

    def is_string(self) -> bool:
        return self.is_type(TokenType.CADENA)

    def is_boolean(self) -> bool:
        return self.is_type(TokenType.BOOLEANO)

    def is_keyword(self) -> bool:
        return self.type in [
            TokenType.SI,
            TokenType.ENTONCES,
            TokenType.SINO,
            TokenType.FIN_SI,
            TokenType.MIENTRAS,
            TokenType.FIN_MIENTRAS,
            TokenType.PARA,
            TokenType.FIN_PARA,
            TokenType.REPETIR,
            TokenType.FIN_REPETIR,
            TokenType.FUNCION,
        ]

    # ------------------------------------------------------------------
    # Operadores
    # ------------------------------------------------------------------
    def is_arithmetic_operator(self) -> bool:
        """+  -  *  /  %"""
        return self._valida(OPERADORES_ARITMETICOS)

    def is_comparison_operator(self) -> bool:
        """==  !=  <  >  <=  >="""
        return self._valida(OPERADORES_COMPARACION)

    def is_logical_operator(self) -> bool:
        """y  o  !"""
        return self._valida(OPERADORES_LOGICOS)

    def is_assignment(self) -> bool:
        """=  (asignación; no es aritmético ni de comparación)"""
        return self._valida(OPERADOR_ASIGNACION)

    def is_operator(self) -> bool:
        """Cualquier operador: aritmético, de comparación, lógico o asignación."""
        return (self.is_arithmetic_operator()
                or self.is_comparison_operator()
                or self.is_logical_operator()
                or self.is_assignment())

    def is_double_char_operator(self) -> bool:
        """Operadores de dos caracteres: ==  !=  <=  >="""
        return self.is_comparison_operator() and len(self.value) == 2

    def operator_category(self) -> Optional[str]:
        """Clasifica el operador; devuelve None si el token no es operador."""
        if self.is_arithmetic_operator():
            return "aritmético"
        if self.is_comparison_operator():
            return "de comparación"
        if self.is_logical_operator():
            return "lógico"
        if self.is_assignment():
            return "de asignación"
        return None

    # ------------------------------------------------------------------
    # Símbolos delimitadores:  ,  .  ;  :
    # ------------------------------------------------------------------
    def is_comma(self) -> bool:
        return self._valida(DELIMITADORES, TokenType.COMA)

    def is_period(self) -> bool:
        return self._valida(DELIMITADORES, TokenType.PUNTO)

    def is_semicolon(self) -> bool:
        return self._valida(DELIMITADORES, TokenType.PUNTO_COMA)

    def is_colon(self) -> bool:
        return self._valida(DELIMITADORES, TokenType.DOS_PUNTOS)

    def is_delimiter(self) -> bool:
        return self._valida(DELIMITADORES)

    # ------------------------------------------------------------------
    # Símbolos de agrupación:  ( )  { }  [ ]
    # ------------------------------------------------------------------
    def is_parenthesis(self) -> bool:
        return self._valida(SIMBOLOS_AGRUPACION, TokenType.PAREN_IZQ, TokenType.PAREN_DER)

    def is_brace(self) -> bool:
        return self._valida(SIMBOLOS_AGRUPACION, TokenType.LLAVE_IZQ, TokenType.LLAVE_DER)

    def is_bracket(self) -> bool:
        return self._valida(SIMBOLOS_AGRUPACION, TokenType.CORCHETE_IZQ, TokenType.CORCHETE_DER)

    def is_opening_symbol(self) -> bool:
        """(  {  ["""
        return self._valida(SIMBOLOS_APERTURA)

    def is_closing_symbol(self) -> bool:
        """)  }  ]"""
        return self._valida(SIMBOLOS_CIERRE)

    def is_grouping(self) -> bool:
        return self._valida(SIMBOLOS_AGRUPACION)

    def closes_group(self, apertura: "Token") -> bool:
        """True si este token es el cierre de 'apertura': ')' cierra '(', etc."""
        return (apertura.is_opening_symbol() and self.is_closing_symbol()
                and PARES_AGRUPACION[apertura.type] == self.type)

    def symbol_category(self) -> Optional[str]:
        """Clasifica el símbolo; devuelve None si no es delimitador ni de agrupación."""
        if self.is_delimiter():
            return "delimitador"
        if self.is_opening_symbol():
            return "de agrupación (apertura)"
        if self.is_closing_symbol():
            return "de agrupación (cierre)"
        return None

    # ------------------------------------------------------------------
    # Palabras clave de cierre
    # ------------------------------------------------------------------
    def is_end_if(self) -> bool:
        return self._valida(PALABRAS_CIERRE, TokenType.FIN_SI)

    def is_end_while(self) -> bool:
        return self._valida(PALABRAS_CIERRE, TokenType.FIN_MIENTRAS)

    def is_end_for(self) -> bool:
        return self._valida(PALABRAS_CIERRE, TokenType.FIN_PARA)

    def is_end_repeat(self) -> bool:
        return self._valida(PALABRAS_CIERRE, TokenType.FIN_REPETIR)

    def is_closing_keyword(self) -> bool:
        """fin_si  fin_mientras  fin_para  fin_repetir"""
        return self._valida(PALABRAS_CIERRE)

    def closes_structure(self, apertura: "Token") -> bool:
        """True si este token cierra la estructura 'apertura': fin_si cierra si, etc."""
        return (self.is_closing_keyword()
                and CIERRE_DE_ESTRUCTURA.get(apertura.type) == self.type)

    # ------------------------------------------------------------------
    # Otros tipos
    # ------------------------------------------------------------------
    def is_color(self) -> bool:
        return self.is_type(TokenType.COLOR)

    def is_direction(self) -> bool:
        return self.is_type(TokenType.DIRECCION)

    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)

    def is_eof(self) -> bool:
        return self.is_type(TokenType.EOF)

    def is_comment(self) -> bool:
        return self.is_type(TokenType.COMENTARIO)

    # Métodos adicionales para estructuras de control específicas
    def is_if(self) -> bool:
        return self.matches(TokenType.SI, "si")

    def is_else(self) -> bool:
        return self.matches(TokenType.SINO, "sino")

    def is_while(self) -> bool:
        return self.matches(TokenType.MIENTRAS, "mientras")

    def is_for(self) -> bool:
        return self.matches(TokenType.PARA, "para")

    def is_repeat(self) -> bool:
        return self.matches(TokenType.REPETIR, "repetir")

    def category(self) -> str:
        """Descripción general del token, armada con los validadores anteriores."""
        operador = self.operator_category()
        if operador:
            return f"Operador {operador}"
        simbolo = self.symbol_category()
        if simbolo:
            return f"Símbolo {simbolo}"
        if self.is_closing_keyword():
            return "Palabra clave de cierre"
        if self.is_keyword():
            return "Palabra clave"
        if self.is_sentence():
            return "Instrucción turtle"
        if self.is_numeric():
            return "Número"
        if self.is_string():
            return "Cadena"
        if self.is_boolean():
            return "Booleano"
        if self.is_color():
            return "Color"
        if self.is_direction():
            return "Dirección"
        if self.is_identifier():
            return "Identificador"
        if self.is_type(TokenType.NUEVA_LINEA):
            return "Nueva línea"
        if self.is_eof():
            return "Fin de archivo"
        return "Otro"
