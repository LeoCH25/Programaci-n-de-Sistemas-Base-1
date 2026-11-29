"""Pruebas automáticas del módulo de errores.  Uso:  python pruebas.py"""
import ast
import random
from pathlib import Path

from Scanner import Scanner
from TokenTypes import TokenType
from error_handler import ErrorHandler
from error_reporter import ErrorReporter
from error_types import (ErrorFatal, FaseError, NivelError, ERRORES_LEXICOS,
                         ERRORES_SINTAXIS, ERRORES_SEMANTICOS)

aprobadas = 0
fallidas = 0


def verificar(descripcion: str, condicion: bool):
    global aprobadas, fallidas
    if condicion:
        aprobadas += 1
        print(f"  [OK]    {descripcion}")
    else:
        fallidas += 1
        print(f"  [FALLA] {descripcion}")


def escanear(fuente: str, **opciones):
    handler = ErrorHandler(**opciones)
    tokens = Scanner(fuente, handler).scan_tokens()
    return tokens, handler


def codigos(handler: ErrorHandler):
    return [(e.error_codigo.codigo, e.linea, e.columna) for e in handler.errores + handler.warnings]


def puntero_alineado(error, fuente: str) -> bool:
    """Expande los tabuladores como lo haría la consola y revisa que el '^'
    quede exactamente debajo del carácter de la columna reportada."""
    salida = ErrorReporter.format_error_with_context(error, fuente).split('\n')
    linea_codigo, linea_puntero = salida[1].expandtabs(8), salida[2].expandtabs(8)
    original = ErrorReporter.get_source_line(fuente, error.linea)
    margen = len(salida[1]) - len(original)
    esperado = original[error.columna - 1] if error.columna <= len(original) else None
    pos = linea_puntero.index('^')
    prefijo = (salida[1][:margen] + original[:error.columna - 1]).expandtabs(8)
    return pos == len(prefijo) and (esperado is None or linea_codigo[pos] == esperado.expandtabs(8)[0])


def probar_catalogo():
    print("\n=== CATÁLOGO DE ERRORES ===")
    todos = list(ERRORES_LEXICOS.values()) + list(ERRORES_SINTAXIS.values()) + list(ERRORES_SEMANTICOS.values())
    verificar("Los códigos de error no se repiten", len({e.codigo for e in todos}) == len(todos))
    for catalogo, fase, letra in ((ERRORES_LEXICOS, FaseError.LEXICO, "L"),
                                  (ERRORES_SINTAXIS, FaseError.SINTAXIS, "S"),
                                  (ERRORES_SEMANTICOS, FaseError.SEMANTICO, "E")):
        verificar(f"Catálogo {fase.value}: todos con fase {fase.name} y código {letra}###",
                  all(e.fase == fase and e.codigo.startswith(letra) and len(e.codigo) == 4
                      for e in catalogo.values()))
    verificar("Cada código tiene nivel WARNING, ERROR o FATAL",
              all(isinstance(e.nivel, NivelError) for e in todos))


def probar_scanner_sin_excepciones():
    print("\n=== SCANNER SIN EXCEPCIONES DIRECTAS ===")
    arbol = ast.parse(Path(__file__).with_name("Scanner.py").read_text(encoding="utf-8"))
    verificar("Scanner.py no contiene ningún 'raise'",
              not any(isinstance(nodo, ast.Raise) for nodo in ast.walk(arbol)))
    verificar("Sin error_handler, el Scanner crea uno propio",
              isinstance(Scanner("x").error_handler, ErrorHandler))
    handler = ErrorHandler()
    verificar("El error_handler inyectado es el mismo objeto", Scanner("x", handler).error_handler is handler)


def probar_errores_lexicos():
    print("\n=== ERRORES LÉXICOS: CÓDIGO, LÍNEA Y COLUMNA ===")
    casos = [
        ("girar 90 @", [("L001", 1, 10)]),
        ("a\n\tb $ c", [("L001", 2, 4)]),
        ('rotulo "sin cerrar', [("L002", 1, 8)]),
        ('x = 1\n  escribir "abc\nmas texto', [("L002", 2, 12)]),
        ("x = 12.5.3", [("L003", 1, 5)]),
        ("x = 10abc - 1", [("L003", 1, 5)]),
        ('rotulo "ab\\qcd"', [("L004", 1, 11)]),
        ("velocidad 007", [("L005", 1, 11)]),
        ("@ # $", [("L001", 1, 1), ("L001", 1, 3), ("L001", 1, 5)]),
    ]
    for fuente, esperado in casos:
        _, handler = escanear(fuente)
        verificar(f"{fuente!r:<36} -> {esperado}", codigos(handler) == esperado)

    tokens, handler = escanear("avanzar 10 @ girar 90")
    verificar("Después de un error el escaneo continúa",
              [t.value for t in tokens if t.type != TokenType.EOF] == ["avanzar", 10, "girar", 90])
    _, handler = escanear("velocidad 05")
    verificar("Una advertencia no marca has_errores",
              handler.has_warnings and not handler.has_errores and handler.get_warning_count() == 1)


def probar_cadenas_y_comentarios():
    print("\n=== CADENAS Y COMENTARIOS ===")
    tokens, handler = escanear(r'rotulo "a\tb\nc\"d\\e"')
    verificar("Escapes \\t \\n \\\" \\\\ se convierten", tokens[1].value == 'a\tb\nc"d\\e' and not handler.errores)
    tokens, _ = escanear('avanzar 10 // comentario @ $ #\ngirar 90')
    verificar("Un comentario // se ignora (con todo y caracteres raros)",
              [t.value for t in tokens if t.type not in (TokenType.NUEVA_LINEA, TokenType.EOF)]
              == ["avanzar", 10, "girar", 90])
    tokens, _ = escanear('escribir "linea1\nlinea2" girar')
    verificar("Cadena de varias líneas: el token conserva la línea donde empieza",
              (tokens[1].linea, tokens[1].columna, tokens[2].linea) == (1, 10, 2))


def probar_puntero():
    print("\n=== PUNTERO '^' Y TABULADORES ===")
    fuentes = [
        "girar 90 @",
        "\tx = 12.5.3",
        "\t\tsi a $ b",
        "a\tb\t@",
        'si x\n\t  rotulo "Hola\\qMundo"',
        "total = 007 + 3",
        "uno\r\ndos @\r\ntres",
    ]
    for fuente in fuentes:
        _, handler = escanear(fuente)
        for error in handler.errores + handler.warnings:
            verificar(f"{fuente!r:<30} '^' bajo la columna {error.columna}", puntero_alineado(error, fuente))
    _, handler = escanear("uno\r\ndos @\r\ntres")
    texto = ErrorReporter.format_error_with_context(handler.errores[0], "uno\r\ndos @\r\ntres")
    verificar("Con saltos \\r\\n el contexto no incluye el '\\r'", "\r" not in texto and "dos @" in texto)
    _, handler = escanear("x = 10abc")
    verificar("El lexema se subraya: ^~~~~",
              ErrorReporter.format_error_with_context(handler.errores[0], "x = 10abc").endswith("^~~~~"))


def probar_fatal():
    print("\n=== ERRORES FATALES ===")
    handler = ErrorHandler(max_errores=3)
    scanner = Scanner("@ @ @ @ @ avanzar", handler)
    try:
        scanner.scan_tokens()
        detenido = False
    except ErrorFatal as fatal:
        detenido = fatal.error.error_codigo.codigo == "L006"
    verificar("Al llegar al límite de errores se lanza ErrorFatal (L006)", detenido)
    verificar("La bandera has_fatal queda activa y se guardan 3 errores + el fatal",
              handler.has_fatal and handler.get_error_count() == 4)
    verificar("El escaneo se detuvo (no llegó a 'avanzar')", all(t.value != "avanzar" for t in scanner.tokens))

    handler = ErrorHandler()
    try:
        handler.report(ERRORES_SEMANTICOS["DIVISION_BY_ZERO"], "División entre cero", 1, 5)
        lanzado = False
    except ErrorFatal:
        lanzado = True
    verificar("Un código de nivel FATAL (E003) lanza ErrorFatal", lanzado and handler.has_fatal)
    handler.clear()
    verificar("clear() reinicia listas y banderas",
              not (handler.errores or handler.warnings or handler.has_errores
                   or handler.has_warnings or handler.has_fatal))


def probar_reportes():
    print("\n=== REPORTES ===")
    _, handler = escanear("total = 007 @")
    texto = ErrorReporter.generate_error_report(handler.errores, handler.warnings)
    verificar("generate_error_report incluye errores, advertencias y total",
              "[ERROR]" in texto and "[WARNING]" in texto and "1 error(es), 1 advertencia(s)" in texto)


def probar_aleatorios():
    print("\n=== PROGRAMAS ALEATORIOS ===")
    alfabeto = 'abyo_fin si()[]{},.;:+-*/%=!<>@#$\\\n\t\r 0123456789"'
    random.seed(7)
    ok = True
    for _ in range(5000):
        fuente = "".join(random.choice(alfabeto) for _ in range(random.randint(0, 60)))
        try:
            tokens, handler = escanear(fuente)
            ok &= tokens[-1].type == TokenType.EOF
            for error in handler.errores + handler.warnings:
                ok &= puntero_alineado(error, fuente)
        except Exception as error:   # el Scanner nunca debe lanzar excepciones
            print("   ", repr(fuente), error)
            ok = False
    verificar("5000 programas aleatorios: sin excepciones y con el '^' alineado", ok)


if __name__ == "__main__":
    probar_catalogo()
    probar_scanner_sin_excepciones()
    probar_errores_lexicos()
    probar_cadenas_y_comentarios()
    probar_puntero()
    probar_fatal()
    probar_reportes()
    probar_aleatorios()
    print(f"\n=== RESULTADO: {aprobadas} pruebas correctas, {fallidas} fallidas ===")
    raise SystemExit(1 if fallidas else 0)
