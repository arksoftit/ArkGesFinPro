# ui/forms/frm_frecuencias.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLabel, QLineEdit, QHeaderView,
    QDialog, QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt
from database.db_manager import conectar


class FrecuenciaDialog(QDialog):
    def __init__(self, frc_id=None, descripcion="", tipo="Mensual", dias=30, status="Activo"):
        super().__init__()
        self.frc_id = frc_id
        self.setWindowTitle("Nueva Frecuencia" if not frc_id else "Editar Frecuencia")
        self.resize(400, 200)
        self.init_ui(descripcion, tipo, dias, status)

    def init_ui(self, descripcion, tipo, dias, status):
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Descripción:"))
        self.txt_descripcion = QLineEdit(descripcion)
        layout.addWidget(self.txt_descripcion)

        layout.addWidget(QLabel("Tipo:"))
        self.cmb_tipo = QComboBox()
        self.cmb_tipo.addItems(["Diaria", "Semanal", "Mensual"])
        self.cmb_tipo.setCurrentText(tipo)
        layout.addWidget(self.cmb_tipo)

        layout.addWidget(QLabel("Días:"))
        self.txt_dias = QLineEdit(str(dias))
        layout.addWidget(self.txt_dias)

        layout.addWidget(QLabel("Estado:"))
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Activo", "Inactivo"])
        self.cmb_status.setCurrentText(status)
        layout.addWidget(self.cmb_status)

        btn_layout = QHBoxLayout()
        self.btn_guardar = QPushButton("Guardar")
        self.btn_guardar.clicked.connect(self.accept)
        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_cancelar.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_guardar)
        btn_layout.addWidget(self.btn_cancelar)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def obtener_datos(self):
        desc = self.txt_descripcion.text().strip()
        if not desc:
            raise ValueError("La descripción es obligatoria.")
        try:
            dias = int(self.txt_dias.text().strip())
            if dias <= 0:
                raise ValueError("Los días deben ser mayores a 0.")
        except ValueError:
            raise ValueError("Días debe ser un número entero positivo.")
        return desc, self.cmb_tipo.currentText(), dias, self.cmb_status.currentText()


class FrmFrecuencias(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Frecuencias")
        self.resize(700, 400)
        self.init_ui()
        self.cargar_datos()

    def init_ui(self):
        layout = QVBoxLayout()

        title = QLabel(" Gestión de Frecuencias ")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1a73e8; background: #f0f0f0; padding: 8px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Descripción", "Tipo", "Días", "Estado"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        self.btn_nuevo = QPushButton("Nuevo")
        self.btn_nuevo.clicked.connect(self.nuevo)
        self.btn_editar = QPushButton("Editar")
        self.btn_editar.clicked.connect(self.editar)
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_eliminar.clicked.connect(self.eliminar)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_nuevo)
        btn_layout.addWidget(self.btn_editar)
        btn_layout.addWidget(self.btn_eliminar)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def cargar_datos(self):
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("SELECT frc_id, frc_descripcion, frc_tipo, frc_dias, frc_status FROM ark_frecuencias ORDER BY frc_tipo, frc_descripcion")
            datos = cursor.fetchall()
            conn.close()

            self.table.setRowCount(0)
            for row_number, row_data in enumerate(datos):
                self.table.insertRow(row_number)
                for col_number, data in enumerate(row_data):
                    self.table.setItem(row_number, col_number, QTableWidgetItem(str(data)))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se cargaron las frecuencias: {str(e)}")

    def nuevo(self):
        dialog = FrecuenciaDialog()
        if dialog.exec() == dialog.DialogCode.Accepted:
            try:
                desc, tipo, dias, status = dialog.obtener_datos()
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO ark_frecuencias (frc_descripcion, frc_tipo, frc_dias, frc_status)
                    VALUES (?, ?, ?, ?)
                """, (desc, tipo, dias, status))
                conn.commit()
                conn.close()
                self.cargar_datos()
                QMessageBox.information(self, "Éxito", "Frecuencia guardada.")
            except ValueError as ve:
                QMessageBox.critical(self, "Error", str(ve))
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo guardar: {str(e)}")

    def editar(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione una frecuencia.")
            return

        frc_id = int(self.table.item(selected, 0).text())
        desc = self.table.item(selected, 1).text()
        tipo = self.table.item(selected, 2).text()
        dias = int(self.table.item(selected, 3).text())
        status = self.table.item(selected, 4).text()

        dialog = FrecuenciaDialog(frc_id, desc, tipo, dias, status)
        if dialog.exec() == dialog.DialogCode.Accepted:
            try:
                nueva_desc, nuevo_tipo, nuevos_dias, nuevo_status = dialog.obtener_datos()
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE ark_frecuencias
                    SET frc_descripcion = ?, frc_tipo = ?, frc_dias = ?, frc_status = ?
                    WHERE frc_id = ?
                """, (nueva_desc, nuevo_tipo, nuevos_dias, nuevo_status, frc_id))
                conn.commit()
                conn.close()
                self.cargar_datos()
                QMessageBox.information(self, "Éxito", "Frecuencia actualizada.")
            except ValueError as ve:
                QMessageBox.critical(self, "Error", str(ve))
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo actualizar: {str(e)}")

    def eliminar(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione una frecuencia.")
            return

        frc_id = int(self.table.item(selected, 0).text())
        desc = self.table.item(selected, 1).text()

        reply = QMessageBox.question(self, "Confirmar", f"¿Eliminar '{desc}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ark_frecuencias WHERE frc_id = ?", (frc_id,))
                conn.commit()
                conn.close()
                self.cargar_datos()
                QMessageBox.information(self, "Éxito", "Frecuencia eliminada.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo eliminar: {str(e)}")