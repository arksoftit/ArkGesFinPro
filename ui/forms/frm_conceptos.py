# ui/forms/frm_conceptos.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLabel, QLineEdit, QHeaderView,
    QDialog, QComboBox, QDateEdit, QCheckBox, QGridLayout,
    QMessageBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6 import QtCore
from database.db_manager import conectar


class ConceptoDialog(QDialog):
    def __init__(self, con_id=None, categoria_id=0, descripcion="", status="Activo",
                 frecuencia_id=0, monto1=0.0, monto2=0.0, aplica_impuesto=False,
                 porcentaje_impuesto=0.0, fecha_inicio=None, fecha_fin=None,
                 factor_referencial=1.0, moneda_id=0):
        super().__init__()
        self.con_id = con_id
        self.setWindowTitle("Nuevo Concepto" if not con_id else "Editar Concepto")
        self.resize(600, 400)
        self.categorias = []
        self.frecuencias = []
        self.monedas = []
        self.init_data()
        self.init_ui(categoria_id, descripcion, status, frecuencia_id, monto1, monto2,
                     aplica_impuesto, porcentaje_impuesto, fecha_inicio, fecha_fin,
                     factor_referencial, moneda_id)

    def init_data(self):
        """Carga listas de categorías, frecuencias y monedas desde la DB"""
        try:
            conn = conectar()
            cursor = conn.cursor()

            cursor.execute("SELECT cat_id, cat_codigo FROM ark_categorias ORDER BY cat_codigo")
            self.categorias = cursor.fetchall()

            cursor.execute("SELECT frc_id, frc_descripcion FROM ark_frecuencias ORDER BY frc_descripcion")
            self.frecuencias = cursor.fetchall()

            cursor.execute("SELECT mon_id, mon_codigo, mon_simbolo FROM ark_monedas WHERE mon_status = 'Activo' ORDER BY mon_codigo")
            self.monedas = cursor.fetchall()

            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los datos: {str(e)}")

    def init_ui(self, categoria_id, descripcion, status, frecuencia_id, monto1, monto2,
                aplica_impuesto, porcentaje_impuesto, fecha_inicio, fecha_fin,
                factor_referencial, moneda_id):
        layout = QVBoxLayout()

        # Título
        title = QLabel("Datos del Concepto")
        title.setStyleSheet("font-weight: bold; font-size: 14px; color: #1a73e8;")
        layout.addWidget(title)

        # Grid de dos columnas
        grid = QGridLayout()

        row = 0

        # --- Fila 1: Categoría y Frecuencia ---
        grid.addWidget(QLabel("Categoría:"), row, 0)
        self.cmb_categoria = QComboBox()
        for cat_id, codigo in self.categorias:
            self.cmb_categoria.addItem(f"{codigo}", cat_id)
        if categoria_id:
            idx = self.cmb_categoria.findData(categoria_id)
            if idx >= 0:
                self.cmb_categoria.setCurrentIndex(idx)
        grid.addWidget(self.cmb_categoria, row, 1)

        grid.addWidget(QLabel("Frecuencia:"), row, 2)
        self.cmb_frecuencia = QComboBox()
        for frc_id, desc in self.frecuencias:
            self.cmb_frecuencia.addItem(desc, frc_id)
        if frecuencia_id:
            idx = self.cmb_frecuencia.findData(frecuencia_id)
            if idx >= 0:
                self.cmb_frecuencia.setCurrentIndex(idx)
        grid.addWidget(self.cmb_frecuencia, row, 3)
        row += 1

        # --- Fila 2: Descripción y Estado ---
        grid.addWidget(QLabel("Descripción:"), row, 0)
        self.txt_descripcion = QLineEdit(descripcion)
        grid.addWidget(self.txt_descripcion, row, 1)

        grid.addWidget(QLabel("Estado:"), row, 2)
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Activo", "Inactivo"])
        self.cmb_status.setCurrentText(status)
        grid.addWidget(self.cmb_status, row, 3)
        row += 1

        # --- Fila 3: Monto 1 y Monto 2 ---
        grid.addWidget(QLabel("Monto Concepto 1:"), row, 0)
        self.txt_monto1 = QLineEdit(str(monto1))
        self.txt_monto1.setPlaceholderText("0.00")
        grid.addWidget(self.txt_monto1, row, 1)

        grid.addWidget(QLabel("Monto Concepto 2:"), row, 2)
        self.txt_monto2 = QLineEdit(str(monto2))
        self.txt_monto2.setPlaceholderText("0.00")
        grid.addWidget(self.txt_monto2, row, 3)
        row += 1

        # --- Fila 4: Aplica Impuesto y Porcentaje ---
        grid.addWidget(QLabel("Aplica Impuesto:"), row, 0)
        self.chk_impuesto = QCheckBox()
        self.chk_impuesto.setChecked(aplica_impuesto)
        grid.addWidget(self.chk_impuesto, row, 1)

        grid.addWidget(QLabel("Porcentaje Impuesto:"), row, 2)
        self.txt_porcentaje = QLineEdit(str(porcentaje_impuesto))
        self.txt_porcentaje.setPlaceholderText("0.0")
        grid.addWidget(self.txt_porcentaje, row, 3)
        row += 1

        # --- Fila 5: Fecha Inicio y Fecha Fin ---
        grid.addWidget(QLabel("Fecha Inicio:"), row, 0)
        self.date_inicio = QDateEdit()
        self.date_inicio.setCalendarPopup(True)
        self.date_inicio.setDateRange(
            QDate(2000, 1, 1),
            QDate(2100, 12, 31)
        )
        if fecha_inicio:
            self.date_inicio.setDate(QDate.fromString(fecha_inicio, "yyyy-MM-dd"))
        else:
            self.date_inicio.setDate(QDate.currentDate())
        grid.addWidget(self.date_inicio, row, 1)

        grid.addWidget(QLabel("Fecha Fin:"), row, 2)
        self.date_fin = QDateEdit()
        self.date_fin.setCalendarPopup(True)
        self.date_fin.setDateRange(
            QDate(2000, 1, 1),
            QDate(2100, 12, 31)
        )
        if fecha_fin:
            self.date_fin.setDate(QDate.fromString(fecha_fin, "yyyy-MM-dd"))
        else:
            self.date_fin.setDate(QDate.currentDate())
        grid.addWidget(self.date_fin, row, 3)
        row += 1

        # --- Fila 6: Moneda y Factor Referencial ---
        grid.addWidget(QLabel("Moneda:"), row, 0)
        self.cmb_moneda = QComboBox()
        for mon_id, codigo, simbolo in self.monedas:
            self.cmb_moneda.addItem(f"{codigo} ({simbolo})", mon_id)
        if moneda_id:
            idx = self.cmb_moneda.findData(moneda_id)
            if idx >= 0:
                self.cmb_moneda.setCurrentIndex(idx)
        grid.addWidget(self.cmb_moneda, row, 1)

        grid.addWidget(QLabel("Factor Referencial:"), row, 2)
        self.txt_factor = QLineEdit(str(factor_referencial))
        self.txt_factor.setPlaceholderText("1.0")
        grid.addWidget(self.txt_factor, row, 3)
        row += 1

        layout.addLayout(grid)

        # Botones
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
        """Devuelve todos los datos del formulario"""
        descripcion = self.txt_descripcion.text().strip()
        if not descripcion:
            raise ValueError("La descripción es obligatoria.")

        try:
            monto1 = float(self.txt_monto1.text() or "0.0")
            monto2 = float(self.txt_monto2.text() or "0.0")
            porcentaje = float(self.txt_porcentaje.text() or "0.0")
            factor = float(self.txt_factor.text() or "1.0")
        except ValueError:
            raise ValueError("Los montos, porcentaje y factor deben ser números.")

        return {
            'categoria_id': self.cmb_categoria.currentData(),
            'descripcion': descripcion,
            'status': self.cmb_status.currentText(),
            'frecuencia_id': self.cmb_frecuencia.currentData(),
            'monto1': monto1,
            'monto2': monto2,
            'aplica_impuesto': self.chk_impuesto.isChecked(),
            'porcentaje_impuesto': porcentaje,
            'fecha_inicio': self.date_inicio.date().toString("yyyy-MM-dd"),
            'fecha_fin': self.date_fin.date().toString("yyyy-MM-dd"),
            'factor_referencial': factor,
            'moneda_id': self.cmb_moneda.currentData()
        }


class FrmConceptos(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestión de Conceptos")
        self.resize(1000, 500)
        self.init_ui()
        self.cargar_conceptos()

    def init_ui(self):
        layout = QVBoxLayout()

        title = QLabel(" Gestión de Conceptos ")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1a73e8; background: #f0f0f0; padding: 8px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Categoría", "Descripción", "Frecuencia", "Monto 1", "Monto 2", "Estado"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        self.btn_nuevo = QPushButton("Nuevo")
        self.btn_nuevo.clicked.connect(self.nuevo_concepto)
        self.btn_editar = QPushButton("Editar")
        self.btn_editar.clicked.connect(self.editar_concepto)
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_eliminar.clicked.connect(self.eliminar_concepto)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_nuevo)
        btn_layout.addWidget(self.btn_editar)
        btn_layout.addWidget(self.btn_eliminar)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def cargar_conceptos(self):
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.con_id, ca.cat_codigo, c.con_descripcion, f.frc_descripcion,
                       c.con_monto_concepto1, c.con_monto_concepto2, c.con_status
                FROM ark_conceptos c
                JOIN ark_categorias ca ON c.con_categoria_id = ca.cat_id
                JOIN ark_frecuencias f ON c.con_frecuencia_id = f.frc_id
                ORDER BY c.con_descripcion
            """)
            conceptos = cursor.fetchall()
            conn.close()

            self.table.setRowCount(0)
            for row_number, row_data in enumerate(conceptos):
                self.table.insertRow(row_number)
                for col_number, data in enumerate(row_data):
                    item = QTableWidgetItem(str(data))
                    self.table.setItem(row_number, col_number, item)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los conceptos:\n{str(e)}")

    def nuevo_concepto(self):
        dialog = ConceptoDialog()
        if dialog.exec() == dialog.DialogCode.Accepted:
            try:
                datos = dialog.obtener_datos()
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO ark_conceptos (
                        con_categoria_id, con_descripcion, con_status,
                        con_frecuencia_id, con_monto_concepto1, con_monto_concepto2,
                        con_aplica_impuesto, con_porcentaje_impuesto,
                        con_fecha_inicio, con_fecha_fin, con_factor_referencial, con_moneda_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    datos['categoria_id'], datos['descripcion'], datos['status'],
                    datos['frecuencia_id'], datos['monto1'], datos['monto2'],
                    datos['aplica_impuesto'], datos['porcentaje_impuesto'],
                    datos['fecha_inicio'], datos['fecha_fin'], datos['factor_referencial'],
                    datos['moneda_id']
                ))
                conn.commit()
                conn.close()
                self.cargar_conceptos()
                QMessageBox.information(self, "Éxito", "Concepto guardado correctamente.")
            except ValueError as ve:
                QMessageBox.critical(self, "Error", str(ve))
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo guardar: {str(e)}")

    def editar_concepto(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione un concepto para editar.")
            return

        con_id = int(self.table.item(selected, 0).text())
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT con_categoria_id, con_descripcion, con_status,
                       con_frecuencia_id, con_monto_concepto1, con_monto_concepto2,
                       con_aplica_impuesto, con_porcentaje_impuesto,
                       con_fecha_inicio, con_fecha_fin, con_factor_referencial, con_moneda_id
                FROM ark_conceptos WHERE con_id = ?
            """, (con_id,))
            row = cursor.fetchone()
            conn.close()

            if row:
                dialog = ConceptoDialog(
                    con_id=con_id,
                    categoria_id=row[0], descripcion=row[1], status=row[2],
                    frecuencia_id=row[3], monto1=row[4], monto2=row[5],
                    aplica_impuesto=bool(row[6]), porcentaje_impuesto=row[7],
                    fecha_inicio=row[8], fecha_fin=row[9],
                    factor_referencial=row[10], moneda_id=row[11]
                )
                if dialog.exec() == dialog.DialogCode.Accepted:
                    datos = dialog.obtener_datos()
                    conn = conectar()
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE ark_conceptos SET
                            con_categoria_id = ?, con_descripcion = ?, con_status = ?,
                            con_frecuencia_id = ?, con_monto_concepto1 = ?, con_monto_concepto2 = ?,
                            con_aplica_impuesto = ?, con_porcentaje_impuesto = ?,
                            con_fecha_inicio = ?, con_fecha_fin = ?,
                            con_factor_referencial = ?, con_moneda_id = ?
                        WHERE con_id = ?
                    """, (
                        datos['categoria_id'], datos['descripcion'], datos['status'],
                        datos['frecuencia_id'], datos['monto1'], datos['monto2'],
                        datos['aplica_impuesto'], datos['porcentaje_impuesto'],
                        datos['fecha_inicio'], datos['fecha_fin'], datos['factor_referencial'],
                        datos['moneda_id'], con_id
                    ))
                    conn.commit()
                    conn.close()
                    self.cargar_conceptos()
                    QMessageBox.information(self, "Éxito", "Concepto actualizado.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cargar el concepto: {str(e)}")

    def eliminar_concepto(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione un concepto para eliminar.")
            return

        con_id = int(self.table.item(selected, 0).text())
        descripcion = self.table.item(selected, 2).text()

        reply = QMessageBox.question(
            self, "Confirmar", f"¿Eliminar el concepto '{descripcion}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ark_conceptos WHERE con_id = ?", (con_id,))
                conn.commit()
                conn.close()
                self.cargar_conceptos()
                QMessageBox.information(self, "Éxito", "Concepto eliminado.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo eliminar: {str(e)}")