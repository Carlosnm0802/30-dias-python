import contextlib
import io
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import chessboard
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
                self.tablero = Tablero()
                self.tablero_vacio()
                self.colocar("b1", "K")
                self.colocar("b8", "k")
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
                self.tablero.turno = "negro" if origen == "e7" else "blanco"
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

    def test_no_puede_exponer_al_rey_al_capturar(self):
        for piezas, origen, destino in [
            ({"e1": "K", "a8": "k", "e8": "t", "e2": "T", "d2": "c"}, "e2", "d2"),
            ({"e8": "k", "a1": "K", "e1": "T", "e7": "t", "d7": "C"}, "e7", "d7"),
        ]:
            with self.subTest(origen=origen):
                self.tablero_vacio()
                self.tablero.turno = "negro" if origen == "e7" else "blanco"
                for casilla, pieza in piezas.items():
                    self.colocar(casilla, pieza)
                estado_original = [fila[:] for fila in self.tablero.tablero]
                salida = io.StringIO()
                with contextlib.redirect_stdout(salida):
                    self.assertFalse(self.tablero.mover_pieza(origen, destino))
                self.assertEqual(self.tablero.tablero, estado_original)
                self.assertIn("jaque", salida.getvalue().lower())
                self.assertNotIn("capturada", salida.getvalue().lower())

    def test_debe_resolver_el_jaque(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "a1": "T", "e8": "t", "a8": "k"}.items():
            self.colocar(casilla, pieza)
        estado_original = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("a1", "a2"))
        self.assertEqual(self.tablero.tablero, estado_original)
        self.assertTrue(self.tablero.mover_pieza("e1", "d1"))
        self.assertFalse(self.tablero.detectar_jaque("blanco"))

    def test_puede_capturar_al_atacante(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "e2": "t", "a8": "k"}.items():
            self.colocar(casilla, pieza)
        self.assertTrue(self.tablero.mover_pieza("e1", "e2"))
        self.assertFalse(self.tablero.detectar_jaque("blanco"))
        self.assertEqual(self.tablero.tablero[6][4], "K")

    def test_puede_bloquear_el_jaque_con_otra_pieza(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "c4": "A", "e8": "t", "a8": "k"}.items():
            self.colocar(casilla, pieza)
        self.assertTrue(self.tablero.detectar_jaque("blanco"))
        self.assertTrue(self.tablero.mover_pieza("c4", "e2"))
        self.assertFalse(self.tablero.detectar_jaque("blanco"))

    def test_rey_no_puede_entrar_en_casilla_amenazada(self):
        for piezas, destino in [
            ({"e1": "K", "e3": "k"}, "e2"),
            ({"e1": "K", "a8": "k", "e3": "p"}, "d2"),
        ]:
            with self.subTest(destino=destino):
                self.tablero_vacio()
                for casilla, pieza in piezas.items():
                    self.colocar(casilla, pieza)
                estado_original = [fila[:] for fila in self.tablero.tablero]
                self.assertFalse(self.tablero.mover_pieza("e1", destino))
                self.assertEqual(self.tablero.tablero, estado_original)

    def test_no_se_puede_capturar_al_rey(self):
        self.tablero_vacio()
        for casilla, pieza in {"a1": "K", "e1": "T", "e8": "k"}.items():
            self.colocar(casilla, pieza)
        estado_original = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("e1", "e8"))
        self.assertEqual(self.tablero.tablero, estado_original)

    def test_no_mueve_si_falta_rey_propio(self):
        self.tablero_vacio()
        self.colocar("a1", "T")
        self.colocar("e8", "k")
        estado_original = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("a1", "a2"))
        self.assertEqual(self.tablero.tablero, estado_original)

    def test_turnos_alternan_solo_despues_de_movimientos_validos(self):
        self.assertEqual(self.tablero.turno, "blanco")
        estado_original = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("e7", "e5"))
        self.assertEqual(self.tablero.tablero, estado_original)
        self.assertEqual(self.tablero.turno, "blanco")

        self.assertTrue(self.tablero.mover_pieza("e2", "e4"))
        self.assertEqual(self.tablero.turno, "negro")
        estado_original = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("d2", "d4"))
        self.assertFalse(self.tablero.mover_pieza("d7", "d4"))
        self.assertFalse(self.tablero.mover_pieza("e3", "e4"))
        self.assertEqual(self.tablero.tablero, estado_original)
        self.assertEqual(self.tablero.turno, "negro")

        self.assertTrue(self.tablero.mover_pieza("d7", "d5"))
        self.assertEqual(self.tablero.turno, "blanco")
        self.assertTrue(self.tablero.mover_pieza("e4", "d5"))
        self.assertEqual(self.tablero.turno, "negro")

    def test_movimiento_que_deja_rey_en_jaque_no_cambia_turno(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "e2": "T", "e8": "t", "a8": "k"}.items():
            self.colocar(casilla, pieza)
        self.assertFalse(self.tablero.mover_pieza("e2", "d2"))
        self.assertEqual(self.tablero.turno, "blanco")
        self.assertTrue(self.tablero.mover_pieza("e2", "e8"))
        self.assertEqual(self.tablero.turno, "negro")

    def test_jaque_mate_termina_la_partida(self):
        for origen, destino in [("f2", "f3"), ("e7", "e5"), ("g2", "g4")]:
            self.assertTrue(self.tablero.mover_pieza(origen, destino))

        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertTrue(self.tablero.mover_pieza("d8", "h4"))
        self.assertIn("JAQUE MATE", salida.getvalue())
        self.assertTrue(self.tablero.detectar_jaque_mate("blanco"))
        self.assertTrue(self.tablero.partida_terminada)
        estado = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("e2", "e4"))
        self.assertEqual(self.tablero.tablero, estado)
        self.assertEqual(self.tablero.turno, "blanco")

    def test_jaque_mate_para_ambos_colores_y_consulta_sin_efectos(self):
        for piezas, color in [
            ({"a8": "k", "b7": "Q", "c6": "K"}, "negro"),
            ({"h1": "K", "g2": "q", "f3": "k"}, "blanco"),
        ]:
            with self.subTest(color=color):
                self.tablero_vacio()
                for casilla, pieza in piezas.items():
                    self.colocar(casilla, pieza)
                estado = [fila[:] for fila in self.tablero.tablero]
                turno = self.tablero.turno
                salida = io.StringIO()
                with contextlib.redirect_stdout(salida):
                    self.assertTrue(self.tablero.detectar_jaque_mate(color))
                self.assertEqual(self.tablero.tablero, estado)
                self.assertEqual(self.tablero.turno, turno)
                self.assertEqual(salida.getvalue(), "")

    def test_jaque_no_es_mate_si_se_puede_escapar_capturar_o_bloquear(self):
        posiciones = [
            {"e1": "K", "a8": "k", "e8": "t"},
            {"e1": "K", "a8": "k", "e2": "t"},
            {"e1": "K", "a8": "k", "e8": "t", "c4": "A",
             "d1": "T", "f1": "T", "d2": "P", "f2": "P"},
        ]
        for piezas in posiciones:
            with self.subTest(piezas=piezas):
                self.tablero_vacio()
                for casilla, pieza in piezas.items():
                    self.colocar(casilla, pieza)
                self.assertTrue(self.tablero.detectar_jaque("blanco"))
                self.assertFalse(self.tablero.detectar_jaque_mate("blanco"))

    def test_ahogado_no_es_jaque_mate(self):
        self.tablero_vacio()
        for casilla, pieza in {"a8": "k", "c7": "Q", "c6": "K"}.items():
            self.colocar(casilla, pieza)
        self.assertFalse(self.tablero.detectar_jaque("negro"))
        self.assertFalse(self.tablero.detectar_jaque_mate("negro"))

    def test_detectar_ahogado_para_ambos_colores_sin_alterar_partida(self):
        for piezas, color in [
            ({"a8": "k", "c7": "Q", "c6": "K"}, "negro"),
            ({"a1": "K", "c2": "q", "c3": "k"}, "blanco"),
        ]:
            with self.subTest(color=color):
                self.tablero = Tablero()
                self.tablero_vacio()
                for casilla, pieza in piezas.items():
                    self.colocar(casilla, pieza)
                self.tablero.turno = color
                estado = [fila[:] for fila in self.tablero.tablero]
                derechos = {lado: datos.copy() for lado, datos in self.tablero.derechos_enroque.items()}
                salida = io.StringIO()
                with contextlib.redirect_stdout(salida):
                    self.assertTrue(self.tablero.detectar_ahogado(color))
                self.assertEqual(self.tablero.tablero, estado)
                self.assertEqual(self.tablero.turno, color)
                self.assertEqual(self.tablero.derechos_enroque, derechos)
                self.assertFalse(self.tablero.partida_terminada)
                self.assertEqual(salida.getvalue(), "")

    def test_ahogado_no_es_jaque_mate_y_viceversa(self):
        self.tablero_vacio()
        for casilla, pieza in {"a8": "k", "c7": "Q", "c6": "K"}.items():
            self.colocar(casilla, pieza)
        self.assertTrue(self.tablero.detectar_ahogado("negro"))
        self.assertFalse(self.tablero.detectar_jaque_mate("negro"))
        self.colocar("c7", ".")
        self.colocar("b7", "Q")
        self.assertTrue(self.tablero.detectar_jaque_mate("negro"))
        self.assertFalse(self.tablero.detectar_ahogado("negro"))

    def test_ahogado_requiere_que_ninguna_pieza_pueda_moverse(self):
        self.tablero_vacio()
        for casilla, pieza in {"a8": "k", "c7": "Q", "c6": "K", "h7": "p"}.items():
            self.colocar(casilla, pieza)
        self.assertFalse(self.tablero.detectar_ahogado("negro"))
        self.colocar("h7", ".")
        self.assertTrue(self.tablero.detectar_ahogado("negro"))
        self.colocar("c7", ".")
        self.assertFalse(self.tablero.detectar_ahogado("negro"))

    def test_movimiento_que_causa_ahogado_termina_la_partida(self):
        self.tablero_vacio()
        for casilla, pieza in {"a8": "k", "c6": "K", "d7": "Q"}.items():
            self.colocar(casilla, pieza)
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertTrue(self.tablero.mover_pieza("d7", "c7"))
        self.assertIn("AHOGADO", salida.getvalue())
        self.assertTrue(self.tablero.partida_terminada)
        self.assertEqual(self.tablero.turno, "negro")
        estado = [fila[:] for fila in self.tablero.tablero]
        with contextlib.redirect_stdout(salida):
            self.assertFalse(self.tablero.mover_pieza("a8", "a7"))
        self.assertEqual(self.tablero.tablero, estado)
        self.assertEqual(self.tablero.turno, "negro")
        self.assertNotIn("terminó por jaque mate", salida.getvalue())

    def test_captura_al_paso_puede_evitar_ahogado(self):
        self.tablero_vacio()
        for casilla, pieza in {"a1": "K", "b5": "P", "c3": "k", "c2": "q",
                               "b6": "c", "a7": "p"}.items():
            self.colocar(casilla, pieza)
        self.tablero.turno = "negro"
        self.assertTrue(self.tablero.mover_pieza("a7", "a5"))
        self.assertFalse(self.tablero.detectar_jaque("blanco"))
        casilla_al_paso = self.tablero.casilla_al_paso
        self.assertFalse(self.tablero.detectar_ahogado("blanco"))
        self.assertEqual(self.tablero.casilla_al_paso, casilla_al_paso)
        self.tablero.casilla_al_paso = None
        self.assertTrue(self.tablero.detectar_ahogado("blanco"))
        self.tablero.casilla_al_paso = casilla_al_paso
        self.assertFalse(self.tablero.partida_terminada)
        self.assertTrue(self.tablero.mover_pieza("b5", "a6"))

    def test_ahogado_requiere_color_y_rey_validos(self):
        with self.assertRaises(ValueError):
            self.tablero.detectar_ahogado("azul")
        self.tablero_vacio()
        with self.assertRaises(ValueError):
            self.tablero.detectar_ahogado("blanco")

    def test_movimiento_no_se_confirma_si_falta_el_rey_rival(self):
        self.tablero_vacio()
        self.colocar("a1", "K")
        self.colocar("b2", "P")
        estado = [fila[:] for fila in self.tablero.tablero]
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertFalse(self.tablero.mover_pieza("b2", "b3"))
        self.assertIn("No se encontró el rey negro", salida.getvalue())
        self.assertEqual(self.tablero.tablero, estado)
        self.assertEqual(self.tablero.turno, "blanco")

    def test_otra_pieza_puede_evitar_mate_capturando_o_bloqueando(self):
        for piezas, defensa in [
            ({"a1": "K", "a2": "T", "b1": "T", "b2": "P", "c2": "A",
              "b3": "c", "h8": "k"}, "c2"),
            ({"e1": "K", "a8": "k", "e8": "t", "c4": "A",
              "d1": "T", "f1": "T", "d2": "P", "f2": "P"}, "c4"),
        ]:
            with self.subTest(defensa=defensa):
                self.tablero_vacio()
                for casilla, pieza in piezas.items():
                    self.colocar(casilla, pieza)
                self.assertTrue(self.tablero.detectar_jaque("blanco"))
                self.assertFalse(self.tablero.detectar_jaque_mate("blanco"))
                self.colocar(defensa, ".")
                self.assertTrue(self.tablero.detectar_jaque_mate("blanco"))

    def test_jaque_mate_requiere_un_color_y_rey_validos(self):
        with self.assertRaises(ValueError):
            self.tablero.detectar_jaque_mate("azul")
        self.tablero_vacio()
        with self.assertRaises(ValueError):
            self.tablero.detectar_jaque_mate("blanco")

    def test_captura_al_paso_para_ambos_colores(self):
        casos = [
            ([("e2", "e4"), ("a7", "a6"), ("e4", "e5"), ("d7", "d5")],
             "e5", "d6", "d5", "P", "p"),
            ([("a2", "a3"), ("d7", "d5"), ("a3", "a4"), ("d5", "d4"),
              ("e2", "e4")], "d4", "e3", "e4", "p", "P"),
        ]
        for movimientos, origen, destino, capturado, pieza, rival in casos:
            with self.subTest(pieza=pieza):
                self.tablero = Tablero()
                for inicio, fin in movimientos:
                    self.assertTrue(self.tablero.mover_pieza(inicio, fin))
                salida = io.StringIO()
                with contextlib.redirect_stdout(salida):
                    self.assertTrue(self.tablero.mover_pieza(origen, destino))
                fila, col = self.tablero.convertir_coordenadas(destino)
                self.assertEqual(self.tablero.tablero[fila][col], pieza)
                for casilla in (origen, capturado):
                    fila, col = self.tablero.convertir_coordenadas(casilla)
                    self.assertEqual(self.tablero.tablero[fila][col], ".")
                self.assertIn(f"capturada! {rival} en {capturado}", salida.getvalue())

    def test_captura_al_paso_solo_en_el_turno_inmediato(self):
        for origen, destino in [("e2", "e4"), ("a7", "a6"),
                                ("e4", "e5"), ("d7", "d5")]:
            self.assertTrue(self.tablero.mover_pieza(origen, destino))
        self.assertFalse(self.tablero.mover_pieza("a1", "a3"))
        self.assertTrue(self.tablero.mover_pieza("a2", "a3"))
        self.assertTrue(self.tablero.mover_pieza("g8", "f6"))
        estado = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("e5", "d6"))
        self.assertEqual(self.tablero.tablero, estado)

    def test_intento_invalido_no_pierde_la_captura_al_paso(self):
        for origen, destino in [("e2", "e4"), ("a7", "a6"),
                                ("e4", "e5"), ("d7", "d5")]:
            self.assertTrue(self.tablero.mover_pieza(origen, destino))
        self.assertFalse(self.tablero.mover_pieza("a1", "a3"))
        self.assertTrue(self.tablero.mover_pieza("e5", "d6"))

    def test_no_hay_captura_al_paso_si_el_peon_solo_avanza_una_casilla(self):
        for origen, destino in [("e2", "e4"), ("d7", "d6"),
                                ("e4", "e5"), ("d6", "d5")]:
            self.assertTrue(self.tablero.mover_pieza(origen, destino))
        estado = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("e5", "d6"))
        self.assertEqual(self.tablero.tablero, estado)

    def test_captura_al_paso_no_puede_descubrir_jaque(self):
        self.tablero_vacio()
        for casilla, pieza in {"e5": "K", "f5": "P", "g7": "p",
                               "h5": "t", "a8": "k"}.items():
            self.colocar(casilla, pieza)
        self.tablero.turno = "negro"
        self.assertTrue(self.tablero.mover_pieza("g7", "g5"))
        estado = [fila[:] for fila in self.tablero.tablero]
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertFalse(self.tablero.mover_pieza("f5", "g6"))
        self.assertIn("rey en jaque", salida.getvalue())
        self.assertEqual(self.tablero.tablero, estado)
        self.assertEqual(self.tablero.turno, "blanco")

    def test_captura_al_paso_puede_evitar_jaque_mate(self):
        self.tablero_vacio()
        for casilla, pieza in {"e4": "K", "e5": "P", "d3": "P", "e3": "P",
                               "f3": "P", "d4": "P", "f4": "P", "f5": "P",
                               "a8": "k", "d8": "t", "d7": "p"}.items():
            self.colocar(casilla, pieza)
        self.tablero.turno = "negro"
        self.assertTrue(self.tablero.mover_pieza("d7", "d5"))
        self.assertTrue(self.tablero.detectar_jaque("blanco"))
        estado = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.detectar_jaque_mate("blanco"))
        self.assertEqual(self.tablero.tablero, estado)
        self.assertFalse(self.tablero.partida_terminada)
        self.assertTrue(self.tablero.mover_pieza("e5", "d6"))
        self.assertFalse(self.tablero.detectar_jaque("blanco"))

    def test_coronacion_por_defecto_y_eleccion_para_ambos_colores(self):
        for color, origen, destino, peon, resultado in [
            ("blanco", "b7", "b8", "P", "Q"),
            ("negro", "b2", "b1", "p", "q"),
        ]:
            for eleccion in (None, "Q", "T", "A", "C", "c"):
                with self.subTest(color=color, eleccion=eleccion):
                    self.tablero = Tablero()
                    self.tablero_vacio()
                    self.colocar("a1" if color == "blanco" else "h2", "K")
                    self.colocar("h7" if color == "blanco" else "a8", "k")
                    self.colocar(origen, peon)
                    self.tablero.turno = color
                    if eleccion is None:
                        self.assertTrue(self.tablero.mover_pieza(origen, destino))
                        esperado = resultado
                    else:
                        self.assertTrue(self.tablero.mover_pieza(origen, destino, eleccion))
                        esperado = eleccion.upper() if color == "blanco" else eleccion.lower()
                    fila, col = self.tablero.convertir_coordenadas(destino)
                    self.assertEqual(self.tablero.tablero[fila][col], esperado)
                    fila, col = self.tablero.convertir_coordenadas(origen)
                    self.assertEqual(self.tablero.tablero[fila][col], ".")
                    self.assertEqual(self.tablero.turno, "negro" if color == "blanco" else "blanco")

    def test_coronacion_con_captura(self):
        for color, peon, origen, destino, capturada in [
            ("blanco", "P", "b7", "c8", "t"),
            ("negro", "p", "b2", "c1", "T"),
        ]:
            with self.subTest(color=color):
                self.tablero = Tablero()
                self.tablero_vacio()
                self.colocar("a1" if color == "blanco" else "h2", "K")
                self.colocar("h7" if color == "blanco" else "a8", "k")
                self.colocar(origen, peon)
                self.colocar(destino, capturada)
                self.tablero.turno = color
                self.assertTrue(self.tablero.mover_pieza(origen, destino, "C"))
                fila, col = self.tablero.convertir_coordenadas(destino)
                self.assertEqual(self.tablero.tablero[fila][col], "C" if color == "blanco" else "c")

    def test_coronacion_invalida_no_altera_el_tablero_ni_el_turno(self):
        self.tablero_vacio()
        for casilla, pieza in {"a1": "K", "h7": "k", "b7": "P"}.items():
            self.colocar(casilla, pieza)
        estado = [fila[:] for fila in self.tablero.tablero]
        for eleccion in ("K", "P", "", "reina", 123):
            with self.subTest(eleccion=eleccion):
                salida = io.StringIO()
                with contextlib.redirect_stdout(salida):
                    self.assertFalse(self.tablero.mover_pieza("b7", "b8", eleccion))
                self.assertIn("Error", salida.getvalue())
                self.assertEqual(self.tablero.tablero, estado)
                self.assertEqual(self.tablero.turno, "blanco")
        self.assertTrue(self.tablero.mover_pieza("b7", "b8", "T"))

    def test_no_se_puede_elegir_coronacion_en_otro_movimiento(self):
        estado = [fila[:] for fila in self.tablero.tablero]
        self.assertFalse(self.tablero.mover_pieza("e2", "e4", "Q"))
        self.assertEqual(self.tablero.tablero, estado)
        self.assertEqual(self.tablero.turno, "blanco")

    def test_coronacion_no_puede_dejar_al_rey_en_jaque(self):
        self.tablero_vacio()
        for casilla, pieza in {"a7": "K", "b7": "P", "h7": "t", "h8": "k"}.items():
            self.colocar(casilla, pieza)
        estado = [fila[:] for fila in self.tablero.tablero]
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertFalse(self.tablero.mover_pieza("b7", "b8", "C"))
        self.assertIn("rey en jaque", salida.getvalue())
        self.assertNotIn("coronado", salida.getvalue())
        self.assertEqual(self.tablero.tablero, estado)
        self.assertEqual(self.tablero.turno, "blanco")

    def test_coronacion_puede_dar_jaque_mate(self):
        self.tablero_vacio()
        for casilla, pieza in {"f7": "K", "g7": "P", "f5": "C", "h7": "k"}.items():
            self.colocar(casilla, pieza)
        self.assertFalse(self.tablero.detectar_jaque("negro"))
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertTrue(self.tablero.mover_pieza("g7", "g8"))
        self.assertIn("JAQUE MATE", salida.getvalue())
        self.assertTrue(self.tablero.partida_terminada)
        self.assertEqual(self.tablero.tablero[0][6], "Q")

    def test_jaque_usa_la_pieza_elegida_al_coronar(self):
        for eleccion, hay_jaque in [("C", True), ("Q", False)]:
            with self.subTest(eleccion=eleccion):
                self.tablero = Tablero()
                self.tablero_vacio()
                for casilla, pieza in {"a1": "K", "b7": "P", "d7": "k"}.items():
                    self.colocar(casilla, pieza)
                salida = io.StringIO()
                with contextlib.redirect_stdout(salida):
                    self.assertTrue(self.tablero.mover_pieza("b7", "b8", eleccion))
                self.assertEqual(self.tablero.detectar_jaque("negro"), hay_jaque)
                self.assertEqual("¡JAQUE!" in salida.getvalue(), hay_jaque)

    def test_enroque_corto_y_largo_de_ambos_colores(self):
        for color, rey_origen, rey_destino, torre_origen, torre_destino in [
            ("blanco", "e1", "g1", "h1", "f1"),
            ("blanco", "e1", "c1", "a1", "d1"),
            ("negro", "e8", "g8", "h8", "f8"),
            ("negro", "e8", "c8", "a8", "d8"),
        ]:
            with self.subTest(color=color, destino=rey_destino):
                self.tablero = Tablero()
                self.tablero_vacio()
                self.colocar(rey_origen, "K" if color == "blanco" else "k")
                self.colocar(torre_origen, "T" if color == "blanco" else "t")
                self.colocar("e8" if color == "blanco" else "e1",
                             "k" if color == "blanco" else "K")
                self.tablero.turno = color
                self.assertTrue(self.tablero.mover_pieza(rey_origen, rey_destino))
                for casilla, esperado in [
                    (rey_origen, "."), (torre_origen, "."),
                    (rey_destino, "K" if color == "blanco" else "k"),
                    (torre_destino, "T" if color == "blanco" else "t"),
                ]:
                    fila, col = self.tablero.convertir_coordenadas(casilla)
                    self.assertEqual(self.tablero.tablero[fila][col], esperado)
                self.assertEqual(self.tablero.turno, "negro" if color == "blanco" else "blanco")

    def test_enroque_rechaza_obstaculos_y_casillas_amenazadas(self):
        casos = [
            ({"f1": "C"}, "g1"),  # camino bloqueado
            ({"b1": "c"}, "c1"),  # en el enroque largo b1 también debe estar libre
            ({"e8": "t"}, "g1"),  # rey en jaque
            ({"f8": "t"}, "g1"),  # atraviesa una casilla atacada
            ({"g8": "t"}, "g1"),  # destino atacado
            ({"d8": "t"}, "c1"),  # atraviesa una casilla atacada
            ({"c8": "t"}, "c1"),  # destino atacado
            ({"e2": "p"}, "g1"),  # un peón ataca la casilla de paso
        ]
        for obstaculos, destino in casos:
            with self.subTest(obstaculos=obstaculos, destino=destino):
                self.tablero = Tablero()
                self.tablero_vacio()
                for casilla, pieza in {"e1": "K", "a1": "T", "h1": "T", "a8": "k",
                                       **obstaculos}.items():
                    self.colocar(casilla, pieza)
                estado = [fila[:] for fila in self.tablero.tablero]
                self.assertFalse(self.tablero.mover_pieza("e1", destino))
                self.assertEqual(self.tablero.tablero, estado)
                self.assertEqual(self.tablero.turno, "blanco")

    def test_no_enroca_si_rey_o_torre_se_movieron_y_volvieron(self):
        for origen, paso, regreso, destino in [
            ("e1", "f1", "e1", "g1"),
            ("h1", "h2", "h1", "g1"),
            ("a1", "a2", "a1", "c1"),
        ]:
            with self.subTest(origen=origen):
                self.tablero = Tablero()
                self.tablero_vacio()
                for casilla, pieza in {"e1": "K", "a1": "T", "h1": "T", "e8": "k"}.items():
                    self.colocar(casilla, pieza)
                self.assertTrue(self.tablero.mover_pieza(origen, paso))
                self.assertTrue(self.tablero.mover_pieza("e8", "e7"))
                self.assertTrue(self.tablero.mover_pieza(paso, regreso))
                self.assertTrue(self.tablero.mover_pieza("e7", "e8"))
                estado = [fila[:] for fila in self.tablero.tablero]
                self.assertFalse(self.tablero.mover_pieza("e1", destino))
                self.assertEqual(self.tablero.tablero, estado)
                self.assertEqual(self.tablero.turno, "blanco")

    def test_torre_capturada_no_recupera_derecho_de_enroque(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "h1": "T", "h8": "t", "a8": "k"}.items():
            self.colocar(casilla, pieza)
        self.tablero.turno = "negro"
        self.assertTrue(self.tablero.mover_pieza("h8", "h1"))
        self.colocar("h1", "T")  # Una torre de reemplazo no es la original.
        self.assertFalse(self.tablero.mover_pieza("e1", "g1"))

    def test_torre_capturada_con_coronacion_pierde_derecho(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "a1": "T", "b2": "p", "h8": "k"}.items():
            self.colocar(casilla, pieza)
        self.tablero.turno = "negro"
        self.assertTrue(self.tablero.mover_pieza("b2", "a1", "C"))
        self.colocar("a1", "T")
        self.assertFalse(self.tablero.mover_pieza("e1", "c1"))

    def test_torre_movida_no_impide_enrocar_con_la_otra(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "a1": "T", "h1": "T", "e8": "k"}.items():
            self.colocar(casilla, pieza)
        for origen, destino in [("h1", "h2"), ("e8", "e7"),
                                ("h2", "h1"), ("e7", "e8")]:
            self.assertTrue(self.tablero.mover_pieza(origen, destino))
        self.assertFalse(self.tablero.mover_pieza("e1", "g1"))
        self.assertTrue(self.tablero.mover_pieza("e1", "c1"))

    def test_enroque_puede_usar_torre_atacada_o_cruzar_b_atacada(self):
        for piezas, destino in [
            ({"e1": "K", "h1": "T", "h8": "t", "a8": "k"}, "g1"),
            ({"e1": "K", "a1": "T", "b8": "t", "h8": "k"}, "c1"),
        ]:
            with self.subTest(destino=destino):
                self.tablero = Tablero()
                self.tablero_vacio()
                for casilla, pieza in piezas.items():
                    self.colocar(casilla, pieza)
                self.assertTrue(self.tablero.mover_pieza("e1", destino))

    def test_enroque_comprueba_torre_y_puede_dar_jaque(self):
        self.tablero_vacio()
        self.colocar("e1", "K")
        self.colocar("f8", "k")
        self.assertFalse(self.tablero.mover_pieza("e1", "g1"))
        self.colocar("h1", "T")
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertTrue(self.tablero.mover_pieza("e1", "g1"))
        self.assertIn("¡Enroque realizado!", salida.getvalue())
        self.assertIn("¡JAQUE!", salida.getvalue())

    def test_validacion_de_enroque_no_modifica_la_partida(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "h1": "T", "f8": "k"}.items():
            self.colocar(casilla, pieza)
        estado = [fila[:] for fila in self.tablero.tablero]
        derechos = {color: valores.copy() for color, valores in self.tablero.derechos_enroque.items()}
        self.assertTrue(self.tablero.validar_movimiento("e1", "g1"))
        self.assertEqual(self.tablero.tablero, estado)
        self.assertEqual(self.tablero.derechos_enroque, derechos)
        self.assertEqual(self.tablero.turno, "blanco")

    def test_enroque_corto_desde_posicion_inicial(self):
        for origen, destino in [("e2", "e4"), ("e7", "e5"), ("g1", "f3"),
                                ("b8", "c6"), ("f1", "e2"), ("g8", "f6")]:
            self.assertTrue(self.tablero.mover_pieza(origen, destino))
        self.assertTrue(self.tablero.mover_pieza("e1", "g1"))
        self.assertEqual(self.tablero.tablero[7][6], "K")
        self.assertEqual(self.tablero.tablero[7][5], "T")
        self.assertEqual(self.tablero.tablero[7][4], ".")
        self.assertEqual(self.tablero.tablero[7][7], ".")
        self.assertFalse(self.tablero.derechos_enroque["blanco"]["rey"])
        self.assertFalse(self.tablero.derechos_enroque["blanco"]["h"])

    def test_enroque_fallido_no_pierde_derechos(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "h1": "T", "f1": "C", "a8": "k"}.items():
            self.colocar(casilla, pieza)
        self.assertFalse(self.tablero.mover_pieza("e1", "g1"))
        self.colocar("f1", ".")
        self.assertTrue(self.tablero.mover_pieza("e1", "g1"))

    def test_torre_negra_que_volvio_no_puede_enrocar(self):
        self.tablero_vacio()
        for casilla, pieza in {"e1": "K", "e8": "k", "h8": "t"}.items():
            self.colocar(casilla, pieza)
        self.tablero.turno = "negro"
        for origen, destino in [("h8", "h7"), ("e1", "e2"),
                                ("h7", "h8"), ("e2", "e1")]:
            self.assertTrue(self.tablero.mover_pieza(origen, destino))
        self.assertFalse(self.tablero.mover_pieza("e8", "g8"))


class PruebasDeInterfaz(unittest.TestCase):
    def test_coordenadas_validas_y_fuera_del_tablero(self):
        tablero = Tablero()
        self.assertEqual(tablero.convertir_coordenadas("a8"), (0, 0))
        self.assertEqual(tablero.convertir_coordenadas("H1"), (7, 7))
        for coordenada in ("", "a", "a0", "a9", "i2", "a10", "11", "a１", " e2", None, 12):
            with self.subTest(coordenada=coordenada):
                with self.assertRaises(ValueError):
                    tablero.convertir_coordenadas(coordenada)

    def test_movimiento_con_coordenadas_invalidas_no_cambia_la_partida(self):
        tablero = Tablero()
        estado = [fila[:] for fila in tablero.tablero]
        for origen, destino in [("i2", "e4"), ("e2", "a9"), ("a10", "a3"), ("", "e4")]:
            with self.subTest(origen=origen, destino=destino):
                salida = io.StringIO()
                with contextlib.redirect_stdout(salida):
                    self.assertFalse(tablero.mover_pieza(origen, destino))
                self.assertIn("Error", salida.getvalue())
                self.assertEqual(tablero.tablero, estado)
                self.assertEqual(tablero.turno, "blanco")

    def ejecutar_juego(self, entrada, *argumentos):
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("chessboard.py")), *argumentos],
            input=entrada, capture_output=True, text=True, timeout=10,
        )

    def test_juego_interactivo_rechaza_entrada_y_alterna_turnos(self):
        resultado = self.ejecutar_juego("i2\ne4\ne2\ne4\ne7\ne5\nsalir\n")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Error:", resultado.stdout)
        self.assertIn("Turno: blanco", resultado.stdout)
        self.assertIn("Turno: negro", resultado.stdout)
        self.assertIn("Partida finalizada", resultado.stdout)
        self.assertNotIn("Ejemplo:", resultado.stdout)
        self.assertNotIn("Traceback", resultado.stderr)

    def test_juego_termina_al_llegar_a_jaque_mate(self):
        resultado = self.ejecutar_juego("f2\nf3\ne7\ne5\ng2\ng4\nd8\nh4\n")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("¡JAQUE MATE!", resultado.stdout)
        self.assertNotIn("Ejemplo:", resultado.stdout)
        self.assertNotIn("Partida interrumpida", resultado.stdout)

    def test_salir_o_fin_de_entrada_no_causa_excepcion(self):
        for entrada in ("salir\n", "e2\nsalir\n", ""):
            with self.subTest(entrada=entrada):
                resultado = self.ejecutar_juego(entrada)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                self.assertNotIn("Traceback", resultado.stderr)

    def test_interfaz_permite_elegir_pieza_al_coronar(self):
        for eleccion, pieza_final in [("c", "C"), ("", "Q"), ("salir", None)]:
            with self.subTest(eleccion=eleccion):
                self.comprobar_coronacion_interactiva(eleccion, pieza_final)

    def comprobar_coronacion_interactiva(self, eleccion, pieza_final):
        tablero = Tablero()
        tablero.tablero = [["." for _ in range(8)] for _ in range(8)]
        for coordenada, pieza in [("a1", "K"), ("h7", "k"), ("b7", "P")]:
            fila, col = tablero.convertir_coordenadas(coordenada)
            tablero.tablero[fila][col] = pieza
        salida = io.StringIO()
        with patch.object(chessboard, "Tablero", return_value=tablero), \
             patch("builtins.input", side_effect=["b7", "b8", "X", eleccion, "salir"]), \
             contextlib.redirect_stdout(salida):
            chessboard.jugar()
        self.assertEqual(tablero.tablero[0][1], pieza_final or ".")
        if pieza_final is None:
            self.assertEqual(tablero.tablero[1][1], "P")
            self.assertEqual(tablero.turno, "blanco")
        self.assertIn("Error", salida.getvalue())

    def test_interfaz_termina_por_ahogado(self):
        tablero = Tablero()
        tablero.tablero = [["." for _ in range(8)] for _ in range(8)]
        for coordenada, pieza in [("a8", "k"), ("c6", "K"), ("d7", "Q")]:
            fila, col = tablero.convertir_coordenadas(coordenada)
            tablero.tablero[fila][col] = pieza
        salida = io.StringIO()
        with patch.object(chessboard, "Tablero", return_value=tablero), \
             patch("builtins.input", side_effect=["d7", "c7"]), \
             contextlib.redirect_stdout(salida):
            chessboard.jugar()
        self.assertTrue(tablero.partida_terminada)
        self.assertIn("TABLAS POR AHOGADO", salida.getvalue())

    def test_demostraciones_se_conservan_con_la_opcion_demo(self):
        resultado = self.ejecutar_juego("", "--demo")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("¡JAQUE MATE!", resultado.stdout)
        self.assertNotIn("No se pudo completar", resultado.stdout)


if __name__ == "__main__":
    unittest.main()
