from typing import List, Optional

from error_types import CompilerError


class ErrorReporter:
    @staticmethod
    def get_source_line(source_code: str, linea: int) -> Optional[str]:
        """Devuelve la línea 'linea' (desde 1) del código fuente, lista para imprimirse.

        Se separa solo por '\\n', igual que cuenta las líneas el Scanner, para que
        el número de línea del error coincida con el texto mostrado. Se quita el
        '\\r' final (archivos de Windows) y cualquier otro carácter de control,
        excepto el tabulador, se cambia por un espacio: así la línea conserva su
        longitud (las columnas no cambian) y la consola no la desacomoda.
        """
        lines = source_code.split('\n')
        if 1 <= linea <= len(lines):
            line = lines[linea - 1].rstrip('\r')
            return "".join(ch if ch == '\t' or ch.isprintable() else ' ' for ch in line)
        return None

    @staticmethod
    def build_pointer(context_line: str, columna: int, longitud: int = 1) -> str:
        """Arma la línea del puntero: '^' en la columna del error y '~' bajo el resto del lexema.

        Antes del '^' se copia cada tabulador de la línea original y los demás
        caracteres se cambian por espacios; así el '^' queda alineado aunque la
        línea tenga tabuladores.
        """
        columna = max(1, min(columna, len(context_line) + 1))
        prefix_chars = context_line[:columna - 1]
        pointer_prefix = "".join('\t' if ch == '\t' else ' ' for ch in prefix_chars)
        restantes = max(0, len(context_line) - columna)   # caracteres después del '^'
        subrayado = '~' * min(max(0, longitud - 1), restantes)
        return pointer_prefix + '^' + subrayado

    @staticmethod
    def format_error_with_context(error: CompilerError, source_code: str) -> str:
        """Formatea un error mostrando la línea exacta del código fuente y el puntero '^',
        preservando tabuladores (\\t) y limpiando retornos de carro (\\r)."""
        context_line = ErrorReporter.get_source_line(source_code, error.linea)
        if context_line is None:
            return str(error)
        longitud = len(error.contexto) if isinstance(error.contexto, str) else 1
        pointer = ErrorReporter.build_pointer(context_line, error.columna, longitud)
        margen = f"{error.linea:>5} | "
        vacio = " " * (len(margen) - 2) + "| "      # mismo ancho que 'margen'
        return f"{error}\n{margen}{context_line}\n{vacio}{pointer}"

    @staticmethod
    def print_errors(errores: List[CompilerError], warnings: List[CompilerError],
                     show_warnings: bool = True, source_code: Optional[str] = None):
        """Imprime todos los errores y advertencias registrados."""
        if errores:
            print("\n=== ERRORES ===")
            for error in errores:
                if source_code:
                    print(ErrorReporter.format_error_with_context(error, source_code))
                else:
                    print(f"  [X] {error}")

        if warnings and show_warnings:
            print("\n=== ADVERTENCIAS ===")
            for warning in warnings:
                if source_code:
                    print(ErrorReporter.format_error_with_context(warning, source_code))
                else:
                    print(f"  [!] {warning}")

        print(f"\nResumen: {len(errores)} error(es), {len(warnings)} advertencia(s).")

    @staticmethod
    def generate_error_report(errores: List[CompilerError], warnings: List[CompilerError]) -> str:
        """Genera un reporte consolidado en formato texto."""
        report = []
        if errores:
            report.append("=== ERRORES ===")
            for error in errores:
                report.append(f"[ERROR] {error}")
        if warnings:
            report.append("\n=== ADVERTENCIAS ===")
            for warning in warnings:
                report.append(f"[WARNING] {warning}")
        report.append(f"\nTotal: {len(errores)} error(es), {len(warnings)} advertencia(s).")
        return "\n".join(report)
