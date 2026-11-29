import sys
from typing import List

from Scanner import Scanner
from Token import Token
from TokenTypes import TokenType
from error_handler import ErrorHandler
from error_reporter import ErrorReporter
from error_types import ErrorFatal

# Programa sin errores (solo una advertencia por el número 05)
PROGRAMA_VALIDO = '''// Dibuja un cuadrado
velocidad 05
repetir 4
\tavanzar 100
\tderecha 90
fin_repetir
si (x >= 10) y !(z == 5) entonces
\trotulo "Hola\\tMundo"
fin_si
'''

# Programa con errores léxicos (las líneas con tabulador prueban la alineación del '^')
PROGRAMA_CON_ERRORES = '''avanzar 100
girar 90 @
si (x >= 10) y !(z == 5) entonces
\trotulo "Hola\\qMundo"
\tx = 12.5.3
fin_si
total = 007 + 3 # comentario mal escrito
mientras x != 0 $ z <= 2
\tx = 10abc - 1
fin_mientras
escribir "sin cerrar
'''


def mostrar_codigo(codigo: str):
    for numero, linea in enumerate(codigo.split('\n'), start=1):
        if numero == codigo.count('\n') + 1 and linea == "":
            break   # no mostrar la línea vacía después del último salto
        print(f"{numero:>5} | {linea}")


def mostrar_tokens(tokens: List[Token]):
    print("\n=== TOKENS GENERADOS ===")
    print(f"{'Lín':>4} {'Col':>4}  {'Tipo':<15} {'Valor':<16} Clasificación")
    print("-" * 72)
    for token in tokens:
        if token.is_type(TokenType.NUEVA_LINEA):
            continue
        print(f"{token.linea:>4} {token.columna:>4}  {token.type.name:<15} "
              f"{repr(token.value):<16} {token.category()}")


def analizar(nombre: str, code: str) -> bool:
    """Ejecuta el análisis léxico completo. Devuelve False si hubo errores."""
    print("=" * 72)
    print(f"--- INICIANDO ANÁLISIS LÉXICO: {nombre} ---")
    print("=" * 72)
    mostrar_codigo(code)

    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler()

    # 2. Instanciar el Scanner pasando (inyectando) el error_handler
    scanner = Scanner(code, error_handler)

    # 3. Escanear tokens. Solo un error FATAL interrumpe el escaneo;
    #    en ese caso se muestran los tokens que alcanzaron a generarse.
    try:
        tokens = scanner.scan_tokens()
    except ErrorFatal:
        tokens = scanner.tokens

    # 4. Mostrar tokens reconocidos
    mostrar_tokens(tokens)

    # 5. Imprimir errores y advertencias formateados con contexto de código
    ErrorReporter.print_errors(
        error_handler.errores,
        error_handler.warnings,
        source_code=code
    )

    # 6. Resumen de estado
    if error_handler.has_errores:
        print("\n[X] El análisis léxico encontró errores. La ejecución posterior se ha detenido.\n")
        return False
    print("\n[OK] Análisis léxico completado sin errores.\n")
    return True


def main():
    if len(sys.argv) > 1:
        # python main.py programa.txt
        with open(sys.argv[1], encoding="utf-8-sig") as archivo:
            programas = [(sys.argv[1], archivo.read())]
    else:
        programas = [
            ("Ejemplo 1 (programa válido)", PROGRAMA_VALIDO),
            ("Ejemplo 2 (programa con errores)", PROGRAMA_CON_ERRORES),
        ]

    resultados = [analizar(nombre, codigo) for nombre, codigo in programas]

    # Si algún análisis tuvo errores, el programa termina con código 1
    if not all(resultados):
        sys.exit(1)


if __name__ == "__main__":
    main()
