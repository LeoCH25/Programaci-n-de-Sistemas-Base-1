# U2 A3 · Integración del módulo de gestión de errores en el Scanner

Analizador léxico del traductor de pseudocódigo (instrucciones de Turtle). Cuando encuentra un error léxico, el `Scanner` ya no lanza una excepción: lo reporta a un `ErrorHandler` y sigue analizando. Al final, el `ErrorReporter` muestra cada error con la línea del código y un puntero `^` en la columna exacta.

**Alumno:** Chavarria Uribe Leo · **Materia:** Programación de Sistemas de Base 1 · **Docente:** Dr. Dante Adolfo Muñoz Quintero

## Archivos

| Archivo | Contenido |
|---|---|
| `error_types.py` | `NivelError`, `FaseError`, `ErrorCode`, `CompilerError`, `ErrorFatal` y los catálogos de errores léxicos, sintácticos y semánticos. |
| `error_handler.py` | `ErrorHandler`: guarda errores y advertencias, maneja las banderas de estado y detiene el análisis ante un error fatal. |
| `error_reporter.py` | `ErrorReporter`: imprime cada error con su línea de código y el puntero `^` (respeta tabuladores). |
| `Scanner.py` | Recibe el `error_handler` por inyección y le reporta los errores léxicos. |
| `Token.py`, `TokenTypes.py` | Tokens y validadores de la actividad U2 A2. |
| `main.py` | Punto de entrada: conecta todo el flujo. |
| `pruebas.py` | Pruebas automáticas del módulo de errores. |

## Cómo ejecutar

```
python main.py                 # analiza un programa válido y uno con errores
python main.py programa.txt    # analiza un archivo propio
python pruebas.py              # pruebas automáticas
```

Si el análisis encuentra errores, `main.py` termina con código de salida 1.

## Catálogo de errores léxicos

| Código | Nombre | Nivel | Ejemplo |
|---|---|---|---|
| L001 | `UNKNOWN_CHAR` | ERROR | `girar 90 @` |
| L002 | `UNTERMINATED_STRING` | ERROR | `escribir "sin cerrar` |
| L003 | `INVALID_NUMBER` | ERROR | `12.5.3`, `10abc` |
| L004 | `INVALID_ESCAPE` | ERROR | `"Hola\qMundo"` (válidas: `\n \t \" \\`) |
| L005 | `LEADING_ZEROS` | WARNING | `007` |
| L006 | `TOO_MANY_ERRORS` | FATAL | se alcanzó `max_errores` (100 por defecto) |

También están los catálogos sintáctico (S001–S003) y semántico (E001–E004), preparados para las siguientes fases.

## Ejemplo de salida

```
[Léxico] Error L003: Formato numérico inválido: '12.5.3' (Línea 5, Columna 6)
    5 | 	x = 12.5.3
      | 	    ^~~~~~
```

## Cambios respecto a los archivos base

- **`error_types.py`:**
  - `INCOMPLETE_EXPRESSION` tenía la fase `SEMANTICO`; se cambió a `SINTAXIS`.
  - Se corrigió la clave `USE_BEFORE_INICIALIZATION` → `USE_BEFORE_INITIALIZATION`.
  - Se agregaron L005 (advertencia) y L006 (fatal).
  - `CompilerError` indica si es advertencia, error o error fatal.
  - Nueva excepción `ErrorFatal`.
- **`error_handler.py`:**
  - Nueva bandera `has_fatal` y límite `max_errores`.
  - Cada método de reporte guarda el lexema en `contexto` para subrayarlo.
  - Nuevo `report_leading_zeros()`.
- **`error_reporter.py`:**
  - Las líneas se separan solo por `\n`, igual que en el Scanner, y se quita el `\r` final.
  - Se agregó margen con el número de línea y subrayado `~` bajo el lexema.
  - Los iconos se cambiaron por `[X]` y `[!]` para que funcione en cualquier consola de Windows.
- **`Scanner.py`:**
  - No queda ningún `raise`: carácter desconocido, cadena sin cerrar, número mal formado y escape inválido se reportan al `error_handler`.
  - Cada token y cada error guardan la línea y columna donde empieza el lexema.
  - Dentro de una cadena, la columna se reinicia bien después de un salto de línea.
  - Se agregaron comentarios `//` y secuencias de escape en cadenas.
- **`main.py`:** sigue los 6 pasos: crear el `ErrorHandler`, inyectarlo al `Scanner`, escanear, mostrar los tokens, imprimir los errores con `ErrorReporter` y detenerse si `has_errores` es verdadero.
