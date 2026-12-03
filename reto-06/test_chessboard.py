import contextlib
import io
import unittest

from chessboard import Tablero


class PruebasDeCaminosYJaque(unittest.TestCase):
    def setUp(self):
        self.tablero = Tablero()
        self.salida = contextlib.redirect_stdout(io.StringIO())
        self.salida.__enter__()
        self.addCleanup(self.salida.__exit__, None, None, None)

    def colocar(self, coordenada, pieza):
        fila, columna = self.tablero.convertir_coordenadas(coordenada)
        self.tablero.tablero[fila][columna] = pieza

    def tablero_vacio(self):
        self.tablero.tablero = [["." for _ in range(8)] for _ in range(8)]

    def test_torre_bloqueada_en_posicion_inicial(self):
        self.assertFalse(self.tablero.mover_pieza("a1", "a7"))
        self.assertEqual(self.tablero.tablero[7][0], "T")
        self.assertEqual(self.tablero.tablero[1][0], "p")

    def test_piezas_deslizantes_bloqueadas_y_captura_con_camino_libre(self):
        for pieza, origen, destino, obstaculo in [
            ("T", "a1", "a7", "a4"),
            ("A", "h8", "b2", "e5"),
            ("Q", "h1", "h7", "h4"),
            ("Q", "a1", "g7", "d4"),
        ]:
            with self.subTest(pieza=pieza, origen=origen, destino=destino):
                self.tablero_vacio()
                self.colocar(origen, pieza)
                self.colocar(destino, "p")
                self.colocar(obstaculo, "p")
                self.assertFalse(self.tablero.mover_pieza(origen, destino))
                self.colocar(obstaculo, ".")
                self.assertTrue(self.tablero.mover_pieza(origen, destino))
                fila, columna = self.tablero.convertir_coordenadas(destino)
                self.assertEqual(self.tablero.tablero[fila][columna], pieza)

    def test_peones_no_saltan_y_caballo_si(self):
        for origen, destino, obstaculo in [("e2", "e4", "e3"), ("e7", "e5", "e6")]:
            with self.subTest(origen=origen):
                self.tablero = Tablero()
                self.colocar(obstaculo, "C")
                self.assertFalse(self.tablero.mover_pieza(origen, destino))
                self.colocar(obstaculo, ".")
                self.assertTrue(self.tablero.mover_pieza(origen, destino))
        self.tablero = Tablero()
        self.assertTrue(self.tablero.mover_pieza("b1", "c3"))

    def test_jaque_con_camino_libre_y_bloqueado(self):
        self.tablero_vacio()
        self.colocar("e8", "k")
        self.colocar("e1", "T")
        self.assertTrue(self.tablero.detectar_jaque("negro"))
        self.colocar("e7", "p")
        self.assertFalse(self.tablero.detectar_jaque("negro"))
        self.colocar("e7", ".")
        self.assertTrue(self.tablero.detectar_jaque("negro"))

    def test_solo_muestra_errores_de_movimientos_reales(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.tablero.detectar_jaque("negro")
            self.assertEqual(salida.getvalue(), "")
            self.assertFalse(self.tablero.mover_pieza("a1", "a7"))
        self.assertIn("Error: Hay una pieza en el camino", salida.getvalue())

    def test_amenaza_de_peon_en_casilla_vacia(self):
        self.tablero_vacio()
        self.colocar("e4", "P")
        self.assertTrue(self.tablero.esta_bajo_amenaza(3, 3, "negro"))  # d5
        self.assertFalse(self.tablero.esta_bajo_amenaza(3, 4, "negro"))  # e5
        self.colocar("e4", ".")
        self.colocar("e5", "p")
        self.assertTrue(self.tablero.esta_bajo_amenaza(4, 3, "blanco"))  # d4
        self.assertFalse(self.tablero.esta_bajo_amenaza(4, 4, "blanco"))  # e4


if __name__ == "__main__":
    unittest.main()
