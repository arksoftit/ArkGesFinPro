# ui/login_window.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox
)
from PyQt6.QtCore import Qt
from database.db_manager import conectar
import hashlib


class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔐 Ark GesFinPro - Iniciar Sesión")
        self.resize(320, 240)
        self.setModal(True)
        self.usuario_id = None
        self.intentos = 0
        self.max_intentos = 3
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Título
        title = QLabel("Inicio de Sesión")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1a73e8;")
        layout.addWidget(title)

        layout.addWidget(QLabel("Usuario:"))
        self.txt_usuario = QLineEdit()
        self.txt_usuario.setText("Main")  # Valor por defecto
        layout.addWidget(self.txt_usuario)

        layout.addWidget(QLabel("Contraseña:"))
        self.txt_password = QLineEdit()
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.txt_password)

        # Botón de login
        btn_login = QPushButton("Ingresar")
        btn_login.clicked.connect(self.verificar_credenciales)
        layout.addWidget(btn_login)

        self.setLayout(layout)

    def verificar_credenciales(self):
        usuario = self.txt_usuario.text().strip()
        password = self.txt_password.text()

        if not usuario or not password:
            QMessageBox.warning(self, "Error", "Todos los campos son obligatorios.")
            return

        # Hashear la contraseña
        pwd_hash = hashlib.sha256(password.encode()).hexdigest()

        # Consultar en la base de datos
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT usr_id, usr_status, usr_cambio_clave_requerido
            FROM ark_usuario
            WHERE usr_nombre = ? AND usr_password = ? AND usr_status = 'Activo'
        """, (usuario, pwd_hash))
        result = cursor.fetchone()
        conn.close()

        if result is None:
            self.intentos += 1
            restantes = self.max_intentos - self.intentos
            if restantes > 0:
                QMessageBox.warning(self, "Error", f"Usuario o contraseña incorrectos.\nIntentos restantes: {restantes}")
            else:
                QMessageBox.critical(self, "Bloqueado", "Has excedido el número de intentos.")
                self.reject()
            return

        usr_id, usr_status, cambio_requerido = result

        # Si es la primera vez, forzar cambio de contraseña
        if cambio_requerido:
            if not self.cambiar_contrasena(usr_id):
                return  # Si no cambia, no continúa

        # Login exitoso
        self.usuario_id = usr_id
        self.accept()

    def cambiar_contrasena(self, usr_id):
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QPushButton, QLabel

        dialog = QDialog(self)
        dialog.setWindowTitle("Cambiar Contraseña")
        dialog.resize(300, 180)
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Nueva Contraseña:"))
        txt_nueva = QLineEdit()
        txt_nueva.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(txt_nueva)

        layout.addWidget(QLabel("Confirmar Contraseña:"))
        txt_confirmar = QLineEdit()
        txt_confirmar.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(txt_confirmar)

        def guardar():
            nueva = txt_nueva.text()
            confirmar = txt_confirmar.text()
            if not nueva or not confirmar:
                QMessageBox.warning(dialog, "Error", "Todos los campos son obligatorios.")
                return
            if nueva != confirmar:
                QMessageBox.warning(dialog, "Error", "Las contraseñas no coinciden.")
                return
            if len(nueva) < 4:
                QMessageBox.warning(dialog, "Error", "La contraseña debe tener al menos 4 caracteres.")
                return

            # Hashear y guardar
            pwd_hash = hashlib.sha256(nueva.encode()).hexdigest()
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE ark_usuario
                SET usr_password = ?, usr_cambio_clave_requerido = 0
                WHERE usr_id = ?
            """, (pwd_hash, usr_id))
            conn.commit()
            conn.close()
            QMessageBox.information(dialog, "Éxito", "Contraseña cambiada correctamente.")
            dialog.accept()

        btn_guardar = QPushButton("Guardar")
        btn_guardar.clicked.connect(guardar)
        layout.addWidget(btn_guardar)
        dialog.setLayout(layout)

        return dialog.exec() == dialog.DialogCode.Accepted