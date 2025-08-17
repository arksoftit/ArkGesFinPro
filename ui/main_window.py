# ui/main_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QMenuBar, QToolBar, QStatusBar, QTabWidget,
    QWidget, QVBoxLayout, QLabel, QMessageBox, QFileDialog
)
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtCore import Qt
from database.db_manager import inicializar_db
from ui.forms.frm_categoria import FrmCategoria
from ui.forms.frm_conceptos import FrmConceptos
from ui.forms.frm_frecuencias import FrmFrecuencias
from ui.forms.frm_monedas import FrmMonedas



class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ark GesFinPro - Gestión Financiera de Proyectos")
        self.resize(1000, 700)
        # Centrar la ventana en la pantalla
        qr = self.frameGeometry()  # Rectángulo de la ventana
        cp = self.screen().availableGeometry().center()  # Centro de la pantalla
        qr.moveCenter(cp)
        self.move(qr.topLeft())

        # Widget central: contenedor principal con layout vertical
        central_widget = QWidget()
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        # Crear el QTabWidget para pestañas
        self.central_widget = QTabWidget()
        main_layout.addWidget(self.central_widget)

        # Añadir pestaña de bienvenida
        welcome_tab = QWidget()
        layout = QVBoxLayout()
        label = QLabel("Bienvenido a Ark GesFinPro\n\nGestiona los costos y utilidad de tus proyectos de implementación de software.")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        welcome_tab.setLayout(layout)
        self.central_widget.addTab(welcome_tab, "Inicio")

        # Añadir pie de página
        self.create_footer()

        # Crear menús, barras y acciones
        self.crear_menu()
        self.crear_barra_herramientas()
        self.crear_barra_estado()

        # Inicializar base de datos al iniciar
        inicializar_db()

    def crear_menu(self):
        menu_bar = self.menuBar()

        # === Menú Archivos ===
        menu_archivo = menu_bar.addMenu("Archivos")
        self.add_menu_action(
            menu_archivo, "Categorías", self.abrir_categorias,
            "Gestionar categorías de gastos (Alimentación, Transporte, etc.)"
        )
        self.add_menu_action(
            menu_archivo, "Conceptos", self.abrir_conceptos,
            "Registrar conceptos de gastos y costos asociados al proyecto"
        )
        self.add_menu_action(
            menu_archivo, "Clientes", self.abrir_clientes,
            "Registrar clientes asociados al proyecto"
        )
        # === Submenú Factores ===
        menu_factores = menu_archivo.addMenu("Factores")

        self.add_menu_action(menu_factores, "Frecuencias", self.abrir_frecuencias, "Gestionar frecuencias de pagos")
        self.add_menu_action(menu_factores, "Monedas", self.abrir_monedas, "Gestionar tipos de moneda")
        self.add_menu_action(menu_factores, "Variables", self.abrir_variables, "Registrar variables asociadas al proyecto")
        
        self.add_menu_action(
            menu_archivo, "Proyectos", self.abrir_proyectos,
            "Gestionar proyectos de implementación"
        )
        self.add_menu_action(
            menu_archivo, "Usuarios", self.abrir_usuarios,
            "Administrar usuarios del sistema"
        )
        menu_archivo.addSeparator()
        self.add_menu_action(
            menu_archivo, "Salir", self.close,
            "Cerrar la aplicación", QKeySequence.StandardKey.Quit
        )
        # === Menú Transacciones ===
        menu_transacciones = menu_bar.addMenu("Transacciones")
        self.add_menu_action(
            menu_transacciones, "Precálculos", self.precalculos,
            "Calcular costo por hora del implementador"
        )
        self.add_menu_action(
            menu_transacciones, "Estimaciones de Proyectos", self.estimaciones,
            "Estimar rentabilidad de un nuevo proyecto"
        )
        self.add_menu_action(
            menu_transacciones, "Planificación", self.planificacion,
            "Planificar tiempos y recursos"
        )

        # === Menú Informes ===
        menu_informes = menu_bar.addMenu("Informes")
        self.add_menu_action(
            menu_informes, "General de Categorías", self.informe_categorias
        )
        self.add_menu_action(
            menu_informes, "General de Gastos y Costos", self.informe_gastos
        )
        self.add_menu_action(
            menu_informes, "General de Proyectos", self.informe_proyectos
        )

        # === Menú Configuración ===
        menu_config = menu_bar.addMenu("Configuración")
        self.add_menu_action(
            menu_config, "Configuración Global", self.config_global
        )
        self.add_menu_action(
            menu_config, "Empresa", self.config_empresa
        )
        self.add_menu_action(
            menu_config, "Conexión a Base de Datos", self.config_db
        )
        self.add_menu_action(
            menu_config, "Auditorías", self.auditorias
        )
        self.add_menu_action(
            menu_config, "Acerca de...", self.show_about
        )
        menu_config.addSeparator()
        self.add_menu_action(
            menu_config, "Salir", self.close
        )

    def crear_barra_herramientas(self):
        toolbar = QToolBar("Herramientas rápidas")
        self.addToolBar(toolbar)
        self.add_toolbar_action(toolbar, "Proyectos", self.abrir_proyectos, "Gestionar proyectos")
        self.add_toolbar_action(toolbar, "Categorías", self.abrir_categorias, "Gestionar categorías")
        self.add_toolbar_action(toolbar, "Conceptos", self.abrir_conceptos, "Registrar conceptos")
        self.add_toolbar_action(toolbar, "Clientes", self.abrir_clientes, "Registrar clientes")
        self.add_toolbar_action(toolbar, "Variables", self.abrir_variables, "Registrar variables")
        self.add_toolbar_action(toolbar, "Informe", self.informe_proyectos, "Ver informe de proyectos")

    def crear_barra_estado(self):
        status_bar = self.statusBar()
        status_bar.showMessage("Listo. Base de datos lista.", 5000)
        status_bar.addPermanentWidget(QLabel(" 🛠️ Ark GesFinPro v1.0 "))

    def add_menu_action(self, menu, text, handler, tooltip=None, shortcut=None):
        action = QAction(text, self)
        if shortcut:
            action.setShortcut(shortcut)
        if tooltip:
            action.setToolTip(tooltip)
            action.setStatusTip(tooltip)
        action.triggered.connect(handler)
        menu.addAction(action)

    def add_toolbar_action(self, toolbar, text, handler, tooltip=None):
        action = QAction(text, self)
        if tooltip:
            action.setToolTip(tooltip)
            action.setStatusTip(tooltip)
        action.triggered.connect(handler)
        toolbar.addAction(action)

    def create_footer(self):
        """Crea el pie de página con información corporativa"""
        footer = QLabel()
        footer.setObjectName("footerLabel")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("""
            QLabel#footerLabel {
                background-color: #f0f0f0;
                color: #555;
                font-size: 10px;
                font-style: italic;
                padding: 8px;
                border-top: 1px solid #ccc;
            }
        """)
        footer.setText(
            "© 2025 Arksoft Integradores de Sistemas, C.A. RIF: J310994692 - Todos los derechos reservados\n"
            "Contacto: +58 424-3672111 | arksoft.sistemas@gmail.com"
        )
        # Añadir el footer al layout principal
        self.centralWidget().layout().addWidget(footer)

    def show_about(self):
        """Muestra el diálogo 'Acerca de'"""
        about_text = (
            "Ark GesFinPro - Gestión Financiera de Proyectos\n"
            "Versión: 1.0.0 (PyQt6)\n"
            "Desarrollado por: Arksoft Integradores de Sistemas, C.A.\n"
            "© 2025 Todos los derechos reservados\n\n"
            "Sistema para gestionar costos, utilidad y rentabilidad de proyectos de implementación de software."
        )
        QMessageBox.information(self, "Acerca de Ark GesFinPro", about_text)

    # === FUNCIONES DE NAVEGACIÓN ===
    def abrir_categorias(self):
        try:
            # Verificar si ya está abierto
            for i in range(self.central_widget.count()):
                widget = self.central_widget.widget(i)
                if isinstance(widget, FrmCategoria):
                    self.central_widget.setCurrentIndex(i)
                    return
            # Si no está abierto, créalo
            tab = FrmCategoria()
            self.central_widget.addTab(tab, "Categorías")
            self.central_widget.setCurrentWidget(tab)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo abrir el formulario de categorías:\n{str(e)}")
            import traceback
            traceback.print_exc()  # Muestra el error completo en la terminal

    def abrir_conceptos(self):
        try:
            # Verificar si ya está abierto
            for i in range(self.central_widget.count()):
                widget = self.central_widget.widget(i)
                if isinstance(widget, FrmConceptos):
                    self.central_widget.setCurrentIndex(i)
                    return
            # Si no está abierto, créalo
            tab = FrmConceptos()
            self.central_widget.addTab(tab, "Conceptos")
            self.central_widget.setCurrentWidget(tab)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo abrir el formulario de conceptos:\n{str(e)}")
            import traceback
            traceback.print_exc()  # Muestra el error completo en la terminal
        
    def abrir_clientes(self):
        QMessageBox.information(self, "Clientes", "Formulario para registrar clientes asociados al proyecto.")

    def abrir_variables(self):
        QMessageBox.information(self, "Variables", "Formulario para registrar variables asociadas al proyecto.")

    def abrir_frecuencias(self):
        try:
            # Verificar si ya está abierto
            for i in range(self.central_widget.count()):
                widget = self.central_widget.widget(i)
                if isinstance(widget, FrmFrecuencias):
                    self.central_widget.setCurrentIndex(i)
                    return
            # Si no está abierto, créalo
            tab = FrmFrecuencias()
            self.central_widget.addTab(tab, "Frecuencias")
            self.central_widget.setCurrentWidget(tab)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo abrir el formulario de frecuencias:\n{str(e)}")
            import traceback
            traceback.print_exc()  # Muestra el error completo en la terminal
        
    def abrir_monedas(self):
        try:
            # Verificar si ya está abierto
            for i in range(self.central_widget.count()):
                widget = self.central_widget.widget(i)
                if isinstance(widget, FrmMonedas):
                    self.central_widget.setCurrentIndex(i)
                    return
            # Si no está abierto, créalo
            tab = FrmMonedas()
            self.central_widget.addTab(tab, "Monedas")
            self.central_widget.setCurrentWidget(tab)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo abrir el formulario de monedas:\n{str(e)}")
            import traceback
            traceback.print_exc()

    def abrir_proyectos(self):
        QMessageBox.information(self, "Proyectos", "Gestión de proyectos de implementación.")

    def abrir_usuarios(self):
        QMessageBox.information(self, "Usuarios", "Gestión de usuarios del sistema.")

    def precalculos(self):
        QMessageBox.information(self, "Precálculos", "Módulo de cálculo del costo por hora del implementador.")

    def estimaciones(self):
        QMessageBox.information(self, "Estimaciones", "Estimación financiera de proyectos.")

    def planificacion(self):
        QMessageBox.information(self, "Planificación", "Planificación de tiempos y recursos.")

    def informe_categorias(self):
        QMessageBox.information(self, "Informe", "Informe general de categorías de gastos.")

    def informe_gastos(self):
        QMessageBox.information(self, "Informe", "Informe detallado de gastos y costos.")

    def informe_proyectos(self):
        QMessageBox.information(self, "Informe", "Informe de estado y rentabilidad de proyectos.")

    def config_global(self):
        QMessageBox.information(self, "Configuración", "Configuración global del sistema.")
        
    def config_empresa(self):
        QMessageBox.information(self, "Configuración", "Datos de la empresa.")

    def config_db(self):
        path, _ = QFileDialog.getOpenFileName(self, "Seleccionar base de datos", "", "SQLite Files (*.db *.sqlite)")
        if path:
            QMessageBox.information(self, "DB", f"Conexión a base de datos cambiada:\n{path}")

    def auditorias(self):
        QMessageBox.information(self, "Auditoría", "Visualización de registros de cambios y accesos.")