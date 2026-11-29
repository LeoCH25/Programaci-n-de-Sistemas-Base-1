from typing import List, Dict, Any, Optional

from TokenTypes import TokenType, PALABRAS_CIERRE
from Token import Token
from error_handler import ErrorHandler

# Secuencias de escape válidas dentro de una cadena y el carácter que representan
ESCAPES: Dict[str, str] = {
    'n': '\n',
    't': '\t',
    '"': '"',
    '\\': '\\',
}


class Scanner:
    def __init__(self, fuente: str, error_handler: Optional[ErrorHandler] = None):
        self.fuente = fuente
        self.tokens: List[Token] = []
        self.inicio = 0
        self.actual = 0
        self.linea = 1
        self.columna = 1
        self.posicion = 0
        # Línea y columna donde empieza el lexema actual
        self.linea_inicio = 1
        self.columna_inicio = 1

        # Inyección del manejador de errores
        self.error_handler = error_handler if error_handler is not None else ErrorHandler()

        # Palabras clave y sus correspondientes tipos de token.
        # '!' no va aquí: no es palabra, se reconoce en scan_token().
        self.keywords: Dict[str, TokenType] = {
            'si': TokenType.SI,
            'sino': TokenType.SINO,
            'entonces': TokenType.ENTONCES,
            'fin_si': TokenType.FIN_SI,
            'mientras': TokenType.MIENTRAS,
            'fin_mientras': TokenType.FIN_MIENTRAS,
            'para': TokenType.PARA,
            'fin_para': TokenType.FIN_PARA,
            'repetir': TokenType.REPETIR,
            'fin_repetir': TokenType.FIN_REPETIR,
            'funcion': TokenType.FUNCION,
            'verdadero': TokenType.BOOLEANO,
            'falso': TokenType.BOOLEANO,
            'y': TokenType.AND,
            'o': TokenType.OR,
        }

        # Instrucciones específicas de turtle
        self.turtle_instructions = {
            'avanzar', 'retroceder', 'derecha', 'izquierda', 'posicionar', 'poner_x', 'poner_y',
            'circulo', 'velocidad', 'bajar_lapiz', 'levantar_lapiz', 'grosor_lapiz', 'color_lapiz',
            'rellenar_color', 'comenzar_relleno', 'terminar_relleno', 'reiniciar', 'limpiar',
            'escribir', 'mostrar_tortuga', 'ocultar_tortuga', 'forma', 'posicion', 'coord_x',
            'coord_y', 'direccion', 'distancia', 'grados', 'radianes', 'esta_bajado', 'color',
            'es_visible', 'girar', 'grosor', 'rotulo',
        }

        # Colores predefinidos
        self.colors = {
            'rojo', 'azul', 'verde', 'amarillo', 'negro', 'blanco', 'naranja', 'morado', 'rosa',
            'gris', 'marron', 'cyan',
        }

        # Direcciones predefinidas
        self.directions = {
            'norte', 'sur', 'este', 'oeste',
        }

    def verificar_palabras_cierre(self) -> Dict[str, bool]:
        """Comprueba que cada palabra de cierre esté registrada en self.keywords
        y vinculada a su TokenType (fin_si -> FIN_SI, etc.)."""
        return {lexema: self.keywords.get(lexema) == tipo
                for tipo, lexema in PALABRAS_CIERRE.items()}

    def scan_tokens(self) -> List[Token]:
        """Escanea todo el código fuente y devuelve una lista de tokens.

        Los errores léxicos no detienen el escaneo: se reportan al
        error_handler y se continúa con el siguiente carácter.
        """
        while not self.is_at_end():
            self.marcar_inicio()
            self.scan_token()

        # Añadir token de fin de archivo (en la posición donde terminó la lectura)
        self.marcar_inicio()
        self.add_token(TokenType.EOF, "")
        return self.tokens

    def marcar_inicio(self):
        """Guarda dónde empieza el siguiente lexema."""
        self.inicio = self.actual
        self.linea_inicio = self.linea
        self.columna_inicio = self.columna

    def scan_token(self):
        """Procesa el siguiente símbolo"""
        c = self.advance()

        # Símbolos de agrupación
        if c == '(':
            self.add_token(TokenType.PAREN_IZQ)
        elif c == ')':
            self.add_token(TokenType.PAREN_DER)
        elif c == '{':
            self.add_token(TokenType.LLAVE_IZQ)
        elif c == '}':
            self.add_token(TokenType.LLAVE_DER)
        elif c == '[':
            self.add_token(TokenType.CORCHETE_IZQ)
        elif c == ']':
            self.add_token(TokenType.CORCHETE_DER)

        # Delimitadores
        elif c == ',':
            self.add_token(TokenType.COMA)
        elif c == '.':
            self.add_token(TokenType.PUNTO)
        elif c == ';':
            self.add_token(TokenType.PUNTO_COMA)
        elif c == ':':
            self.add_token(TokenType.DOS_PUNTOS)

        # Otros símbolos de un carácter
        elif c == '?':
            self.add_token(TokenType.PREGUNTA)
        elif c == '&':
            self.add_token(TokenType.AMPERSAND)

        # Operadores de uno o dos caracteres
        elif c == '=':
            self.add_token(TokenType.IGUAL if self.match('=') else TokenType.ASIGNACION)
        elif c == '!':
            self.add_token(TokenType.DIFERENTE if self.match('=') else TokenType.NOT)
        elif c == '<':
            self.add_token(TokenType.MENOR_IGUAL if self.match('=') else TokenType.MENOR)
        elif c == '>':
            self.add_token(TokenType.MAYOR_IGUAL if self.match('=') else TokenType.MAYOR)

        # Operadores aritméticos
        elif c == '+':
            self.add_token(TokenType.SUMA)
        elif c == '-':
            self.add_token(TokenType.RESTA)
        elif c == '*':
            self.add_token(TokenType.MULTIPLICACION)
        elif c == '/':
            if self.match('/'):
                # Comentario: se ignora hasta el final de la línea
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)
        elif c == '%':
            self.add_token(TokenType.MODULO)

        # Espacios en blanco
        elif c in ' \t\r':
            pass  # Ignorar espacios en blanco

        # Nueva línea
        elif c == '\n':
            self.add_token(TokenType.NUEVA_LINEA)
            self.linea += 1
            self.columna = 1  # el siguiente carácter es la columna 1 de la nueva línea

        # Cadenas de texto
        elif c == '"':
            self.string()

        # Números
        elif c.isdigit():
            self.number()

        # Identificadores y palabras clave (incluye 'y', 'o' y las palabras de cierre)
        elif c.isalpha() or c == '_':
            self.identifier()

        else:
            # En lugar de lanzar una excepción, se reporta al error_handler
            # y el escaneo sigue con el siguiente carácter.
            self.error_handler.report_unknown_char(c, self.linea_inicio, self.columna_inicio, self.inicio)

    def add_token(self, token_type: TokenType, value: Any = None):
        """Añade un nuevo token a la lista, con la línea y columna donde empieza"""
        if value is None:
            value = self.fuente[self.inicio:self.actual]

        self.tokens.append(Token(
            type=token_type,
            value=value,
            linea=self.linea_inicio,
            columna=self.columna_inicio,
            posicion=self.inicio
        ))

    def advance(self) -> str:
        """Devuelve el siguiente carácter a analizar y avanza la posición"""
        if self.is_at_end():
            return '\0'

        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        self.posicion += 1
        return c

    def is_at_end(self) -> bool:
        """Verifica si se ha llegado al final del código fuente"""
        return self.actual >= len(self.fuente)

    def match(self, expected: str) -> bool:
        """Verifica si el siguiente carácter coincide con el esperado"""
        if self.is_at_end():
            return False
        if self.fuente[self.actual] != expected:
            return False

        self.actual += 1
        self.columna += 1
        self.posicion += 1
        return True

    def peek(self) -> str:
        """Mira el siguiente carácter sin consumirlo"""
        if self.is_at_end():
            return '\0'
        return self.fuente[self.actual]

    def peek_next(self) -> str:
        """Mira el carácter después del siguiente sin consumirlo"""
        if self.actual + 1 >= len(self.fuente):
            return '\0'
        return self.fuente[self.actual + 1]

    def number(self):
        """Procesa un número (entero o decimal)"""
        while self.peek().isdigit():
            self.advance()

        # Parte decimal
        if self.peek() == '.' and self.peek_next().isdigit():
            self.advance()  # Consume el punto
            while self.peek().isdigit():
                self.advance()

        # Número mal formado: letras pegadas (10abc) o un segundo punto decimal (1.2.3).
        # Se consume el lexema completo, se reporta y no se genera token.
        if self.sigue_numero_invalido():
            while self.peek().isalnum() or self.peek() == '_' or self.sigue_otro_decimal():
                self.advance()
            text = self.fuente[self.inicio:self.actual]
            self.error_handler.report_invalid_number(text, self.linea_inicio, self.columna_inicio, self.inicio)
            return

        text = self.fuente[self.inicio:self.actual]
        parte_entera = text.split('.')[0]
        if len(parte_entera) > 1 and parte_entera.startswith('0'):
            # Advertencia: el número es válido, pero los ceros sobran (007 -> 7)
            self.error_handler.report_leading_zeros(text, self.linea_inicio, self.columna_inicio, self.inicio)

        value = float(text) if '.' in text else int(text)
        self.add_token(TokenType.NUMERO, value)

    def sigue_otro_decimal(self) -> bool:
        return self.peek() == '.' and self.peek_next().isdigit()

    def sigue_numero_invalido(self) -> bool:
        return self.peek().isalpha() or self.peek() == '_' or self.sigue_otro_decimal()

    def string(self):
        """Procesa una cadena de texto entre comillas"""
        # Posición exacta de la comilla de apertura (")
        linea_inicio = self.linea_inicio
        col_inicio = self.columna_inicio
        pos_inicio = self.inicio
        caracteres: List[str] = []

        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == '\n':
                self.linea += 1
                self.columna = 0  # advance() la deja en 1, la primera columna de la nueva línea
                caracteres.append(self.advance())
            elif self.peek() == '\\' and self.peek_next() not in ('\n', '\0'):
                # Secuencia de escape: \n \t \" \\
                linea, columna, posicion = self.linea, self.columna, self.actual
                self.advance()                    # consume '\'
                siguiente = self.advance()
                if siguiente in ESCAPES:
                    caracteres.append(ESCAPES[siguiente])
                else:
                    self.error_handler.report_invalid_escape('\\' + siguiente, linea, columna, posicion)
                    caracteres.append('\\' + siguiente)   # se conserva tal cual
            else:
                caracteres.append(self.advance())

        if self.is_at_end():
            # Se reporta en la línea y columna donde se abrió la cadena;
            # el contexto es lo que se alcanzó a leer en esa primera línea.
            texto = self.fuente[pos_inicio:].split('\n')[0]
            self.error_handler.report_unterminated_string(
                linea=linea_inicio,
                columna=col_inicio,
                posicion=pos_inicio,
                texto=texto,
            )
            return

        self.advance()  # Consume la comilla de cierre
        self.add_token(TokenType.CADENA, "".join(caracteres))

    def identifier(self):
        """Procesa un identificador o palabra clave"""
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()

        text = self.fuente[self.inicio:self.actual]

        # Verificar si es una palabra clave
        if text in self.keywords:
            token_type = self.keywords[text]
            self.add_token(token_type, text)
        # Verificar si es una instrucción de turtle
        elif text in self.turtle_instructions:
            self.add_token(TokenType.SENTENCIA, text)
        # Verificar si es un color
        elif text in self.colors:
            self.add_token(TokenType.COLOR, text)
        # Verificar si es una dirección
        elif text in self.directions:
            self.add_token(TokenType.DIRECCION, text)
        # Es un identificador regular
        else:
            self.add_token(TokenType.ID, text)
