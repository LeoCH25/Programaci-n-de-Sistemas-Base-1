import sys
from typing import List

from Scanner import Scanner
from Token import Token
from TokenTypes import TokenType

# Programa de prueba: usa todos los operadores, delimitadores, símbolos de
# agrupación y las cuatro palabras clave de cierre.
PSEUDOCODIGO = '''avanzar 100
girar 90
color_lapiz rojo
lista = [1, 2, 3];
si (x >= 10) y !(z == 5) entonces
    rotulo "Hola Mundo"
sino
    x = x % 3
fin_si
mientras x != 0 o z <= 2
    x = x - 1;
fin_mientras
para i = 1 : 10
    total = total + i * 2 / 4
fin_para
repetir 4
    avanzar 50.5
    derecha 90
fin_repetir
datos = {a: p.x, b: 2}
si total > 3 y total < 100 entonces
    escribir "ok"
fin_si
'''

aprobadas = 0
fallidas = 0


def verificar(descripcion: str, condicion: bool):
    """Imprime el resultado de una prueba y lleva la cuenta."""
    global aprobadas, fallidas
    if condicion:
        aprobadas += 1
        print(f"  [OK]    {descripcion}")
    else:
        fallidas += 1
        print(f"  [FALLA] {descripcion}")


def escanear(texto: str) -> List[Token]:
    """Tokens del texto sin el EOF final."""
    return Scanner(texto).scan_tokens()[:-1]


def primer_token(lexema: str) -> Token:
    return escanear(lexema)[0]


def mostrar_tokens(tokens: List[Token]):
    print("=== FLUJO DE TOKENS DEL SCANNER ===")
    print(f"{'Lín':>4} {'Col':>4}  {'Tipo':<15} {'Valor':<16} Clasificación")
    print("-" * 72)
    for token in tokens:
        if token.is_type(TokenType.NUEVA_LINEA):
            continue
        print(f"{token.linea:>4} {token.columna:>4}  {token.type.name:<15} "
              f"{repr(token.value):<16} {token.category()}")
    saltos = sum(1 for t in tokens if t.is_type(TokenType.NUEVA_LINEA))
    print(f"\nTotal: {len(tokens)} tokens (no se listan los {saltos} de NUEVA_LINEA).")


def mostrar_resumen(tokens: List[Token]):
    print("\n=== RESUMEN POR CATEGORÍA (con los métodos de Token) ===")
    grupos = [
        ("Operadores aritméticos", Token.is_arithmetic_operator),
        ("Operadores de comparación", Token.is_comparison_operator),
        ("Operadores lógicos", Token.is_logical_operator),
        ("Asignaciones", Token.is_assignment),
        ("Delimitadores", Token.is_delimiter),
        ("Símbolos de agrupación", Token.is_grouping),
        ("Palabras clave de cierre", Token.is_closing_keyword),
    ]
    for nombre, validador in grupos:
        encontrados = [str(t.value) for t in tokens if validador(t)]
        distintos = " ".join(sorted(set(encontrados)))
        print(f"  {nombre:<26} {len(encontrados):>3}   {distintos}")


def revisar_cierres(tokens: List[Token]):
    """Empareja cada si/mientras/para/repetir con su fin_* y cada símbolo de
    apertura con su cierre, usando closes_structure() y closes_group()."""
    print("\n=== EMPAREJAMIENTO DE ESTRUCTURAS Y SÍMBOLOS ===")
    estructuras: List[Token] = []
    simbolos: List[Token] = []
    for token in tokens:
        if token.is_if() or token.is_while() or token.is_for() or token.is_repeat():
            estructuras.append(token)
        elif token.is_closing_keyword():
            apertura = estructuras.pop() if estructuras else None
            verificar(f"'{token.value}' (línea {token.linea}) cierra "
                      f"'{apertura.value if apertura else '?'}' "
                      f"(línea {apertura.linea if apertura else '?'})",
                      apertura is not None and token.closes_structure(apertura))
        elif token.is_opening_symbol():
            simbolos.append(token)
        elif token.is_closing_symbol():
            apertura = simbolos.pop() if simbolos else None
            verificar(f"'{token.value}' (línea {token.linea}) cierra "
                      f"'{apertura.value if apertura else '?'}'",
                      apertura is not None and token.closes_group(apertura))
    verificar("No quedan estructuras sin cerrar", not estructuras)
    verificar("No quedan símbolos de agrupación sin cerrar", not simbolos)


def probar_registro_palabras_cierre():
    print("\n=== REGISTRO DE PALABRAS DE CIERRE EN EL SCANNER ===")
    scanner = Scanner("")
    for lexema, registrada in scanner.verificar_palabras_cierre().items():
        tipo = scanner.keywords.get(lexema)
        verificar(f"'{lexema}' -> {tipo.name if tipo else 'NO REGISTRADA'}", registrada)


def probar_validadores():
    print("\n=== PRUEBAS DE LOS VALIDADORES (cada lexema pasa por el Scanner) ===")
    # (lexema, tipo esperado, validador específico, validador de grupo, clasificación)
    casos = [
        ('+', TokenType.SUMA, None, Token.is_arithmetic_operator, "Operador aritmético"),
        ('-', TokenType.RESTA, None, Token.is_arithmetic_operator, "Operador aritmético"),
        ('*', TokenType.MULTIPLICACION, None, Token.is_arithmetic_operator, "Operador aritmético"),
        ('/', TokenType.DIVISION, None, Token.is_arithmetic_operator, "Operador aritmético"),
        ('%', TokenType.MODULO, None, Token.is_arithmetic_operator, "Operador aritmético"),
        ('==', TokenType.IGUAL, Token.is_double_char_operator, Token.is_comparison_operator, "Operador de comparación"),
        ('!=', TokenType.DIFERENTE, Token.is_double_char_operator, Token.is_comparison_operator, "Operador de comparación"),
        ('<', TokenType.MENOR, None, Token.is_comparison_operator, "Operador de comparación"),
        ('>', TokenType.MAYOR, None, Token.is_comparison_operator, "Operador de comparación"),
        ('<=', TokenType.MENOR_IGUAL, Token.is_double_char_operator, Token.is_comparison_operator, "Operador de comparación"),
        ('>=', TokenType.MAYOR_IGUAL, Token.is_double_char_operator, Token.is_comparison_operator, "Operador de comparación"),
        ('y', TokenType.AND, None, Token.is_logical_operator, "Operador lógico"),
        ('o', TokenType.OR, None, Token.is_logical_operator, "Operador lógico"),
        ('!', TokenType.NOT, None, Token.is_logical_operator, "Operador lógico"),
        ('=', TokenType.ASIGNACION, None, Token.is_assignment, "Operador de asignación"),
        (',', TokenType.COMA, Token.is_comma, Token.is_delimiter, "Símbolo delimitador"),
        ('.', TokenType.PUNTO, Token.is_period, Token.is_delimiter, "Símbolo delimitador"),
        (';', TokenType.PUNTO_COMA, Token.is_semicolon, Token.is_delimiter, "Símbolo delimitador"),
        (':', TokenType.DOS_PUNTOS, Token.is_colon, Token.is_delimiter, "Símbolo delimitador"),
        ('(', TokenType.PAREN_IZQ, Token.is_parenthesis, Token.is_opening_symbol, "Símbolo de agrupación (apertura)"),
        (')', TokenType.PAREN_DER, Token.is_parenthesis, Token.is_closing_symbol, "Símbolo de agrupación (cierre)"),
        ('{', TokenType.LLAVE_IZQ, Token.is_brace, Token.is_opening_symbol, "Símbolo de agrupación (apertura)"),
        ('}', TokenType.LLAVE_DER, Token.is_brace, Token.is_closing_symbol, "Símbolo de agrupación (cierre)"),
        ('[', TokenType.CORCHETE_IZQ, Token.is_bracket, Token.is_opening_symbol, "Símbolo de agrupación (apertura)"),
        (']', TokenType.CORCHETE_DER, Token.is_bracket, Token.is_closing_symbol, "Símbolo de agrupación (cierre)"),
        ('fin_si', TokenType.FIN_SI, Token.is_end_if, Token.is_closing_keyword, "Palabra clave de cierre"),
        ('fin_mientras', TokenType.FIN_MIENTRAS, Token.is_end_while, Token.is_closing_keyword, "Palabra clave de cierre"),
        ('fin_para', TokenType.FIN_PARA, Token.is_end_for, Token.is_closing_keyword, "Palabra clave de cierre"),
        ('fin_repetir', TokenType.FIN_REPETIR, Token.is_end_repeat, Token.is_closing_keyword, "Palabra clave de cierre"),
    ]
    for lexema, tipo, especifico, grupo, clasificacion in casos:
        tokens = escanear(lexema)
        token = tokens[0]
        correcto = (len(tokens) == 1 and token.type == tipo and grupo(token)
                    and (especifico is None or especifico(token))
                    and token.category() == clasificacion)
        nombres = " + ".join(f.__name__ for f in (especifico, grupo) if f)
        verificar(f"{lexema!r:<15} -> {tipo.name:<15} {nombres}", correcto)


def probar_casos_negativos():
    print("\n=== CASOS QUE NO DEBEN CONFUNDIRSE ===")
    asignacion = primer_token('=')
    verificar("'=' no es de comparación ni aritmético",
              not asignacion.is_comparison_operator() and not asignacion.is_arithmetic_operator())
    verificar("'==' no es asignación", not primer_token('==').is_assignment())
    verificar("'<' no es operador de dos caracteres", not primer_token('<').is_double_char_operator())
    verificar("'!=' es un solo token; '! =' son NOT y ASIGNACION",
              [t.type for t in escanear('!=')] == [TokenType.DIFERENTE]
              and [t.type for t in escanear('! =')] == [TokenType.NOT, TokenType.ASIGNACION])
    verificar("'<=' es un solo token; '< =' son MENOR y ASIGNACION",
              [t.type for t in escanear('<=')] == [TokenType.MENOR_IGUAL]
              and [t.type for t in escanear('< =')] == [TokenType.MENOR, TokenType.ASIGNACION])
    verificar("'yo' y 'oro' son identificadores, no 'y'/'o'",
              primer_token('yo').is_identifier() and primer_token('oro').is_identifier()
              and not primer_token('yo').is_logical_operator())
    verificar("'fin_si' no es fin_mientras, fin_para ni fin_repetir",
              not any(f(primer_token('fin_si')) for f in
                      (Token.is_end_while, Token.is_end_for, Token.is_end_repeat)))
    for texto in ('fin', 'finsi', 'fin_sii', 'Fin_si', 'fin_'):
        token = primer_token(texto)
        verificar(f"'{texto}' es identificador, no palabra de cierre",
                  token.is_identifier() and not token.is_closing_keyword())
    verificar("Token(SUMA, '-') armado a mano no pasa como suma",
              not Token(TokenType.SUMA, '-', linea=1).is_arithmetic_operator())
    verificar("')' cierra '(' pero ']' no",
              primer_token(')').closes_group(primer_token('('))
              and not primer_token(']').closes_group(primer_token('(')))
    verificar("fin_mientras cierra mientras pero fin_para no cierra si",
              primer_token('fin_mientras').closes_structure(primer_token('mientras'))
              and not primer_token('fin_para').closes_structure(primer_token('si')))
    verificar("'3.5' es número y '.' suelto es delimitador",
              escanear('3.5')[0].value == 3.5
              and [t.type for t in escanear('a.b')] == [TokenType.ID, TokenType.PUNTO, TokenType.ID])


def probar_errores():
    print("\n=== MANEJO DE ERRORES DEL SCANNER ===")
    for fuente in ('avanzar 10 @', 'rotulo "sin cerrar'):
        try:
            Scanner(fuente).scan_tokens()
            verificar(f"{fuente!r} debió marcar error", False)
        except Exception as error:
            verificar(f"{fuente!r} -> {error}", True)


def leer_fuente() -> str:
    """Pseudocódigo de un archivo (python main.py archivo.txt) o el de ejemplo."""
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8-sig") as archivo:
            return archivo.read()
    return PSEUDOCODIGO


def main():
    fuente = leer_fuente()
    print("=== CÓDIGO FUENTE ===")
    print(fuente)

    scanner = Scanner(fuente)
    try:
        tokens = scanner.scan_tokens()
    except Exception as error:
        print(f"Error léxico: {error}")
        sys.exit(1)

    mostrar_tokens(tokens)
    mostrar_resumen(tokens)
    revisar_cierres(tokens)
    probar_registro_palabras_cierre()
    probar_validadores()
    probar_casos_negativos()
    probar_errores()

    print(f"\n=== RESULTADO: {aprobadas} pruebas correctas, {fallidas} fallidas ===")
    if fallidas:
        sys.exit(1)
    print("Análisis léxico completado sin errores.")


if __name__ == "__main__":
    main()
