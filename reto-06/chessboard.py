import argparse

#Reto de hoy: Tablero de ajedrez
# Esta clase representa un tablero de ajedrez con todas sus funcionalidades

class Tablero:
    # El método __init__ se ejecuta automáticamente cuando creamos un nuevo objeto Tablero
    def __init__(self):
        # Crear un tablero 8x8 lleno de puntos (.) que representan casillas vacías
        # La lista comprensiva [["." for _ in range(8)] for _ in range(8)] crea 8 filas de 8 columnas
        self.tablero = [["." for _ in range(8)] for _ in range(8)] 
        self.filas = 8        # Almacenamos el número de filas
        self.columnas = 8     # Almacenamos el número de columnas
        self.turno = "blanco"  # En ajedrez, las blancas juegan primero.
        self.partida_terminada = False
        self.casilla_al_paso = None  # Casilla que acaba de atravesar un peón.
        self.derechos_enroque = {
            "blanco": {"rey": True, "a": True, "h": True},
            "negro": {"rey": True, "a": True, "h": True},
        }
        self.inicializar_piezas()  # Llamamos a la función que coloca todas las piezas en su posición inicial
    
    def mostrar(self):
        # Esta función imprime el tablero en la consola de forma visual y legible
        
        # Crear la fila de letras A-H (las columnas del tablero)
        columnas = "ABCDEFGH"
        print("  " + " ".join(columnas))  # Imprime "  A B C D E F G H" al inicio
        
        # Recorrer cada fila del tablero y mostrarla
        for indice, fila in enumerate(self.tablero):
            # enumerate nos da el índice (0-7) y el contenido de cada fila
            numero_fila = 8 - indice  # Convertimos el índice a número de fila (8, 7, 6... 1)
            # Imprimimos el número de la fila seguido de las piezas separadas por espacios
            print(f"{numero_fila} " + " ".join(fila))
    
    def inicializar_piezas(self):
        # Esta función coloca todas las piezas en su posición inicial de ajedrez
        
        # Colocar peones negros en la fila 1 (índice 1) - la segunda fila del tablero
        for columna in range(self.columnas):
            self.tablero[1][columna] = "p"  # "p" representa un peón negro
        
        # Colocar peones blancos en la fila 6 (índice 6) - la séptima fila del tablero
        for columna in range(self.columnas):
            self.tablero[6][columna] = "P"  # "P" representa un peón blanco
        
        # Definir el orden de las piezas principales (de izquierda a derecha)
        # T=Torre, C=Caballo, A=Alfil, Q=Reina, K=Rey
        piezas_blancas = ["T", "C", "A", "Q", "K", "A", "C", "T"]  # Piezas blancas (mayúsculas)
        piezas_negras = ["t", "c", "a", "q", "k", "a", "c", "t"]    # Piezas negras (minúsculas)
        
        # Colocar piezas negras en la fila 0 (primera fila del tablero)
        self.tablero[0] = piezas_negras
        
        # Colocar piezas blancas en la fila 7 (última fila del tablero)
        self.tablero[7] = piezas_blancas

    def convertir_coordenadas(self, coordenada):
        """
        Convierte la notación de ajedrez (como 'e2') a índices de matriz [fila, columna]
        
        Ejemplo: 'e2' → columna 4 (E=4), fila 6 (porque 8-2=6)
        Las columnas van de 0-7 (A-H)
        Las filas van de 0-7 (representando 8-1 en la pantalla)
        """
        if (
            not isinstance(coordenada, str)
            or len(coordenada) != 2
            or coordenada[0].upper() not in "ABCDEFGH"
            or coordenada[1] not in "12345678"
        ):
            raise ValueError(f"Coordenada inválida: {coordenada!r}. Usa una casilla de a1 a h8")

        # Convertimos la letra de la columna (A-H) a un número (0-7)
        # ord('A') da el código ASCII de 'A'
        # Si es 'e', upper() la convierte en 'E': ord('E') - ord('A') da 4
        columna = ord(coordenada[0].upper()) - ord('A')
        
        # Convertimos el número de fila (1-8) a índice (7-0)
        # Si es fila 2, entonces 8 - 2 = 6 (el índice en la matriz)
        fila = 8 - int(coordenada[1])
        
        return fila, columna

    def validar_movimiento(self, origen, destino, mostrar_errores=True):
        """
        Valida si el movimiento es legal según las reglas del ajedrez
        Para cada tipo de pieza, llamamos a su función específica de validación
        mostrar_errores=False permite consultar amenazas sin imprimir errores.
        """
        # Convertir coordenadas de notación ajedrez a índices de matriz
        fila_o, col_o = self.convertir_coordenadas(origen)
        fila_d, col_d = self.convertir_coordenadas(destino)
        
        # Obtener la pieza que se quiere mover
        pieza = self.tablero[fila_o][col_o]
        
        # Validar según el tipo de pieza (usamos .upper() para verificar sin importar color)
        if pieza.upper() == 'P':  # Si es un Peón
            return self.validar_peon(fila_o, col_o, fila_d, col_d, pieza, mostrar_errores)
        elif pieza.upper() == 'T':  # Si es una Torre
            return self.validar_torre(fila_o, col_o, fila_d, col_d, pieza, mostrar_errores)
        elif pieza.upper() == 'C':  # Si es un Caballo
            return self.validar_caballo(fila_o, col_o, fila_d, col_d, pieza, mostrar_errores)
        elif pieza.upper() == 'A':  # Si es un Alfil
            return self.validar_alfil(fila_o, col_o, fila_d, col_d, pieza, mostrar_errores)
        elif pieza.upper() == 'Q':  # Si es una Reina
            return self.validar_reina(fila_o, col_o, fila_d, col_d, pieza, mostrar_errores)
        elif pieza.upper() == 'K':  # Si es un Rey
            return self.validar_rey(fila_o, col_o, fila_d, col_d, pieza, mostrar_errores)
        
        return True

    def _es_captura_al_paso(self, fila_o, col_o, fila_d, col_d):
        """Comprueba la captura especial sin modificar el tablero."""
        pieza = self.tablero[fila_o][col_o]
        if pieza not in ('P', 'p'):
            return False
        direccion = -1 if pieza == 'P' else 1
        peon_rival = 'p' if pieza == 'P' else 'P'
        return (
            (fila_d, col_d) == self.casilla_al_paso
            and self.tablero[fila_d][col_d] == "."
            and fila_d == fila_o + direccion
            and abs(col_d - col_o) == 1
            and self.tablero[fila_o][col_d] == peon_rival
        )

    def validar_peon(self, fila_o, col_o, fila_d, col_d, pieza, mostrar_errores=True):
        """
        Valida movimiento de peón
        
        Reglas del peón:
        - Movimiento normal: 1 casilla hacia adelante (2 casillas si está en posición inicial)
        - Solo puede moverse hacia adelante, no hacia atrás
        - Captura: solo en diagonal, 1 casilla
        - Los blancos disminuyen el índice de fila; los negros lo incrementan
        """
        # Obtener la pieza que hay en la casilla destino
        pieza_destino = self.tablero[fila_d][col_d]

        # La captura al paso es la única captura diagonal hacia una casilla vacía.
        if self._es_captura_al_paso(fila_o, col_o, fila_d, col_d):
            return True
        
        if pieza == 'P':  # Peón blanco (mayúscula)
            # Si la casilla destino está vacía, es movimiento normal (sin captura)
            if pieza_destino == ".":
                # El peón no puede cambiar de columna sin capturar
                if col_o != col_d:
                    if mostrar_errores:
                        print("Error: Peón no puede moverse diagonalmente (sin capturar)")
                    return False
                
                # Fila inicial: índice 6, fila 2 del tablero mostrado
                if fila_o == 6:
                    # Puede moverse 1 o 2 casillas: a fila 5 o 4
                    if fila_d not in [4, 5]:
                        if mostrar_errores:
                            print("Error: Peón puede moverse 1 o 2 casillas")
                        return False
                    if fila_d == 4 and self.tablero[5][col_o] != ".":
                        if mostrar_errores:
                            print("Error: Hay una pieza en el camino del peón")
                        return False
                else:  # Si ya se ha movido antes
                    # Solo puede moverse 1 casilla hacia adelante
                    if fila_d != fila_o - 1:
                        if mostrar_errores:
                            print("Error: Peón solo puede moverse 1 casilla")
                        return False
            else:  # Si hay una pieza en destino, es captura
                # La captura debe ser diagonal (1 columna a izquierda o derecha)
                # y solo 1 fila hacia adelante
                if abs(col_d - col_o) != 1 or fila_d != fila_o - 1:
                    if mostrar_errores:
                        print("Error: Peón solo captura 1 casilla diagonalmente")
                    return False
        
        else:  # Peón negro (minúscula 'p')
            # Si la casilla destino está vacía, es movimiento normal (sin captura)
            if pieza_destino == ".":
                # El peón no puede cambiar de columna sin capturar
                if col_o != col_d:
                    if mostrar_errores:
                        print("Error: Peón no puede moverse diagonalmente (sin capturar)")
                    return False
                
                # Fila inicial: índice 1, fila 7 del tablero mostrado
                if fila_o == 1:
                    # Puede moverse 1 o 2 casillas: a fila 2 o 3
                    if fila_d not in [2, 3]:
                        if mostrar_errores:
                            print("Error: Peón puede moverse 1 o 2 casillas")
                        return False
                    if fila_d == 3 and self.tablero[2][col_o] != ".":
                        if mostrar_errores:
                            print("Error: Hay una pieza en el camino del peón")
                        return False
                else:  # Si ya se ha movido antes
                    # Solo puede moverse 1 casilla hacia adelante (incrementar fila)
                    if fila_d != fila_o + 1:
                        if mostrar_errores:
                            print("Error: Peón solo puede moverse 1 casilla")
                        return False
            else:  # Si hay una pieza en destino, es captura
                # La captura debe ser diagonal (1 columna a izquierda o derecha)
                # y solo 1 fila hacia adelante
                if abs(col_d - col_o) != 1 or fila_d != fila_o + 1:
                    if mostrar_errores:
                        print("Error: Peón solo captura 1 casilla diagonalmente")
                    return False
        
        return True

    def camino_despejado(self, fila_o, col_o, fila_d, col_d):
        """Comprueba las casillas entre origen y destino, sin incluirlas."""
        # Cada paso es -1, 0 o 1 para avanzar hacia el destino.
        paso_fila = (fila_d > fila_o) - (fila_d < fila_o)
        paso_col = (col_d > col_o) - (col_d < col_o)
        fila, col = fila_o + paso_fila, col_o + paso_col

        while (fila, col) != (fila_d, col_d):
            if self.tablero[fila][col] != ".":
                return False
            fila += paso_fila
            col += paso_col
        return True

    def validar_torre(self, fila_o, col_o, fila_d, col_d, pieza, mostrar_errores=True):
        """
        Valida movimiento de torre
        
        La torre se mueve en línea recta: horizontal (misma fila) o vertical (misma columna)
        Puede moverse cualquier número de casillas siempre que no haya piezas en el camino
        """
        # Torre se mueve en línea recta: misma fila O misma columna
        # Si fila_o == fila_d → movimiento horizontal
        # Si col_o == col_d → movimiento vertical
        if (fila_o == fila_d or col_o == col_d) and (fila_o, col_o) != (fila_d, col_d):
            if self.camino_despejado(fila_o, col_o, fila_d, col_d):
                return True
            if mostrar_errores:
                print("Error: Hay una pieza en el camino")
            return False
        else:
            if mostrar_errores:
                print("Error: Torre debe moverse en línea recta (horizontal o vertical)")
            return False

    def validar_caballo(self, fila_o, col_o, fila_d, col_d, pieza, mostrar_errores=True):
        """
        Valida movimiento de caballo
        
        El caballo se mueve en forma de 'L': 
        - 2 casillas en un sentido y 1 casilla perpendicular, O
        - 1 casilla en un sentido y 2 casillas perpendicular
        
        El caballo es la única pieza que puede saltar sobre otras
        """
        # Calcular la distancia de filas y columnas
        distancia_filas = abs(fila_d - fila_o)
        distancia_columnas = abs(col_d - col_o)
        
        # El movimiento válido del caballo es:
        # (2 filas y 1 columna) O (1 fila y 2 columnas)
        if (distancia_filas == 2 and distancia_columnas == 1) or \
           (distancia_filas == 1 and distancia_columnas == 2):
            return True
        else:
            if mostrar_errores:
                print("Error: Caballo debe moverse en forma de L (2+1 o 1+2)")
            return False

    def validar_alfil(self, fila_o, col_o, fila_d, col_d, pieza, mostrar_errores=True):
        """
        Valida movimiento de alfil
        
        El alfil se mueve en diagonal: se desplaza el mismo número de casillas en filas y columnas
        La condición es: |diferencia de filas| = |diferencia de columnas|
        """
        # Calcular la distancia de filas y columnas
        distancia_filas = abs(fila_d - fila_o)
        distancia_columnas = abs(col_d - col_o)
        
        # El movimiento es válido si:
        # 1. La distancia de filas es igual a la distancia de columnas (diagonal pura)
        # 2. Se mueve al menos 1 casilla (distancia_filas > 0)
        if distancia_filas == distancia_columnas and distancia_filas > 0:
            if self.camino_despejado(fila_o, col_o, fila_d, col_d):
                return True
            if mostrar_errores:
                print("Error: Hay una pieza en el camino")
            return False
        else:
            if mostrar_errores:
                print("Error: Alfil debe moverse en diagonal")
            return False

    def validar_reina(self, fila_o, col_o, fila_d, col_d, pieza, mostrar_errores=True):
        """
        Valida movimiento de reina
        
        La reina es la pieza más poderosa: combina los movimientos de torre y alfil
        - Puede moverse como torre: línea recta (horizontal o vertical)
        - Puede moverse como alfil: en diagonal
        """
        distancia_filas = abs(fila_d - fila_o)
        distancia_columnas = abs(col_d - col_o)
        
        # La reina puede avanzar en línea recta o diagonal, sin saltar piezas.
        if (distancia_filas or distancia_columnas) and (
            fila_o == fila_d or col_o == col_d or distancia_filas == distancia_columnas
        ):
            if self.camino_despejado(fila_o, col_o, fila_d, col_d):
                return True
            if mostrar_errores:
                print("Error: Hay una pieza en el camino")
            return False
        else:
            if mostrar_errores:
                print("Error: Reina debe moverse en línea recta o diagonal")
            return False

    def _es_enroque(self, fila_o, col_o, fila_d, col_d):
        pieza = self.tablero[fila_o][col_o]
        return pieza in ('K', 'k') and fila_o == fila_d and abs(col_d - col_o) == 2

    def _validar_enroque(self, fila_o, col_o, fila_d, col_d, pieza):
        """Comprueba derechos, camino y seguridad del rey en el enroque."""
        color = 'blanco' if pieza == 'K' else 'negro'
        fila_inicial = 7 if color == 'blanco' else 0
        lado = 'h' if col_d > col_o else 'a'
        col_torre = 7 if lado == 'h' else 0
        torre = 'T' if color == 'blanco' else 't'

        if (fila_o, col_o, fila_d) != (fila_inicial, 4, fila_inicial):
            return False
        if not self.derechos_enroque[color]['rey'] or not self.derechos_enroque[color][lado]:
            return False
        if self.tablero[fila_inicial][col_torre] != torre:
            return False
        if not self.camino_despejado(fila_o, col_o, fila_inicial, col_torre):
            return False
        if self.esta_bajo_amenaza(fila_o, col_o, color):
            return False

        # La casilla intermedia se revisa con el rey fuera de su posición inicial.
        col_intermedia = (col_o + col_d) // 2
        if self._movimiento_deja_rey_en_jaque(fila_o, col_o, fila_o, col_intermedia, color):
            return False
        return not self._movimiento_deja_rey_en_jaque(fila_o, col_o, fila_d, col_d, color)

    def validar_rey(self, fila_o, col_o, fila_d, col_d, pieza, mostrar_errores=True):
        """
        Valida movimiento de rey
        
        El rey es la pieza más importante en el ajedrez
        Se mueve máximo 1 casilla en cualquier dirección (horizontal, vertical o diagonal)
        """
        distancia_filas = abs(fila_d - fila_o)
        distancia_columnas = abs(col_d - col_o)

        if self._es_enroque(fila_o, col_o, fila_d, col_d):
            if self._validar_enroque(fila_o, col_o, fila_d, col_d, pieza):
                return True
            if mostrar_errores:
                print("Error: No se puede realizar el enroque")
            return False

        # El rey se mueve máximo 1 casilla en cualquier dirección
        # Condiciones:
        # - distancia_filas <= 1: se mueve máximo 1 fila
        # - distancia_columnas <= 1: se mueve máximo 1 columna
        # - (distancia_filas + distancia_columnas) > 0: se debe mover al menos a 1 casilla
        if distancia_filas <= 1 and distancia_columnas <= 1 and (distancia_filas + distancia_columnas) > 0:
            return True
        else:
            if mostrar_errores:
                print("Error: Rey debe moverse máximo 1 casilla")
            return False

    def es_pieza_contraria(self, origen, destino):
        """
        Verifica si la pieza en destino es del color opuesto (pieza enemiga)
        
        Se usa para saber si un movimiento es una captura válida
        Las piezas blancas se representan con mayúsculas (P, T, C, etc.)
        Las piezas negras se representan con minúsculas (p, t, c, etc.)
        """
        fila_o, col_o = self.convertir_coordenadas(origen)
        fila_d, col_d = self.convertir_coordenadas(destino)
        
        pieza_origen = self.tablero[fila_o][col_o]
        pieza_destino = self.tablero[fila_d][col_d]
        
        # Si destino está vacío (.), no hay pieza contraria
        if pieza_destino == ".":
            return False
        
        # Comparar si son de diferente color (mayúscula vs minúscula)
        # Blancas (mayúsculas) capturan negras (minúsculas) y vice versa
        if pieza_origen.isupper() and pieza_destino.islower():
            return True  # Pieza blanca captura pieza negra
        elif pieza_origen.islower() and pieza_destino.isupper():
            return True  # Pieza negra captura pieza blanca
        
        return False

    def es_pieza_propia(self, origen, destino):
        """
        Verifica si la pieza en destino es del mismo color (pieza amiga)
        
        Se usa para evitar que una pieza capture a su propia pieza
        No puedes atacar/capturar las piezas de tu propio equipo
        """
        fila_o, col_o = self.convertir_coordenadas(origen)
        fila_d, col_d = self.convertir_coordenadas(destino)
        
        pieza_origen = self.tablero[fila_o][col_o]
        pieza_destino = self.tablero[fila_d][col_d]
        
        # Si destino está vacío (.), no hay pieza propia
        if pieza_destino == ".":
            return False
        
        # Comparar si son del mismo color
        # Ambas mayúsculas = ambas blancas
        # Ambas minúsculas = ambas negras
        if pieza_origen.isupper() and pieza_destino.isupper():
            return True  # Ambas blancas
        elif pieza_origen.islower() and pieza_destino.islower():
            return True  # Ambas negras
        
        return False

    def obtener_posicion_rey(self, color):
        """
        Encuentra la posición del rey de un color específico
        
        Esta función es importante para detectar el jaque:
        Busca en todo el tablero el rey ('K' para blanco, 'k' para negro)
        y retorna su posición como [fila, columna]
        """
        # Determinar qué rey buscamos según el color
        rey = 'K' if color == 'blanco' else 'k'
        
        # Recorrer todas las casillas del tablero (filas y columnas)
        for fila in range(8):
            for col in range(8):
                # Si encontramos el rey, retornamos su posición
                if self.tablero[fila][col] == rey:
                    return fila, col
        
        return None  # Rey no encontrado (no debería ocurrir en un juego válido)

    def esta_bajo_amenaza(self, fila, col, color_defensor):
        """
        Verifica si una casilla está bajo amenaza de piezas enemigas
        
        Esta es la función clave para detectar el jaque.
        Recorre todas las piezas enemigas y verifica si alguna puede atacar esta casilla.
        
        Parámetros:
        - fila, col: la casilla que queremos verificar si está bajo amenaza
        - color_defensor: 'blanco' o 'negro' - el color de la pieza en esa casilla
        """
        # Recorrer todas las casillas del tablero
        for fila_atacante in range(8):
            for col_atacante in range(8):
                pieza_atacante = self.tablero[fila_atacante][col_atacante]
                
                # Ignorar casillas vacías
                if pieza_atacante == ".":
                    continue
                
                # Verificar si la pieza atacante es del color enemigo
                pieza_es_blanca = pieza_atacante.isupper()  # Mayúscula = blanca
                defensor_es_blanco = color_defensor == 'blanco'
                
                # Si es del mismo color que el defensor, ignorar (no es enemigo)
                if pieza_es_blanca == defensor_es_blanco:
                    continue

                # El peón amenaza en diagonal, incluso si la casilla está vacía.
                if pieza_atacante.upper() == 'P':
                    direccion = -1 if pieza_es_blanca else 1
                    if fila == fila_atacante + direccion and abs(col - col_atacante) == 1:
                        return True
                    continue

                # El enroque es un movimiento especial, no un ataque del rey.
                if pieza_atacante.upper() == 'K':
                    distancia_filas = abs(fila - fila_atacante)
                    distancia_columnas = abs(col - col_atacante)
                    if max(distancia_filas, distancia_columnas) == 1:
                        return True
                    continue
                
                # Convertir posiciones de índices a notación de ajedrez para validar el movimiento
                # Por ejemplo: fila=0, col=0 → 'a8'
                col_letra = chr(ord('A') + col_atacante)
                fila_num = 8 - fila_atacante
                origen = f"{col_letra}{fila_num}"
                
                # Crear la notación de destino (la casilla que queremos verificar)
                col_letra_dest = chr(ord('A') + col)
                fila_num_dest = 8 - fila
                destino = f"{col_letra_dest}{fila_num_dest}"
                
                # La validación comprueba el movimiento sin modificar el tablero.
                if self.validar_movimiento(origen, destino, mostrar_errores=False):
                    return True
        
        # Si ninguna pieza enemiga puede atacar, la casilla está segura
        return False

    def detectar_jaque(self, color):
        """
        Detecta si el rey de un color específico está en jaque
        
        JAQUE: Significa que el rey está bajo amenaza (atacado por una pieza enemiga)
        
        El proceso es:
        1. Encuentra la posición del rey
        2. Verifica si esa posición está bajo amenaza
        3. Retorna True si está en jaque, False si está seguro
        """
        # Obtenemos la posición actual del rey (blanco o negro)
        rey_pos = self.obtener_posicion_rey(color)
        
        # Si no encontramos el rey, retornamos False
        if rey_pos is None:
            return False
        
        # Desempaquetamos la posición en fila y columna
        fila_rey, col_rey = rey_pos
        
        # Verificamos si la casilla del rey está bajo amenaza
        return self.esta_bajo_amenaza(fila_rey, col_rey, color)

    def _movimiento_deja_rey_en_jaque(self, fila_o, col_o, fila_d, col_d, color):
        """Prueba un movimiento y restaura el tablero antes de devolver el resultado."""
        pieza = self.tablero[fila_o][col_o]
        pieza_destino = self.tablero[fila_d][col_d]
        captura_al_paso = self._es_captura_al_paso(fila_o, col_o, fila_d, col_d)
        peon_capturado = self.tablero[fila_o][col_d]
        enroque = self._es_enroque(fila_o, col_o, fila_d, col_d)
        col_torre = 7 if col_d > col_o else 0
        col_torre_destino = (col_o + col_d) // 2
        torre = self.tablero[fila_o][col_torre]
        casilla_torre_destino = self.tablero[fila_o][col_torre_destino]
        self.tablero[fila_d][col_d] = pieza
        self.tablero[fila_o][col_o] = "."
        if captura_al_paso:
            self.tablero[fila_o][col_d] = "."
        if enroque:
            self.tablero[fila_o][col_torre_destino] = torre
            self.tablero[fila_o][col_torre] = "."
        try:
            return self.detectar_jaque(color)
        finally:
            self.tablero[fila_o][col_o] = pieza
            self.tablero[fila_d][col_d] = pieza_destino
            if captura_al_paso:
                self.tablero[fila_o][col_d] = peon_capturado
            if enroque:
                self.tablero[fila_o][col_torre] = torre
                self.tablero[fila_o][col_torre_destino] = casilla_torre_destino

    def _validar_color_y_rey(self, color):
        if color not in ('blanco', 'negro'):
            raise ValueError("El color debe ser 'blanco' o 'negro'")
        if self.obtener_posicion_rey(color) is None:
            raise ValueError(f"No se encontró el rey {color}")

    def _tiene_movimientos_legales(self, color):
        """Busca una jugada que no deje al rey en jaque, sin modificar la partida."""
        # Revisamos todas las piezas, no solo el rey.
        for fila_o in range(8):
            for col_o in range(8):
                pieza = self.tablero[fila_o][col_o]
                if pieza == "." or pieza.isupper() != (color == 'blanco'):
                    continue
                origen = f"{chr(ord('A') + col_o)}{8 - fila_o}"

                for fila_d in range(8):
                    for col_d in range(8):
                        destino = f"{chr(ord('A') + col_d)}{8 - fila_d}"
                        pieza_destino = self.tablero[fila_d][col_d]
                        if self.es_pieza_propia(origen, destino) or pieza_destino.upper() == 'K':
                            continue
                        if not self.validar_movimiento(origen, destino, mostrar_errores=False):
                            continue
                        if not self._movimiento_deja_rey_en_jaque(
                            fila_o, col_o, fila_d, col_d, color
                        ):
                            return True
        return False

    def detectar_jaque_mate(self, color):
        """Comprueba si un rey en jaque carece de movimientos para salvarse."""
        self._validar_color_y_rey(color)
        return self.detectar_jaque(color) and not self._tiene_movimientos_legales(color)

    def detectar_ahogado(self, color):
        """Comprueba si el jugador no está en jaque y no tiene jugadas legales."""
        self._validar_color_y_rey(color)
        return not self.detectar_jaque(color) and not self._tiene_movimientos_legales(color)

    def mover_pieza(self, origen, destino, promocion=None):
        """
        Mueve una pieza de origen a destino

        Al coronar, promocion puede ser Q, T, A o C; si se omite, se usa Q.

        Esta es la función principal para hacer movimientos en el tablero.
        Realiza varias validaciones:
        1. Verifica que haya una pieza en origen
        2. Comprueba que la pieza corresponde al turno actual
        3. Verifica que no intente capturar una pieza propia
        4. Valida el movimiento según las reglas del ajedrez
        5. Comprueba que el movimiento no deje al rey propio en jaque
        6. Realiza el movimiento, cambia el turno y comprueba jaque, mate o ahogado
        """
        if self.partida_terminada:
            print("Error: La partida ya terminó")
            return False

        # Convertir coordenadas y comunicar al jugador si están fuera del tablero.
        try:
            fila_o, col_o = self.convertir_coordenadas(origen)
            fila_d, col_d = self.convertir_coordenadas(destino)
        except ValueError as error:
            print(f"Error: {error}")
            return False

        # Verificar que haya una pieza en origen
        if self.tablero[fila_o][col_o] == ".":
            print(f"Error: No hay pieza en {origen}")
            return False
        
        # Obtener la pieza que se quiere mover
        pieza = self.tablero[fila_o][col_o]
        color = 'blanco' if pieza.isupper() else 'negro'

        if color != self.turno:
            print(f"Error: Es el turno del jugador {self.turno}")
            return False

        # Sin rey propio no podemos comprobar si el movimiento lo deja a salvo.
        if self.obtener_posicion_rey(color) is None:
            print(f"Error: No se encontró el rey {color}")
            return False

        color_rival = 'negro' if color == 'blanco' else 'blanco'
        if self.obtener_posicion_rey(color_rival) is None:
            print(f"Error: No se encontró el rey {color_rival}")
            return False
        
        # Verificar si intenta capturar una pieza propia (error)
        if self.es_pieza_propia(origen, destino):
            print(f"Error: No puedes capturar una pieza propia")
            return False

        if self.tablero[fila_d][col_d].upper() == 'K':
            print("Error: No se puede capturar al rey")
            return False
        
        # Validar el movimiento según las reglas del ajedrez
        # Esto llama a la función validar_movimiento que verifica si el movimiento es legal
        if not self.validar_movimiento(origen, destino):
            return False

        es_coronacion = (pieza == 'P' and fila_d == 0) or (pieza == 'p' and fila_d == 7)
        if promocion is not None:
            if not es_coronacion:
                print("Error: Solo puedes elegir una pieza al coronar un peón")
                return False
            if not isinstance(promocion, str) or promocion.upper() not in ('Q', 'T', 'A', 'C'):
                print("Error: La coronación debe ser Q, T, A o C")
                return False

        pieza_final = pieza
        if es_coronacion:
            # La elección usa las mismas letras que el tablero; su color depende del peón.
            eleccion = 'Q' if promocion is None else promocion.upper()
            pieza_final = eleccion if color == 'blanco' else eleccion.lower()
        
        # Probamos el movimiento sin modificar el tablero definitivamente.
        if self._movimiento_deja_rey_en_jaque(fila_o, col_o, fila_d, col_d, color):
            print("Error: El movimiento deja a tu rey en jaque")
            return False

        # Como el rey está a salvo, confirmamos el movimiento.
        captura_al_paso = self._es_captura_al_paso(fila_o, col_o, fila_d, col_d)
        enroque = self._es_enroque(fila_o, col_o, fila_d, col_d)
        if captura_al_paso:
            pieza_capturada = self.tablero[fila_o][col_d]
            self.tablero[fila_o][col_d] = "."
        else:
            pieza_capturada = self.tablero[fila_d][col_d]
        self.tablero[fila_d][col_d] = pieza_final
        self.tablero[fila_o][col_o] = "."
        if enroque:
            col_torre = 7 if col_d > col_o else 0
            col_torre_destino = (col_o + col_d) // 2
            self.tablero[fila_o][col_torre_destino] = self.tablero[fila_o][col_torre]
            self.tablero[fila_o][col_torre] = "."

        # Los derechos no vuelven aunque el rey o la torre regresen a su casilla.
        if pieza.upper() == 'K':
            self.derechos_enroque[color]['rey'] = False
            if enroque:
                self.derechos_enroque[color]['h' if col_d > col_o else 'a'] = False
        if pieza.upper() == 'T':
            fila_inicial = 7 if color == 'blanco' else 0
            if fila_o == fila_inicial and col_o in (0, 7):
                self.derechos_enroque[color]['a' if col_o == 0 else 'h'] = False
        if pieza_capturada in ('T', 't'):
            color_capturado = 'blanco' if pieza_capturada == 'T' else 'negro'
            fila_inicial = 7 if color_capturado == 'blanco' else 0
            if fila_d == fila_inicial and col_d in (0, 7):
                self.derechos_enroque[color_capturado]['a' if col_d == 0 else 'h'] = False
        # La oportunidad solo dura hasta el siguiente movimiento válido.
        if pieza.upper() == 'P' and abs(fila_d - fila_o) == 2:
            self.casilla_al_paso = ((fila_o + fila_d) // 2, col_o)
        else:
            self.casilla_al_paso = None
        # Solo después de un movimiento válido juega el otro color.
        self.turno = 'negro' if color == 'blanco' else 'blanco'
        
        # Si se capturó una pieza, mostrarlo
        if pieza_capturada != ".":
            casilla_capturada = f"{chr(ord('a') + col_d)}{8 - fila_o}" if captura_al_paso else destino
            print(f"✓ ¡Pieza capturada! {pieza_capturada} en {casilla_capturada}")
        if enroque:
            print("✓ ¡Enroque realizado!")
        if es_coronacion:
            print(f"✓ ¡Peón coronado! {pieza} → {pieza_final}")
        
        # El siguiente turno pertenece al rey que podría estar amenazado.
        if self.detectar_jaque(self.turno):
            if self.detectar_jaque_mate(self.turno):
                self.partida_terminada = True
                print(f"⚠️  ¡JAQUE MATE! Gana el jugador {color}")
            else:
                print(f"⚠️  ¡JAQUE! Rey {self.turno} bajo amenaza")
        elif self.detectar_ahogado(self.turno):
            self.partida_terminada = True
            print("🤝 ¡TABLAS POR AHOGADO!")
        
        return True

def jugar():
    """Permite que dos personas jueguen por turnos en la terminal."""
    tablero = Tablero()
    print("Ajedrez: introduce origen y destino, o escribe 'salir'.")

    try:
        while not tablero.partida_terminada:
            print(f"\nTurno: {tablero.turno}")
            tablero.mostrar()
            origen = input("Origen (por ejemplo, e2): ").strip()
            if origen.lower() == "salir":
                print("Partida finalizada por el usuario.")
                return
            destino = input("Destino (por ejemplo, e4): ").strip()
            if destino.lower() == "salir":
                print("Partida finalizada por el usuario.")
                return

            try:
                fila_o, col_o = tablero.convertir_coordenadas(origen)
                fila_d, col_d = tablero.convertir_coordenadas(destino)
            except ValueError as error:
                print(f"Error: {error}")
                continue

            pieza = tablero.tablero[fila_o][col_o]
            peon_del_turno = 'P' if tablero.turno == 'blanco' else 'p'
            ultima_fila = 0 if tablero.turno == 'blanco' else 7
            promocion = None
            if (
                pieza == peon_del_turno
                and fila_d == ultima_fila
                and not tablero.es_pieza_propia(origen, destino)
                and tablero.tablero[fila_d][col_d].upper() != 'K'
                and tablero.validar_movimiento(origen, destino, mostrar_errores=False)
            ):
                while True:
                    eleccion = input("Coronar en Q, T, A o C [Q]: ").strip().upper()
                    if eleccion == "SALIR":
                        print("Partida finalizada por el usuario.")
                        return
                    if not eleccion:
                        break
                    if eleccion in ('Q', 'T', 'A', 'C'):
                        promocion = eleccion
                        break
                    print("Error: Elige Q, T, A o C.")

            tablero.mover_pieza(origen, destino, promocion)

        # La última posición también se muestra cuando la partida termina.
        tablero.mostrar()
    except (EOFError, KeyboardInterrupt):
        print("\nPartida interrumpida.")


def ejecutar_demostraciones():
    """Ejecuta los ejemplos preparados de jaque y jaque mate."""
    tablero = Tablero()
    print("Ejemplo: captura y jaque con la reina")
    tablero.mostrar()

    # Abrimos el camino de la reina y preparamos una captura en f7.
    for origen, destino in [("e2", "e4"), ("e7", "e5"), ("d1", "h5"),
                            ("b8", "c6"), ("h5", "f7")]:
        print(f"\nTurno {tablero.turno}: {origen} → {destino}")
        if not tablero.mover_pieza(origen, destino):
            print("No se pudo completar el ejemplo.")
            break
        tablero.mostrar()
    # Una partida independiente muestra el jaque mate del loco.
    tablero = Tablero()
    print("\nEjemplo: jaque mate del loco")
    tablero.mostrar()
    for origen, destino in [("f2", "f3"), ("e7", "e5"), ("g2", "g4"), ("d8", "h4")]:
        print(f"\nTurno {tablero.turno}: {origen} → {destino}")
        if not tablero.mover_pieza(origen, destino):
            print("No se pudo completar el ejemplo.")
            break
        tablero.mostrar()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Juego de ajedrez en la terminal")
    parser.add_argument("--demo", action="store_true", help="mostrar ejemplos preparados")
    argumentos = parser.parse_args()
    if argumentos.demo:
        ejecutar_demostraciones()
    else:
        jugar()