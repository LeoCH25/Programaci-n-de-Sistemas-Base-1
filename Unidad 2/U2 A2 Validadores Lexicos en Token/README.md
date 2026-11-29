# U2 A2 · Extensión de validadores léxicos en `Token.py`

Analizador léxico del traductor de pseudocódigo (instrucciones de Turtle) hecho en clase, extendido con métodos auxiliares de validación en la clase `Token`.

**Alumno:** Chavarria Uribe Leo · **Materia:** Programación de Sistemas de Base 1 · **Docente:** Dr. Dante Adolfo Muñoz Quintero

## Archivos

| Archivo | Contenido |
|---|---|
| `TokenTypes.py` | Enum `TokenType` y catálogos que asocian cada tipo con su lexema (operadores, delimitadores, agrupación, palabras de cierre). |
| `Token.py` | Clase `Token` con los métodos auxiliares de validación y clasificación. |
| `Scanner.py` | Motor de escaneo: recorre la fuente y genera los tokens. |
| `main.py` | Punto de entrada y script de pruebas. |

## Cómo ejecutar

```
python main.py                 # analiza el pseudocódigo de ejemplo y corre las pruebas
python main.py programa.txt    # analiza un archivo propio y corre las pruebas
```

Probado con Python 3.13; no usa librerías externas.

## Métodos auxiliares agregados a `Token`

Cada validador revisa el **tipo** del token y que su **lexema** sea el que corresponde a ese tipo según el catálogo de `TokenTypes.py`.

| Grupo | Métodos |
|---|---|
| Operadores aritméticos `+ - * / %` | `is_arithmetic_operator()` |
| Operadores de comparación `== != < > <= >=` | `is_comparison_operator()`, `is_double_char_operator()` |
| Operadores lógicos `y o !` | `is_logical_operator()` |
| Asignación `=` | `is_assignment()` |
| Cualquier operador | `is_operator()`, `operator_category()` |
| Delimitadores `, . ; :` | `is_comma()`, `is_period()`, `is_semicolon()`, `is_colon()`, `is_delimiter()` |
| Agrupación `( ) { } [ ]` | `is_parenthesis()`, `is_brace()`, `is_bracket()`, `is_opening_symbol()`, `is_closing_symbol()`, `is_grouping()`, `closes_group(apertura)`, `symbol_category()` |
| Palabras clave de cierre | `is_end_if()`, `is_end_while()`, `is_end_for()`, `is_end_repeat()`, `is_closing_keyword()`, `closes_structure(apertura)` |
| Clasificación general | `category()` |

## Cambios respecto a los archivos base

- **`TokenTypes.py`:** el dos puntos se llamaba `DOSPUNTOS` en `TokenTypes.py` y `Scanner.py`, pero `DOS_PUNTOS` en `Token.py`; se unificó como `DOS_PUNTOS`. Se agregaron los catálogos de lexemas.
- **`Token.py`:** `is_arithmetic_operator()` incluía `ASIGNACION`; ahora la asignación tiene su propio método (`is_assignment()`). Se agregaron los validadores de la tabla anterior.
- **`Scanner.py`:**
  - Se corrigió `TokenType.ASIGNACON` → `TokenType.ASIGNACION`.
  - Se quitó `'!'` del diccionario de palabras clave, porque ahí nunca se alcanzaba (el `!` se reconoce en `scan_token()`).
  - Después de un salto de línea, la columna vuelve a 1.
  - El token `EOF` toma la posición final.
  - `rotulo` se agregó a las instrucciones de Turtle.
  - Nuevo método `verificar_palabras_cierre()`, que comprueba que `fin_si`, `fin_mientras`, `fin_para` y `fin_repetir` estén registradas con su `TokenType`.
- **`main.py`:** escanea el programa, muestra cada token con su clasificación y ejecuta las pruebas:
  - Registro de las palabras de cierre.
  - Cada operador, delimitador, símbolo de agrupación y palabra de cierre pasado por el `Scanner`.
  - Emparejamiento de `si/fin_si`, `mientras/fin_mientras`, `para/fin_para`, `repetir/fin_repetir` y de `( ) { } [ ]`.
  - Casos que no deben confundirse, como `=` contra `==`, `fin` o `Fin_si` como identificadores y `!=` contra `! =`.
  - Errores léxicos.
