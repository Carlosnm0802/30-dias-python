from pathlib import Path

import qrcode
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox
from qrcode.exceptions import DataOverflowError


class MyGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(str(Path(__file__).with_name("qrcodegui.ui")), self)
        self.botonGuardar.clicked.connect(self.guardar_qr)

    def guardar_qr(self):
        texto = self.textoQR.text()
        if not texto.strip():
            QMessageBox.warning(self, "Texto vacío", "Escribe un texto o enlace para generar el código QR.")
            return

        archivo, _ = QFileDialog.getSaveFileName(
            self, "Guardar código QR", "codigo_qr.png", "Imágenes PNG (*.png)"
        )
        if not archivo:
            return
        if not archivo.lower().endswith(".png"):
            archivo += ".png"

        try:
            qrcode.make(texto).save(archivo, format="PNG")
        except (OSError, DataOverflowError) as error:
            QMessageBox.critical(self, "Error", f"No se pudo guardar el código QR: {error}")
            return
        QMessageBox.information(self, "Código QR guardado", f"Imagen guardada en:\n{archivo}")


def main():
    app = QApplication([])
    ventana = MyGUI()
    ventana.show()
    app.exec_()


if __name__ == "__main__":
    main()