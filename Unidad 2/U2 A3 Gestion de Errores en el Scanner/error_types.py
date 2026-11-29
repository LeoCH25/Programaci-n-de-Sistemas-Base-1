from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional, Any, Dict

from Token import Token


class NivelError(Enum):
    WARNING = auto()   # se reporta y el análisis continúa normalmente
    ERROR = auto()     # se reporta; el scanner se recupera y sigue analizando
    FATAL = auto()     # se reporta y se detiene el análisis (ErrorFatal)


class FaseError(Enum):
    LEXICO = "Léxico"
    SINTAXIS = "Sintáctico"
    SEMANTICO = "Semántico"
    RUNTIME = "Ejecución"


@dataclass(frozen=True)
class ErrorCode:
    """Entrada del catálogo: qué error es (no dónde ocurrió)."""
    codigo: str
    descripcion: str
    nivel: NivelError
    fase: FaseError


# Catálogo de errores léxicos (los reporta el Scanner)
ERRORES_LEXICOS: Dict[str, ErrorCode] = {
    "UNKNOWN_CHAR": ErrorCode("L001", "Carácter desconocido", NivelError.ERROR, FaseError.LEXICO),
    "UNTERMINATED_STRING": ErrorCode("L002", "Cadena sin terminar", NivelError.ERROR, FaseError.LEXICO),
    "INVALID_NUMBER": ErrorCode("L003", "Número inválido", NivelError.ERROR, FaseError.LEXICO),
    "INVALID_ESCAPE": ErrorCode("L004", "Secuencia de escape inválida", NivelError.ERROR, FaseError.LEXICO),
    "LEADING_ZEROS": ErrorCode("L005", "Número con ceros a la izquierda", NivelError.WARNING, FaseError.LEXICO),
    "TOO_MANY_ERRORS": ErrorCode("L006", "Demasiados errores", NivelError.FATAL, FaseError.LEXICO),
}

# Catálogo de errores sintácticos (preparado para la siguiente fase)
ERRORES_SINTAXIS: Dict[str, ErrorCode] = {
    "UNEXPECTED_TOKEN": ErrorCode("S001", "Token inesperado", NivelError.ERROR, FaseError.SINTAXIS),
    "MISSING_TOKEN": ErrorCode("S002", "Token esperado no encontrado", NivelError.ERROR, FaseError.SINTAXIS),
    "INCOMPLETE_EXPRESSION": ErrorCode("S003", "Expresión incompleta", NivelError.ERROR, FaseError.SINTAXIS),
}

# Catálogo de errores semánticos
ERRORES_SEMANTICOS: Dict[str, ErrorCode] = {
    "UNDEFINED_VARIABLE": ErrorCode("E001", "Variable no definida", NivelError.ERROR, FaseError.SEMANTICO),
    "TYPE_MISMATCH": ErrorCode("E002", "Incompatibilidad de tipos", NivelError.ERROR, FaseError.SEMANTICO),
    "DIVISION_BY_ZERO": ErrorCode("E003", "División por cero", NivelError.FATAL, FaseError.SEMANTICO),
    "USE_BEFORE_INITIALIZATION": ErrorCode("E004", "Variable usada sin inicializar", NivelError.ERROR,
                                           FaseError.SEMANTICO),
}


@dataclass
class CompilerError:
    """Un error que sí ocurrió: cuál es (error_codigo), su mensaje y dónde está."""
    error_codigo: ErrorCode
    mensaje: str
    linea: int
    columna: int
    posicion: int = 0
    token: Optional[Token] = None
    contexto: Optional[Any] = None  # lexema que causó el error; el ErrorReporter lo subraya

    def __str__(self) -> str:
        etiqueta = {
            NivelError.WARNING: "Advertencia",
            NivelError.ERROR: "Error",
            NivelError.FATAL: "Error fatal",
        }[self.error_codigo.nivel]
        return (f"[{self.error_codigo.fase.value}] {etiqueta} {self.error_codigo.codigo}: "
                f"{self.mensaje} (Línea {self.linea}, Columna {self.columna})")


class ErrorFatal(Exception):
    """Se lanza al registrar un error de nivel FATAL; detiene el análisis."""

    def __init__(self, error: CompilerError):
        super().__init__(str(error))
        self.error = error
