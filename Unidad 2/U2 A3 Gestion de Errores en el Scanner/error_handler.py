from typing import List, Optional, Any

from error_types import CompilerError, NivelError, ErrorCode, ErrorFatal, ERRORES_LEXICOS
from Token import Token


class ErrorHandler:
    """Junta los errores y advertencias en lugar de detener el programa.

    El Scanner llama a los métodos report_*; al final el ErrorReporter
    imprime todo lo que se juntó.
    """

    def __init__(self, max_errores: Optional[int] = 100):
        self.errores: List[CompilerError] = []    # nivel ERROR y FATAL
        self.warnings: List[CompilerError] = []   # nivel WARNING
        self.has_errores: bool = False
        self.has_warnings: bool = False
        self.has_fatal: bool = False
        # Al llegar a este número de errores se reporta un error FATAL (None = sin límite)
        self.max_errores = max_errores

    def add_error(self, error: CompilerError):
        """Guarda el error. Si es FATAL, detiene el análisis con ErrorFatal."""
        self.errores.append(error)
        self.has_errores = True
        if error.error_codigo.nivel == NivelError.FATAL:
            self.has_fatal = True
            raise ErrorFatal(error)
        if self.max_errores is not None and self.get_error_count() >= self.max_errores:
            self.report(
                ERRORES_LEXICOS["TOO_MANY_ERRORS"],
                f"Se alcanzó el límite de {self.max_errores} errores; el análisis se detiene",
                error.linea, error.columna, error.posicion,
            )

    def add_warning(self, warning: CompilerError):
        self.warnings.append(warning)
        self.has_warnings = True

    def report(self, error_codigo: ErrorCode, mensaje: str, linea: int, columna: int,
               posicion: int = 0, token: Optional[Token] = None, contexto: Any = None):
        """Método principal para registrar errores o advertencias."""
        error = CompilerError(
            error_codigo=error_codigo,
            mensaje=mensaje,
            linea=linea,
            columna=columna,
            posicion=posicion,
            token=token,
            contexto=contexto,
        )
        if error_codigo.nivel == NivelError.WARNING:
            self.add_warning(error)
        else:
            self.add_error(error)

    # ------------------------------------------------------------------
    # Métodos utilitarios para el Scanner
    # ------------------------------------------------------------------
    def report_unknown_char(self, char: str, linea: int, columna: int, posicion: int):
        visible = char if char.isprintable() else repr(char)
        self.report(
            ERRORES_LEXICOS["UNKNOWN_CHAR"],
            f"Carácter no reconocido: '{visible}'",
            linea, columna, posicion, contexto=char,
        )

    def report_unterminated_string(self, linea: int, columna: int, posicion: int, texto: str = '"'):
        self.report(
            ERRORES_LEXICOS["UNTERMINATED_STRING"],
            "Cadena de texto sin cerrar (falta comilla de cierre)",
            linea, columna, posicion, contexto=texto,
        )

    def report_invalid_number(self, text: str, linea: int, columna: int, posicion: int):
        self.report(
            ERRORES_LEXICOS["INVALID_NUMBER"],
            f"Formato numérico inválido: '{text}'",
            linea, columna, posicion, contexto=text,
        )

    def report_invalid_escape(self, text: str, linea: int, columna: int, posicion: int):
        self.report(
            ERRORES_LEXICOS["INVALID_ESCAPE"],
            f"Secuencia de escape inválida: '{text}' (válidas: \\n \\t \\\" \\\\)",
            linea, columna, posicion, contexto=text,
        )

    def report_leading_zeros(self, text: str, linea: int, columna: int, posicion: int):
        self.report(
            ERRORES_LEXICOS["LEADING_ZEROS"],
            f"Número con ceros a la izquierda: '{text}'",
            linea, columna, posicion, contexto=text,
        )

    def clear(self):
        """Limpia la colección de errores y advertencias."""
        self.errores.clear()
        self.warnings.clear()
        self.has_errores = False
        self.has_warnings = False
        self.has_fatal = False

    def get_error_count(self) -> int:
        return len(self.errores)

    def get_warning_count(self) -> int:
        return len(self.warnings)
