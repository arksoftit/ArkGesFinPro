# ui/forms/frm_categoria.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLabel, QLineEdit, QHeaderView,
    QDialog, QComboBox, QMessageBox
)
from PyQt6.QtCore import Qt
from database.db_manager import conectar


class CategoriaDialog(QDialog):
    def __init__(self, cat_id=None, codigo_actual="", descripcion_actual="", tipo_actual="GASTO", cuenta="", fecha_creacion=None):
        super().__init__()
        self.cat_id = cat_id
        self.setWindowTitle("Agregar Categoría" if not cat_id else "Editar Categoría")
        self.resize(400, 220)
        self.init_ui(codigo_actual, descripcion_actual, tipo_actual, cuenta, fecha_creacion)

    def init_ui(self, codigo, desc, tipo, cuenta="", fecha_creacion=None):
        layout = QVBoxLayout()

        # --- Campo existente: Código ---
        layout.addWidget(QLabel("Código:"))
        self.txt_codigo = QLineEdit(codigo)
        layout.addWidget(self.txt_codigo)

        # --- Campo existente: Descripción ---
        layout.addWidget(QLabel("Descripción:"))
        self.txt_descripcion = QLineEdit(desc)
        layout.addWidget(self.txt_descripcion)

        # --- Campo existente: Tipo ---
        layout.addWidget(QLabel("Tipo:"))
        self.txt_tipo = QComboBox()
        self.txt_tipo.addItems(["GASTO", "COSTO"])
        self.txt_tipo.setCurrentText(tipo)
        layout.addWidget(self.txt_tipo)

        # === NUEVO: Cuenta ===
        layout.addWidget(QLabel("Cuenta contable (opcional):"))
        self.txt_cuenta = QLineEdit(cuenta)
        self.txt_cuenta.setPlaceholderText("Ej: 5.1.1.001")
        layout.addWidget(self.txt_cuenta)

        # === NUEVO: Fecha de creación (solo lectura) ===
        if fecha_creacion:
            layout.addWidget(QLabel("Fecha de creación:"))
            lbl_fecha = QLabel(fecha_creacion)
            lbl_fecha.setStyleSheet("color: #555; font-style: italic;")
            lbl_fecha.setFrameStyle(QLabel.Shape.Panel | QLabel.Shadow.Sunken)
            layout.addWidget(lbl_fecha)

        # --- Botones ---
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
        nombre = self.txt_codigo.text().strip()
        if not nombre:
            raise ValueError("El código es obligatorio.")
        desc = self.txt_descripcion.text().strip()
        tipo = self.txt_tipo.currentText()
        cuenta = self.txt_cuenta.text().strip()  # Puede estar vacío
        return nombre, desc, tipo, cuenta


class FrmCategoria(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Categorías")
        self.resize(800, 400)
        self.init_ui()
        self.cargar_categorias()

    def init_ui(self):
        layout = QVBoxLayout()

        title = QLabel(" Gestión de Categorías ")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1a73e8; background: #f0f0f0; padding: 8px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Código", "Descripción", "Tipo"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        self.btn_nuevo = QPushButton("Nuevo")
        self.btn_nuevo.clicked.connect(self.nueva_categoria)
        self.btn_editar = QPushButton("Editar")
        self.btn_editar.clicked.connect(self.editar_categoria)
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_eliminar.clicked.connect(self.eliminar_categoria)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_nuevo)
        btn_layout.addWidget(self.btn_editar)
        btn_layout.addWidget(self.btn_eliminar)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def cargar_categorias(self):
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT cat_id, cat_codigo, cat_descripcion, cat_tipo, cat_cuenta, cat_fecha_creacion
                FROM ark_categorias ORDER BY cat_codigo
            """)
            categorias = cursor.fetchall()
            conn.close()

            self.table.setRowCount(0)
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels(["ID", "Código", "Descripción", "Tipo", "Cuenta", "Fecha Creación"])
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)

            for row_number, row_data in enumerate(categorias):
                self.table.insertRow(row_number)
                for col_number, data in enumerate(row_data):
                    item = QTableWidgetItem(str(data) if data is not None else "")
                    if col_number == 0 or col_number == 5:  # ID y Fecha → más estrechas
                        item.setFlags(item.flags() ^ Qt.ItemFlag.ItemIsEditable)
                    self.table.setItem(row_number, col_number, item)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar las categorías:\n{str(e)}")

    def nueva_categoria(self):
        dialog = CategoriaDialog()
        if dialog.exec() == dialog.DialogCode.Accepted:
            try:
                codigo, desc, tipo, cuenta = dialog.obtener_datos()
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO ark_categorias (cat_codigo, cat_descripcion, cat_tipo, cat_cuenta)
                    VALUES (?, ?, ?, ?)
                    """, (codigo, desc, tipo, cuenta))
                conn.commit()
                conn.close()
                self.cargar_categorias()
                QMessageBox.information(self, "Éxito", f"Categoría '{codigo}' agregada.")
            except ValueError as ve:
                QMessageBox.critical(self, "Error", str(ve))
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo guardar: {str(e)}")

    def editar_categoria(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione una categoría para editar.")
            return

        cat_id = int(self.table.item(selected, 0).text())
        codigo = self.table.item(selected, 1).text()
        desc = self.table.item(selected, 2).text() or ""
        tipo = self.table.item(selected, 3).text()
        cuenta = self.table.item(selected, 4).text() or ""
        fecha_creacion = self.table.item(selected, 5).text()

        dialog = CategoriaDialog(cat_id, codigo, desc, tipo, cuenta, fecha_creacion)
        if dialog.exec() == dialog.DialogCode.Accepted:
            try:
                # ✅ Recibe 4 valores
                nuevo_codigo, nueva_desc, nuevo_tipo, nueva_cuenta = dialog.obtener_datos()
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE ark_categorias
                    SET cat_codigo = ?, cat_descripcion = ?, cat_tipo = ?, cat_cuenta = ?
                    WHERE cat_id = ?
                """, (nuevo_codigo, nueva_desc, nuevo_tipo, nueva_cuenta, cat_id))
                conn.commit()
                conn.close()
                self.cargar_categorias()
                QMessageBox.information(self, "Éxito", "Categoría actualizada correctamente.")
            except ValueError as e:
                QMessageBox.critical(self, "Error", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo actualizar: {str(e)}")

    def eliminar_categoria(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione una categoría.")
            return

        cat_id = int(self.table.item(selected, 0).text())
        codigo = self.table.item(selected, 1).text()

        reply = QMessageBox.question(self, "Confirmar", f"¿Eliminar la categoría '{codigo}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ark_categorias WHERE cat_id = ?", (cat_id,))
                conn.commit()
                conn.close()
                self.cargar_categorias()
                QMessageBox.information(self, "Éxito", "Categoría eliminada.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo eliminar: {str(e)}")