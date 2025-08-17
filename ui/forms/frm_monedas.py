# ui/forms/frm_monedas.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLabel, QLineEdit, QHeaderView,
    QDialog, QComboBox, QMessageBox
)
from PyQt6.QtCore import Qt
from database.db_manager import conectar


class MonedaDialog(QDialog):
    def __init__(self, mon_id=None, codigo="", descripcion="", status="Activo",
                 simbolo="", factor_cambio=1.0, factor_anterior=1.0,
                 fecha_ultima=None, fecha_actual_operacion=None):
        super().__init__()
        self.mon_id = mon_id
        self.setWindowTitle("Nueva Moneda" if not mon_id else "Editar Moneda")
        self.resize(400, 300)
        self.init_ui(codigo, descripcion, status, simbolo, factor_cambio,
                     factor_anterior, fecha_ultima, fecha_actual_operacion)

    def init_ui(self, codigo, descripcion, status, simbolo, factor_cambio,
                factor_anterior, fecha_ultima, fecha_actual_operacion):
        layout = QVBoxLayout()

        # Código
        layout.addWidget(QLabel("Código (ej: USD):"))
        self.txt_codigo = QLineEdit(codigo)
        layout.addWidget(self.txt_codigo)

        # Descripción
        layout.addWidget(QLabel("Descripción:"))
        self.txt_descripcion = QLineEdit(descripcion)
        layout.addWidget(self.txt_descripcion)

        # Estado
        layout.addWidget(QLabel("Estado:"))
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Activo", "Inactivo"])
        self.cmb_status.setCurrentText(status)
        layout.addWidget(self.cmb_status)

        # Símbolo
        layout.addWidget(QLabel("Símbolo (ej: $):"))
        self.txt_simbolo = QLineEdit(simbolo)
        layout.addWidget(self.txt_simbolo)

        # Factor de cambio
        layout.addWidget(QLabel("Factor de Cambio:"))
        self.txt_factor_cambio = QLineEdit(str(factor_cambio))
        layout.addWidget(self.txt_factor_cambio)

        # Factor anterior
        layout.addWidget(QLabel("Factor Anterior:"))
        self.txt_factor_anterior = QLineEdit(str(factor_anterior))
        layout.addWidget(self.txt_factor_anterior)

        # Fecha última
        layout.addWidget(QLabel("Fecha Última (YYYY-MM-DD):"))
        self.txt_fecha_ultima = QLineEdit(fecha_ultima or "")
        layout.addWidget(self.txt_fecha_ultima)

        # Fecha actual operación
        layout.addWidget(QLabel("Fecha Actual Operación (YYYY-MM-DD):"))
        self.txt_fecha_actual = QLineEdit(fecha_actual_operacion or "")
        layout.addWidget(self.txt_fecha_actual)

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
        codigo = self.txt_codigo.text().strip().upper()
        if not codigo:
            raise ValueError("El código es obligatorio.")
        if len(codigo) > 10:
            raise ValueError("El código no debe exceder 10 caracteres.")

        descripcion = self.txt_descripcion.text().strip()
        if not descripcion:
            raise ValueError("La descripción es obligatoria.")

        simbolo = self.txt_simbolo.text().strip()
        if not simbolo:
            raise ValueError("El símbolo es obligatorio.")

        try:
            factor_cambio = float(self.txt_factor_cambio.text().strip())
            if factor_cambio <= 0:
                raise ValueError("El factor de cambio debe ser mayor a 0.")
        except ValueError:
            raise ValueError("El factor de cambio debe ser un número válido.")

        try:
            factor_anterior = float(self.txt_factor_anterior.text().strip())
            if factor_anterior <= 0:
                raise ValueError("El factor anterior debe ser mayor a 0.")
        except ValueError:
            raise ValueError("El factor anterior debe ser un número válido.")

        fecha_ultima = self.txt_fecha_ultima.text().strip()
        if not fecha_ultima:
            raise ValueError("La fecha última es obligatoria.")

        fecha_actual = self.txt_fecha_actual.text().strip()
        if not fecha_actual:
            raise ValueError("La fecha actual de operación es obligatoria.")

        return {
            'codigo': codigo,
            'descripcion': descripcion,
            'status': self.cmb_status.currentText(),
            'simbolo': simbolo,
            'factor_cambio': factor_cambio,
            'factor_anterior': factor_anterior,
            'fecha_ultima': fecha_ultima,
            'fecha_actual': fecha_actual
        }


class FrmMonedas(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestión de Monedas")
        self.resize(900, 400)
        self.init_ui()
        self.cargar_datos()

    def init_ui(self):
        layout = QVBoxLayout()

        title = QLabel(" Gestión de Monedas ")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1a73e8; background: #f0f0f0; padding: 8px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Código", "Descripción", "Estado", "Símbolo",
            "Factor Cambio", "Factor Anterior", "Fecha Última"
        ])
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
            cursor.execute("""
                SELECT mon_id, mon_codigo, mon_descripcion, mon_status,
                       mon_simbolo, mon_factor_cambio, mon_factor_anterior,
                       mon_fecha_ultima
                FROM ark_monedas
                ORDER BY mon_status DESC, mon_codigo
            """)
            datos = cursor.fetchall()
            conn.close()

            self.table.setRowCount(0)
            for row_number, row_data in enumerate(datos):
                self.table.insertRow(row_number)
                for col_number, data in enumerate(row_data):
                    item = QTableWidgetItem(str(data) if data is not None else "")
                    self.table.setItem(row_number, col_number, item)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se cargaron las monedas:\n{str(e)}")

    def nuevo(self):
        dialog = MonedaDialog()
        if dialog.exec() == dialog.DialogCode.Accepted:
            try:
                datos = dialog.obtener_datos()
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO ark_monedas (
                        mon_codigo, mon_descripcion, mon_status,
                        mon_simbolo, mon_factor_cambio, mon_factor_anterior,
                        mon_fecha_ultima, mon_fecha_actual_operacion
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    datos['codigo'], datos['descripcion'], datos['status'],
                    datos['simbolo'], datos['factor_cambio'], datos['factor_anterior'],
                    datos['fecha_ultima'], datos['fecha_actual']
                ))
                conn.commit()
                conn.close()
                self.cargar_datos()
                QMessageBox.information(self, "Éxito", f"Moneda '{datos['codigo']}' agregada.")
            except ValueError as ve:
                QMessageBox.critical(self, "Error", str(ve))
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo guardar: {str(e)}")

    def editar(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione una moneda para editar.")
            return

        mon_id = int(self.table.item(selected, 0).text())
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT mon_codigo, mon_descripcion, mon_status,
                       mon_simbolo, mon_factor_cambio, mon_factor_anterior,
                       mon_fecha_ultima, mon_fecha_actual_operacion
                FROM ark_monedas WHERE mon_id = ?
            """, (mon_id,))
            row = cursor.fetchone()
            conn.close()

            if row:
                dialog = MonedaDialog(
                    mon_id=mon_id,
                    codigo=row[0], descripcion=row[1], status=row[2],
                    simbolo=row[3], factor_cambio=row[4], factor_anterior=row[5],
                    fecha_ultima=row[6], fecha_actual_operacion=row[7]
                )
                if dialog.exec() == dialog.DialogCode.Accepted:
                    datos = dialog.obtener_datos()
                    conn = conectar()
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE ark_monedas SET
                            mon_codigo = ?, mon_descripcion = ?, mon_status = ?,
                            mon_simbolo = ?, mon_factor_cambio = ?, mon_factor_anterior = ?,
                            mon_fecha_ultima = ?, mon_fecha_actual_operacion = ?
                        WHERE mon_id = ?
                    """, (
                        datos['codigo'], datos['descripcion'], datos['status'],
                        datos['simbolo'], datos['factor_cambio'], datos['factor_anterior'],
                        datos['fecha_ultima'], datos['fecha_actual'], mon_id
                    ))
                    conn.commit()
                    conn.close()
                    self.cargar_datos()
                    QMessageBox.information(self, "Éxito", "Moneda actualizada.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cargar la moneda: {str(e)}")

    def eliminar(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione una moneda para eliminar.")
            return

        mon_id = int(self.table.item(selected, 0).text())
        codigo = self.table.item(selected, 1).text()

        reply = QMessageBox.question(
            self, "Confirmar", f"¿Eliminar la moneda '{codigo}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ark_monedas WHERE mon_id = ?", (mon_id,))
                conn.commit()
                conn.close()
                self.cargar_datos()
                QMessageBox.information(self, "Éxito", "Moneda eliminada.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo eliminar: {str(e)}")