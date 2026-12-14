import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image
from PyQt5.QtWidgets import QApplication


spec = importlib.util.spec_from_file_location("qr_code", Path(__file__).with_name("qr-code.py"))
qr_code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qr_code)


class QRCodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = qr_code.MyGUI()
        self.addCleanup(self.window.close)

    def test_saves_png_from_entered_text(self):
        self.window.textoQR.setText("https://example.com")
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "codigo")
            with patch.object(qr_code.QFileDialog, "getSaveFileName", return_value=(path, "")), \
                 patch.object(qr_code.QMessageBox, "information") as message:
                self.window.botonGuardar.click()
            with Image.open(path + ".png") as image:
                self.assertEqual(image.format, "PNG")
                self.assertGreater(image.width, 0)
            message.assert_called_once()

    def test_empty_text_does_not_open_save_dialog(self):
        self.window.textoQR.setText("   ")
        with patch.object(qr_code.QMessageBox, "warning") as message, \
             patch.object(qr_code.QFileDialog, "getSaveFileName") as dialog:
            self.window.botonGuardar.click()
        message.assert_called_once()
        dialog.assert_not_called()

    def test_cancel_does_not_generate_qr(self):
        self.window.textoQR.setText("texto")
        with patch.object(qr_code.QFileDialog, "getSaveFileName", return_value=("", "")), \
             patch.object(qr_code.qrcode, "make") as make:
            self.window.botonGuardar.click()
        make.assert_not_called()

    def test_save_error_is_reported(self):
        self.window.textoQR.setText("texto")
        with patch.object(qr_code.QFileDialog, "getSaveFileName", return_value=("codigo.png", "")), \
             patch.object(qr_code.qrcode, "make", side_effect=OSError("Error de escritura")), \
             patch.object(qr_code.QMessageBox, "critical") as message:
            self.window.botonGuardar.click()
        message.assert_called_once()


if __name__ == "__main__":
    unittest.main()
