# Documentación del Tablero de Ajedrez - Interfaz interactiva

## Cómo jugar

Desde la raíz del proyecto, ejecuta:

```bash
python3 reto-06/chessboard.py
```

Juegan dos personas en la misma terminal. El programa muestra el tablero y el
color al que le toca; introduce primero la casilla de origen y después la de
destino, por ejemplo `e2` y `e4`. Las coordenadas admiten mayúsculas o
minúsculas, de `a1` a `h8`. Si una jugada no es válida, se explica el error y
se conserva el turno. Escribe `salir` en cualquiera de las preguntas para
terminar; también puedes interrumpir con Ctrl+C.

Al llegar un peón al otro extremo, elige `Q` (reina), `T` (torre), `A` (alfil)
o `C` (caballo). Pulsar Enter elige reina. La partida termina automáticamente
si hay jaque mate o tablas por ahogado y se muestra la posición final.

Los ejemplos originales se pueden ejecutar por separado:

```bash
python3 reto-06/chessboard.py --demo
```

## 📋 Índice
1. [Estructura General](#estructura-general)
2. [Funciones de Validación de Movimientos](#funciones-de-validación-de-movimientos)
3. [Funciones de Detección de Jaque](#funciones-de-detección-de-jaque)
4. [Función Principal: mover_pieza](#función-principal-mover_pieza)
5. [Flujo de Ejecución](#flujo-de-ejecución)

---

## Estructura General

### Clase `Tablero`
La clase principal que representa el tablero de ajedrez y todas sus funcionalidades.

#### Atributos:
- `self.tablero`: Matriz 8x8 que contiene todas las piezas
- `self.filas`: Número de filas (8)
- `self.columnas`: Número de columnas (8)
- `self.turno`: Color al que le corresponde jugar (`"blanco"` o `"negro"`)
- `self.partida_terminada`: Indica si la partida terminó por jaque mate o ahogado
- `self.casilla_al_paso`: Casilla que acaba de atravesar un peón al avanzar dos
  posiciones, o `None` si no existe esa oportunidad
- `self.derechos_enroque`: Registra si cada rey y sus torres originales
  conservan el derecho a enrocar

#### Inicialización:
```python
def __init__(self):
    self.tablero = [["." for _ in range(8)] for _ in range(8)]  # Crear tablero vacío
    self.turno = "blanco"  # Las blancas juegan primero
    self.partida_terminada = False
    self.casilla_al_paso = None
    self.inicializar_piezas()  # Colocar todas las piezas en posición inicial
```

---

## Funciones de Validación de Movimientos

### 1. `convertir_coordenadas(coordenada)`
**Propósito**: Convertir notación de ajedrez (como "e2") a índices de matriz.
Rechaza con `ValueError` las coordenadas que no tienen exactamente una letra
de `A` a `H` y un número de `1` a `8`. `mover_pieza` muestra el error y
devuelve `False` sin cambiar el tablero ni el turno.

**Ejemplo**:
- Entrada: "e2"
- Salida: (6, 4) → fila 6, columna 4

**Lógica**:
```
Columnas: A=0, B=1, C=2, D=3, E=4, F=5, G=6, H=7
Filas: 1→7, 2→6, 3→5, 4→4, 5→3, 6→2, 7→1, 8→0
(Porque fila_índice = 8 - número_fila)
```

---

### 2. `validar_movimiento(origen, destino)`
**Propósito**: Router central que valida movimientos según el tipo de pieza.

**Flujo**:
1. Convierte las coordenadas
2. Obtiene la pieza en origen
3. Llama a la función específica según el tipo de pieza

Al comprobar amenazas se usa `mostrar_errores=False`: probar si una pieza
puede atacar una casilla no es un movimiento real del jugador.

---

### 3. `validar_peon(fila_o, col_o, fila_d, col_d, pieza)`
**Reglas**:
- **Peón Blanco (P)**:
  - Movimiento normal: 1 o 2 casillas hacia adelante (desde fila inicial)
  - Captura: diagonal, 1 casilla
  
- **Peón Negro (p)**:
  - Movimiento normal: 1 o 2 casillas hacia adelante (desde fila inicial)
  - Captura: diagonal, 1 casilla

**Diferencia de dirección**:
- Blanco: decrece fila (fila_o - 1, fila_o - 2)
- Negro: incrementa fila (fila_o + 1, fila_o + 2)

Si avanza dos casillas, la casilla intermedia también debe estar vacía.

**Captura al paso**: si un peón rival avanza dos casillas y termina junto al
nuestro, podemos capturarlo en el turno inmediatamente siguiente. Por ejemplo:

1. Un peón blanco está en `e5`.
2. El peón negro avanza de `d7` a `d5`.
3. El blanco puede ir de `e5` a `d6`, la casilla que atravesó el negro.
4. Se retira el peón negro de `d5`, aunque el blanco termina en `d6`.

La oportunidad desaparece si se hace otra jugada válida. Un intento inválido no
la elimina porque el turno todavía no ha cambiado.

**Coronación**: cuando un peón blanco llega a la fila 8 o uno negro a la fila 1,
se convierte en reina (`Q`), torre (`T`), alfil (`A`) o caballo (`C`). Puede
llegar avanzando o capturando. La nueva pieza conserva el color del peón.

Por defecto se elige reina. Para elegir otra pieza, pasa su letra a
`mover_pieza`, por ejemplo `tablero.mover_pieza("b7", "b8", "C")` para
coronar un caballo blanco. También se aceptan letras minúsculas; el color se
determina por el peón, no por la letra elegida.

---

### 4. `validar_torre(fila_o, col_o, fila_d, col_d, pieza)`
**Regla**: Se mueve en línea recta (horizontal o vertical)

**Validación**:
```
fila_o == fila_d  → Movimiento horizontal (misma fila)
O
col_o == col_d    → Movimiento vertical (misma columna)
```

Después se comprueba que las casillas intermedias estén vacías.

---

### 5. `validar_caballo(fila_o, col_o, fila_d, col_d, pieza)`
**Regla**: Se mueve en forma de L (2+1 o 1+2)

**Validación**:
```
(2 filas y 1 columna) O (1 fila y 2 columnas)
```

**Particularidad**: Es la única pieza que puede saltar sobre otras.

---

### 6. `validar_alfil(fila_o, col_o, fila_d, col_d, pieza)`
**Regla**: Se mueve en diagonal puro

**Validación**:
```
|fila_destino - fila_origen| == |col_destino - col_origen|
Y
distancia > 0
```

También se comprueba que no haya piezas en el camino.

---

### 7. `validar_reina(fila_o, col_o, fila_d, col_d, pieza)`
**Regla**: Combina movimientos de Torre + Alfil

**Validación**:
```
Puede moverse como Torre: fila_o == fila_d OR col_o == col_d
O
Puede moverse como Alfil: distancia_filas == distancia_columnas
```

La reina tampoco puede atravesar otras piezas.

---

### 8. `validar_rey(fila_o, col_o, fila_d, col_d, pieza)`
**Regla**: Normalmente se mueve máximo 1 casilla en cualquier dirección.

**Validación**:
```
distancia_filas <= 1 AND
distancia_columnas <= 1 AND
(distancia_filas + distancia_columnas) > 0
```

La última condición asegura que se mueva al menos a 1 casilla (no puede quedarse quieto).

**Enroque**: es la excepción en la que el rey se mueve dos casillas y una torre
se coloca a su lado. Se solicita moviendo el rey:

| Color | Corto | Largo |
|-------|-------|-------|
| Blanco | `e1` → `g1` (torre `h1` → `f1`) | `e1` → `c1` (torre `a1` → `d1`) |
| Negro | `e8` → `g8` (torre `h8` → `f8`) | `e8` → `c8` (torre `a8` → `d8`) |

Para hacerlo, el rey y la torre elegida no pueden haberse movido antes; tampoco
puede haberse capturado esa torre. Las casillas entre ambos deben estar vacías.
El rey no puede estar en jaque ni atravesar o terminar en una casilla atacada.
La torre sí puede estar atacada; en el enroque largo, `b1` o `b8` debe estar
libre, pero puede estar atacada porque el rey no la atraviesa.

El programa comprueba estas condiciones con `_validar_enroque` y recuerda los
derechos con `derechos_enroque`: volver a la casilla original no los recupera.

---

## Funciones de Detección de Jaque

### 1. `obtener_posicion_rey(color)`
**Propósito**: Encontrar la posición del rey en el tablero

**Parámetro**:
- `color`: 'blanco' (busca 'K') o 'negro' (busca 'k')

**Retorno**:
- Tupla: (fila, columna) del rey
- None si no se encuentra (no debería ocurrir)

**Proceso**:
1. Recorre cada casilla del tablero
2. Si encuentra el rey, retorna su posición
3. Si no lo encuentra, retorna None

---

### 2. `esta_bajo_amenaza(fila, col, color_defensor)`
**Propósito**: Verificar si una casilla está bajo amenaza de piezas enemigas

**Parámetros**:
- `fila, col`: Casilla a verificar
- `color_defensor`: Color de la pieza que defiende (blanco o negro)

**Proceso**:
1. Recorre todas las casillas del tablero
2. Para cada pieza enemiga encontrada:
   - Convierte posiciones a notación de ajedrez
   - Comprueba el movimiento usando `validar_movimiento()`, sin mover la pieza
   - Para los peones comprueba el ataque diagonal incluso si la casilla está vacía
   - Si el movimiento es válido, la casilla está bajo amenaza
3. Retorna True si está bajo amenaza, False si está segura

Las validaciones de torre, alfil y reina comprueban los obstáculos.

---

### 3. `detectar_jaque(color)`
**Propósito**: Detectar si el rey de un color está en jaque

**Jaque**: Significa que el rey está bajo amenaza (atacado por una pieza enemiga)

**Proceso**:
1. Obtiene la posición del rey
2. Verifica si esa posición está bajo amenaza
3. Retorna True si hay jaque, False si no

**Ejemplo**:
```python
if tablero.detectar_jaque('negro'):
    print("⚠️ ¡JAQUE! Rey negro bajo amenaza")
```

### 4. `detectar_jaque_mate(color)`

Primero comprueba si el rey está en jaque. Si no lo está, no hay jaque
mate, aunque el jugador no tenga movimientos (eso sería ahogado).

Si está en jaque, prueba los movimientos de **todas** las piezas de ese color.
Si encuentra uno que proteja al rey, devuelve `False`. Si no encuentra ninguno,
devuelve `True`. Las pruebas son temporales: no modifican el tablero ni el turno.
Un color inválido o un rey ausente producen un `ValueError`.

La búsqueda incluye la captura al paso y los movimientos que llevan a
coronación.

### 5. `detectar_ahogado(color)`

Hay **ahogado** cuando al jugador que debe mover no le queda ningún movimiento
legal y su rey **no** está en jaque. La partida termina en tablas: no gana
ningún jugador.

Por ejemplo, con rey negro en `a8`, reina blanca en `c7` y rey blanco en `c6`,
el rey negro no está amenazado, pero sus casillas de salida sí lo están. Si
las negras no tienen otra pieza que puedan mover, es ahogado.

Este método comprueba que exista el rey, verifica que no esté en jaque y busca
movimientos legales de todas sus piezas. Al igual que `detectar_jaque_mate`,
utiliza `_tiene_movimientos_legales` y no modifica el tablero ni el turno.
Una captura al paso disponible también cuenta como movimiento legal.

---

## Función Principal: mover_pieza

### `mover_pieza(origen, destino, promocion=None)`
**Propósito**: Realizar un movimiento y actualizar el estado del juego

**Parámetros**:
- `origen`: Coordenadas en notación de ajedrez (ej: "e2")
- `destino`: Coordenadas en notación de ajedrez (ej: "e4")
- `promocion`: Opcional; `Q`, `T`, `A` o `C` al coronar. Si se omite, se usa
  `Q`. Una elección inválida, o indicada en una jugada sin coronación, se rechaza.

**Proceso paso a paso**:

Antes de empezar, se rechaza el movimiento si `partida_terminada` es `True`.

1. **Convertir coordenadas**:
   ```python
   fila_o, col_o = self.convertir_coordenadas(origen)
   fila_d, col_d = self.convertir_coordenadas(destino)
   ```

2. **Verificar que hay una pieza en origen**:
   ```python
   if self.tablero[fila_o][col_o] == ".":
       print("Error: No hay pieza en origen")
       return False
   ```

3. **Comprobar el turno**:
   ```python
   color = 'blanco' if pieza.isupper() else 'negro'
   if color != self.turno:
       print(f"Error: Es el turno del jugador {self.turno}")
       return False
   ```
   Si se intenta mover una pieza del otro color, el tablero y el turno no cambian.

4. **Verificar que no capture pieza propia**:
   ```python
   if self.es_pieza_propia(origen, destino):
       print("Error: No puedes capturar una pieza propia")
       return False
   ```

5. **Comprobar los reyes y el destino**: si falta alguno de los reyes, no se
   puede evaluar la partida. Tampoco se permite capturar al rey contrario.

6. **Validar el movimiento según las reglas**:
   ```python
   if not self.validar_movimiento(origen, destino):
       return False
   ```
   Si el peón va a coronar, también se valida la pieza elegida antes de moverlo.

7. **Probar el movimiento y revisar el rey propio**:
   ```python
   if self._movimiento_deja_rey_en_jaque(fila_o, col_o, fila_d, col_d, color):
       print("Error: El movimiento deja a tu rey en jaque")
       return False
   ```

   El método temporal guarda las casillas afectadas, prueba el movimiento y
   comprueba el jaque. En una captura al paso, también retira temporalmente el
   peón situado al lado. Después restaura todo, incluso si ocurre un error.
   En el enroque también mueve y restaura temporalmente la torre. Si el rey
   queda en jaque, se devuelve `False`.

8. **Confirmar el movimiento y cambiar el turno**:
   ```python
   self.tablero[fila_d][col_d] = pieza_final
   self.tablero[fila_o][col_o] = "."
   self.turno = 'negro' if color == 'blanco' else 'blanco'
   ```
   El turno cambia solo después de una jugada válida, también si hubo captura.
   En la captura al paso también se retira el peón de la casilla contigua.
   En el enroque se mueve también la torre y se actualizan los derechos del rey
   y la torre correspondiente. Una torre original capturada pierde su derecho.
   `pieza_final` es la pieza elegida si hay coronación; en otro caso es la pieza
   que se movió. Después se comprueba si esa pieza da jaque o jaque mate.
   Se actualiza `casilla_al_paso` con la casilla intermedia de un avance de dos
   posiciones, o con `None` para cualquier otra jugada válida.

9. **Mostrar captura si ocurrió**:
   ```python
   if pieza_capturada != ".":
       print(f"✓ ¡Pieza capturada! {pieza_capturada}")
   ```

10. **Detectar jaque, jaque mate o ahogado después del movimiento**:
   ```python
   if self.detectar_jaque(self.turno):
       if self.detectar_jaque_mate(self.turno):
           self.partida_terminada = True
           print(f"⚠️  ¡JAQUE MATE! Gana el jugador {color}")
       else:
           print(f"⚠️  ¡JAQUE! Rey {self.turno} bajo amenaza")
   elif self.detectar_ahogado(self.turno):
       self.partida_terminada = True
       print("🤝 ¡TABLAS POR AHOGADO!")
   ```

**Retorno**:
- True si el movimiento fue exitoso
- False si hay algún error

---

## Flujo de Ejecución

### Ejemplo: Torre blanca de a1 a a7

```
1. Llamar: tablero.mover_pieza("a1", "a7") en el tablero inicial.
2. Las coordenadas se convierten en (7, 0) y (1, 0).
3. La torre se mueve en línea recta, pero hay un peón en a2.
4. camino_despejado encuentra el peón y devuelve False.
5. Se muestra un error y el tablero no cambia.
```

---

## Representación de Piezas

| Pieza | Blanca | Negra | Significado |
|-------|--------|-------|-------------|
| Peón | P | p | Pawn |
| Torre | T | t | Torre (Rook) |
| Caballo | C | c | Caballo (Knight) |
| Alfil | A | a | Alfil (Bishop) |
| Reina | Q | q | Reina (Queen) |
| Rey | K | k | Rey (King) |
| Vacío | . | . | Casilla vacía |

---

## Notas Importantes

✅ **Mayúsculas = Piezas Blancas**
✅ **Minúsculas = Piezas Negras**
✅ **Punto (.) = Casilla Vacía**

✅ **Sistema de Coordenadas**:
- Columnas: A(0) → H(7)
- Filas: 8(0) → 1(7)

✅ **Jaque**: El rey está siendo atacado por una pieza enemiga
✅ **Interfaz**: Dos personas juegan desde la terminal

---

## Resumen del Código

Este sistema implementa una versión inicial de un tablero de ajedrez con:
- ✓ Validación de movimientos para 6 tipos de piezas
- ✓ Detección de jaque automática
- ✓ Detección inicial de jaque mate
- ✓ Tablas por ahogado
- ✓ Captura de piezas
- ✓ Coronación de peones
- ✓ Enroque corto y largo
- ✓ Turnos alternados entre blancas y negras
- ✓ Visualización del tablero
- ✓ Interfaz interactiva en la terminal
- ✓ Mensajes de error descriptivos

Se rechazan los movimientos que dejan al rey propio en jaque. Todavía no se
implementan otras tablas como las de repetición, la regla de los 50 movimientos
o las de material insuficiente.
