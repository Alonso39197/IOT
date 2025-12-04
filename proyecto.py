import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFormLayout, QFrame,
    QCalendarWidget, QTableWidget, QTableWidgetItem, QTimeEdit, QTextEdit, QDialog,
    QGroupBox, QInputDialog, QTabWidget, QDateEdit, QCheckBox, QComboBox, QScrollArea
)
from PySide6.QtCore import Qt, QDate, QTime
from datetime import datetime, timedelta
from PySide6.QtGui import QColor
from database_manager import DatabaseManager
from hardware_manager import HardwareManager


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('🏥 QuirIOT')
        self.setGeometry(400, 200, 500, 600)
        self.setStyleSheet("background-color: #ecf0f1;")
        
        # Variables de usuario
        self.usuario_email = ""
        self.es_admin = False
        self.db = DatabaseManager()
        self.usuario_id = 0
        
        # ⭐ NUEVO: Datos simulados para reservas
        self.reservas_temp = [
            {
                "id": 1,
                "usuario": "Dr. García",
                "fecha": "2025-11-28",
                "hora_inicio": "08:00",
                "hora_fin": "10:00",
                "motivo": "Cirugía cardiovascular"
            },
            {
                "id": 2,
                "usuario": "Dra. López",
                "fecha": "2025-11-28",
                "hora_inicio": "11:00",
                "hora_fin": "13:00",
                "motivo": "Cirugía ortopédica"
            },
            {
                "id": 3,
                "usuario": "Dr. Martínez",
                "fecha": "2025-11-29",
                "hora_inicio": "09:00",
                "hora_fin": "11:30",
                "motivo": "Cirugía general"
            }
        ]
        
        self.hardware = HardwareManager()
        self.hardware.temperatura_actualizada.connect(self.actualizar_temperatura_gui)
        self.hardware.humedad_actualizada.connect(self.actualizar_humedad_gui)
        self.hardware.co2_actualizado.connect(self.actualizar_co2_gui)
        self.hardware.estado_ventilador_actualizado.connect(self.sincronizar_estado_con_hardware)
        self.hardware.estado_led_actualizado.connect(self.sincronizar_estado_con_hardware)  # ✅ AQUÍ ESTÁ EL CAMBIO

        self.sistema_limpieza_activo = False
        self.mostrar_login()

    def mostrar_login(self):
        central_widget = QWidget(self)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(50, 50, 50, 50)
        
        # Título
        titulo = QLabel('🏥 QuirIOT')
        titulo.setFont(QFont('Arial', 36, QFont.Weight.Bold))
        titulo.setAlignment(Qt.AlignCenter)
        titulo.setStyleSheet('color: #2c3e50;')
        layout.addWidget(titulo)
        
        subtitulo = QLabel('Sistema de Gestión de Quirófanos')
        subtitulo.setFont(QFont('Arial', 12))
        subtitulo.setAlignment(Qt.AlignCenter)
        subtitulo.setStyleSheet('color: #7f8c8d;')
        layout.addWidget(subtitulo)
        
        layout.addSpacing(40)
        
        # Formulario
        form_widget = QWidget()
        form_widget.setMaximumWidth(400)
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # Email
        label_email = QLabel('📧 Email:')
        label_email.setFont(QFont('Arial', 11))
        label_email.setStyleSheet('color: black')
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText('usuario@hospital.com')
        self.input_email.setFixedHeight(40)
        self.input_email.setFont(QFont('Arial', 11))
        self.input_email.setReadOnly(False)
        self.input_email.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
                color: black;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        
        form_layout.addRow(label_email, self.input_email)
        
        # Contraseña
        label_password = QLabel('🔒 Contraseña:')
        label_password.setFont(QFont('Arial', 11))
        label_password.setStyleSheet('color: black')
        
        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText('••••••••')
        self.input_password.setEchoMode(QLineEdit.Password)
        self.input_password.setFixedHeight(40)
        self.input_password.setFont(QFont('Arial', 11))
        self.input_password.setReadOnly(False)
        self.input_password.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
                color: black;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.input_password.returnPressed.connect(self.hacer_login)
        
        form_layout.addRow(label_password, self.input_password)
        
        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, alignment=Qt.AlignCenter)
        
        layout.addSpacing(30)
        
        # Botón login
        btn_login = QPushButton('🔐 Iniciar Sesión')
        btn_login.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        btn_login.setFixedSize(400, 50)
        btn_login.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        btn_login.clicked.connect(self.hacer_login)
        layout.addWidget(btn_login, alignment=Qt.AlignCenter)
        
        layout.addSpacing(40)
        
        # Versión
        version = QLabel('Versión 1.0 - MVP')
        version.setFont(QFont('Arial', 9))
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet('color: #95a5a6;')
        layout.addWidget(version)
        
        layout.addStretch()
        
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)
        self.input_email.setFocus()

    def hacer_login(self):
        email = self.input_email.text().strip()
        password = self.input_password.text()
        
        if not email or not password:
            self.mostrar_error('Por favor complete todos los campos')
            return
        
        # ⭐ USAR DATABASE MANAGER
        usuario = self.db.login(email, password)
        
        if usuario:
            self.usuario_id = usuario['id']
            self.usuario_email = usuario['email']
            self.usuario_nombre = usuario['nombre']
            self.es_admin = usuario['es_admin']
            
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Information)
            msg.setWindowTitle('✅ Login Exitoso')
            msg.setText(f'Bienvenido {self.usuario_nombre}')
            msg.setStyleSheet(self.get_messagebox_style())
            msg.exec()
            
            self.mostrar_menu_principal()
        else:
            self.mostrar_error('Email o contraseña incorrectos')

    def mostrar_error(self, texto):
        """Helper para mostrar errores"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle('Campo Vacío')
        msg.setText(texto)
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()
    
    def get_messagebox_style(self):
        """Estilo unificado para MessageBox"""
        return """
            QLabel { 
                color: black; 
            }
            QPushButton {
                color: black;
                background-color: #e0e0e0;
                border: 1px solid #bdc3c7;
                padding: 5px 15px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #d0d0d0;
            }
        """

    #Aqui inicia la pantalla de inicio de sesion 

    def mostrar_menu_principal(self):
        self.hardware.detener()
        central_widget = QWidget(self)
        
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 20, 30, 30)
        main_layout.setSpacing(0)
        
        # ===== HEADER =====
        header_widget = QWidget()
        header_widget.setStyleSheet("""
            QWidget {
                background-color: #34495e;
                border-radius: 8px;
            }
        """)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(20, 15, 20, 15)
        
        # Título
        titulo_header = QLabel('🏥 QuirIOT - Menú Principal')
        titulo_header.setFont(QFont('Arial', 18, QFont.Weight.Bold))
        titulo_header.setStyleSheet('color: white;')
        header_layout.addWidget(titulo_header)
        
        header_layout.addStretch()
        
        # Botón cerrar sesión
        btn_cerrar = QPushButton('🚪 Cerrar Sesión')
        btn_cerrar.setFont(QFont('Arial', 10))
        btn_cerrar.setFixedSize(140, 35)
        btn_cerrar.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        btn_cerrar.clicked.connect(self.cerrar_sesion)
        header_layout.addWidget(btn_cerrar)
        
        header_widget.setLayout(header_layout)
        main_layout.addWidget(header_widget)
        
        # ===== LÍNEA SEPARADORA =====
        linea = QFrame()
        linea.setFrameShape(QFrame.HLine)
        linea.setFrameShadow(QFrame.Sunken)
        linea.setStyleSheet("background-color: #bdc3c7;")
        main_layout.addWidget(linea)
        
        main_layout.addSpacing(20)
        
        # ===== BIENVENIDA =====
        nombre_usuario = self.usuario_email.split('@')[0].capitalize()
        modo = " (Admin)" if self.es_admin else ""
        
        bienvenida = QLabel(f'Bienvenido {nombre_usuario}{modo}')
        bienvenida.setFont(QFont('Arial', 14))
        bienvenida.setAlignment(Qt.AlignCenter)
        bienvenida.setStyleSheet('color: #2c3e50;')
        main_layout.addWidget(bienvenida)
        
        main_layout.addSpacing(30)
        
        # ===== GRID DE BOTONES =====
        grid_layout = QGridLayout()
        grid_layout.setSpacing(15)
        
        # Botones (todos del mismo tamaño)
        btn_width = 250
        btn_height = 80
        
        # Fila 0
        btn_agenda = self.crear_boton_menu('📅 Gestión de Agenda', btn_width, btn_height, '#3498db')
        btn_agenda.clicked.connect(self.abrir_gestion_agenda)
        grid_layout.addWidget(btn_agenda, 0, 0)
        
        btn_limpieza = self.crear_boton_menu('🛡️ Control de Limpieza', btn_width, btn_height, '#2ecc71')
        btn_limpieza.clicked.connect(self.abrir_control_limpieza)
        grid_layout.addWidget(btn_limpieza, 0, 1)
        
        # Fila 1
        btn_monitoreo = self.crear_boton_menu('📊 Monitoreo en\nTiempo Real', btn_width, btn_height, '#9b59b6')
        btn_monitoreo.clicked.connect(self.abrir_monitoreo)
        grid_layout.addWidget(btn_monitoreo, 1, 0)
        
        btn_historicos = self.crear_boton_menu('📈 Históricos y\nReportes', btn_width, btn_height, '#e67e22')
        btn_historicos.clicked.connect(self.abrir_historicos)
        grid_layout.addWidget(btn_historicos, 1, 1)
        
        # Fila 2
        # ⭐ Botón Mantenimiento solo si es admin
        if self.es_admin:
            btn_mantenimiento = self.crear_boton_menu('⚙️ Mantenimiento\n(Admin)', btn_width, btn_height, '#e74c3c')
            btn_mantenimiento.clicked.connect(self.abrir_mantenimiento)
            grid_layout.addWidget(btn_mantenimiento, 2, 1)
        
        btn_ayuda = self.crear_boton_menu('❓ Ayuda y\nCapacitación', btn_width, btn_height, '#95a5a6')
        btn_ayuda.clicked.connect(self.abrir_ayuda)
        grid_layout.addWidget(btn_ayuda, 2, 0)
        
        main_layout.addLayout(grid_layout)
        main_layout.addStretch()
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
    
    def crear_boton_menu(self, texto, ancho, alto, color):
        """Helper para crear botones del menú"""
        btn = QPushButton(texto)
        btn.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        btn.setFixedSize(ancho, alto)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px;
            }}
            QPushButton:hover {{
                background-color: {self.oscurecer_color(color)};
            }}
        """)
        return btn
    
    def oscurecer_color(self, hex_color):
        """Oscurece un color hex para el hover"""
        colores = {
            '#3498db': '#2980b9',
            '#2ecc71': '#27ae60',
            '#9b59b6': '#8e44ad',
            '#e67e22': '#d35400',
            '#e74c3c': '#c0392b',
            '#95a5a6': '#7f8c8d'
        }
        return colores.get(hex_color, hex_color)
    
    def cerrar_sesion(self):
        """Cerrar sesión y volver al login"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Question)
        msg.setWindowTitle('Cerrar Sesión')
        msg.setText('¿Está seguro que desea cerrar sesión?')
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setDefaultButton(QMessageBox.No)
        
        # ⭐ APLICAR ESTILO para que el texto sea visible
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #ecf0f1;
            }
            QMessageBox QLabel {
                color: #2c3e50;
                font-size: 11pt;
                font-weight: bold;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:default {
                background-color: #e74c3c;
            }
            QPushButton:default:hover {
                background-color: #c0392b;
            }
        """)
        
        reply = msg.exec()
        
        if reply == QMessageBox.Yes:
            self.usuario_email = ""
            self.es_admin = False
            self.mostrar_login()

    
    #Aqui inicia las funcines de los botones
    
    def abrir_gestion_agenda(self):
        """Pantalla de gestión de agenda completa"""
        self.hardware.detener()
        central_widget = QWidget(self)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # ===== HEADER =====
        header = QLabel('📅 Gestión de Agenda de Cirugías')
        header.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        header.setStyleSheet('color: #2c3e50;')
        main_layout.addWidget(header)
        
        # ===== LÍNEA SEPARADORA =====
        linea = QFrame()
        linea.setFrameShape(QFrame.HLine)
        linea.setFrameShadow(QFrame.Sunken)
        main_layout.addWidget(linea)
        
        # ===== CONTENIDO PRINCIPAL (2 COLUMNAS) =====
        content_layout = QHBoxLayout()
        
        # COLUMNA IZQUIERDA: Calendario
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        
        label_cal = QLabel('📆 Seleccione una fecha:')
        label_cal.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        label_cal.setStyleSheet('color: black')
        left_layout.addWidget(label_cal)
        
        self.calendario = QCalendarWidget()
        self.calendario.setMinimumDate(QDate.currentDate())  # No fechas pasadas
        self.calendario.clicked.connect(self.actualizar_horarios)
        self.calendario.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        self.calendario.setStyleSheet("""
            QCalendarWidget {
                background-color: white;
                border: 2px solid #27F5A6;
                border-radius: 5px;

            }
            QCalendarWidget QTableView {
                selection-background-color: #27F5A6;
                color: black;
            }
            QCalendarWidget QAbstractItemView {
        border: 2px solid #3498db;  /* Cambia a azul */
        border-radius: 5px;
            }   
        """)
        left_layout.addWidget(self.calendario)
        
        left_panel.setLayout(left_layout)
        content_layout.addWidget(left_panel, 40)
        
        # COLUMNA DERECHA: Horarios del día
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        
        self.label_fecha_seleccionada = QLabel('📋 Horarios del: [Seleccione fecha]')
        self.label_fecha_seleccionada.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        right_layout.addWidget(self.label_fecha_seleccionada)
        
        # Tabla de horarios
        self.tabla_horarios = QTableWidget()
        self.tabla_horarios.setColumnCount(3)
        self.tabla_horarios.setHorizontalHeaderLabels(['Horario', 'Estado', 'Detalles'])
        self.tabla_horarios.setColumnWidth(0, 100)
        self.tabla_horarios.setColumnWidth(1, 100)
        self.tabla_horarios.setColumnWidth(2, 250)
        self.tabla_horarios.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
            QTableWidget::item {
                padding: 5px;
            }
        """)
        right_layout.addWidget(self.tabla_horarios)
        
        # Botón agendar
        btn_agendar = QPushButton('➕ Agendar Nueva Cirugía')
        btn_agendar.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        btn_agendar.setFixedHeight(45)
        btn_agendar.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        btn_agendar.clicked.connect(self.abrir_formulario_agendar)
        right_layout.addWidget(btn_agendar)
        
        right_panel.setLayout(right_layout)
        content_layout.addWidget(right_panel, 60)
        
        main_layout.addLayout(content_layout)
        
        # ===== BOTÓN VOLVER =====
        btn_volver = QPushButton('🔙 Volver al Menú Principal')
        btn_volver.setFixedHeight(40)
        btn_volver.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        btn_volver.clicked.connect(self.mostrar_menu_principal)
        main_layout.addWidget(btn_volver)
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
        
        # Cargar horarios de hoy por defecto
        self.actualizar_horarios(QDate.currentDate())


    # ============================================
    # FUNCIONES AUXILIARES (AGREGAR AL FINAL)
    # ============================================

    def actualizar_horarios(self, fecha):
        """Actualizar tabla de horarios según fecha seleccionada"""
        fecha_str = fecha.toString('yyyy-MM-dd')
        
        self.label_fecha_seleccionada.setText(f'📋 Horarios del: {fecha.toString("dddd, d MMMM yyyy")}')
        
        # Limpiar tabla
        self.tabla_horarios.setRowCount(0)
        
        # Obtener reservas de esta fecha
        reservas_dia = [r for r in self.reservas_temp if r["fecha"] == fecha_str]
        
        # Generar horarios de 7:00 a 20:00 (cada hora)
        hora_inicio = 7
        hora_fin = 20
        
        fila = 0
        for hora in range(hora_inicio, hora_fin):
            hora_str = f"{hora:02d}:00"
            hora_siguiente = f"{hora+1:02d}:00"
            
            self.tabla_horarios.insertRow(fila)
            
            # Columna 0: Horario
            item_horario = QTableWidgetItem(f"{hora_str} - {hora_siguiente}")
            item_horario.setTextAlignment(Qt.AlignCenter)
            self.tabla_horarios.setItem(fila, 0, item_horario)
            
            # Verificar si está ocupado
            ocupado = False
            detalle = ""
            
            for reserva in reservas_dia:
                hora_res_inicio = reserva["hora_inicio"]
                hora_res_fin = reserva["hora_fin"]
                
                # Si esta hora está dentro del rango de la reserva
                if hora_res_inicio <= hora_str < hora_res_fin:
                    ocupado = True
                    detalle = f"{reserva['usuario']}\n{reserva['motivo']}"
                    break
            
            # Columna 1: Estado
            if ocupado:
                item_estado = QTableWidgetItem('🔴 OCUPADO')
                item_estado.setBackground(QColor('#ffcccc'))
            else:
                item_estado = QTableWidgetItem('🟢 LIBRE')
                item_estado.setBackground(QColor('#ccffcc'))
            
            item_estado.setTextAlignment(Qt.AlignCenter)
            self.tabla_horarios.setItem(fila, 1, item_estado)
            
            # Columna 3: Detalles
            item_detalle = QTableWidgetItem(detalle if ocupado else 'Disponible para agendar')
            self.tabla_horarios.setItem(fila, 2, item_detalle)
            
            fila += 1


    def abrir_formulario_agendar(self):
        """Formulario para agendar nueva cirugía"""
        
        # Obtener fecha seleccionada del calendario
        fecha_seleccionada = self.calendario.selectedDate().toString('yyyy-MM-dd')
        
        # Crear diálogo
        dialogo = QDialog(self)
        dialogo.setWindowTitle('➕ Agendar Nueva Cirugía')
        dialogo.setFixedSize(450, 450)
        
        # ⭐ ESTILO COMPLETO DEL DIÁLOGO (fondo claro)
        dialogo.setStyleSheet("""
            QDialog {
                background-color: #ecf0f1;
            }
            QLabel {
                color: #2c3e50;
                background-color: transparent;
            }
            QLineEdit {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 8px;
            }
            QTimeEdit {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 8px;
            }
            QTimeEdit::drop-down {
                border: none;
            }
            QTextEdit {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        titulo = QLabel('📝 Complete los datos de la cirugía')
        titulo.setFont(QFont('Arial', 14, QFont.Weight.Bold))
        titulo.setStyleSheet('color: #2c3e50;')
        layout.addWidget(titulo)
        
        # Formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # ⭐ Labels con color negro explícito
        label_fecha = QLabel('📅 Fecha:')
        label_fecha.setStyleSheet('color: black; font-weight: bold;')
        
        # Fecha (solo lectura, ya seleccionada)
        input_fecha = QLineEdit(fecha_seleccionada)
        input_fecha.setReadOnly(True)
        input_fecha.setStyleSheet("""
            background-color: #d5dbdb; 
            color: black; 
            border: 1px solid #bdc3c7; 
            padding: 8px;
            border-radius: 5px;
        """)
        form_layout.addRow(label_fecha, input_fecha)
        
        # Hora inicio
        label_hora_inicio = QLabel('🕐 Hora Inicio:')
        label_hora_inicio.setStyleSheet('color: black; font-weight: bold;')
        
        input_hora_inicio = QTimeEdit()
        input_hora_inicio.setTime(QTime(8, 0))
        input_hora_inicio.setDisplayFormat('HH:mm')
        input_hora_inicio.setStyleSheet("""
            background-color: white; 
            color: black; 
            border: 2px solid #bdc3c7; 
            padding: 8px;
            border-radius: 5px;
        """)
        form_layout.addRow(label_hora_inicio, input_hora_inicio)
        
        # Hora fin
        label_hora_fin = QLabel('🕐 Hora Fin:')
        label_hora_fin.setStyleSheet('color: black; font-weight: bold;')
        
        input_hora_fin = QTimeEdit()
        input_hora_fin.setTime(QTime(10, 0))
        input_hora_fin.setDisplayFormat('HH:mm')
        input_hora_fin.setStyleSheet("""
            background-color: white; 
            color: black; 
            border: 2px solid #bdc3c7; 
            padding: 8px;
            border-radius: 5px;
        """)
        form_layout.addRow(label_hora_fin, input_hora_fin)
        
        # Motivo
        label_motivo = QLabel('📋 Motivo:')
        label_motivo.setStyleSheet('color: black; font-weight: bold;')
        
        input_motivo = QTextEdit()
        input_motivo.setPlaceholderText('Descripción de la cirugía...')
        input_motivo.setMaximumHeight(100)
        input_motivo.setStyleSheet("""
            background-color: white; 
            color: black; 
            border: 2px solid #bdc3c7; 
            border-radius: 5px; 
            padding: 8px;
        """)
        form_layout.addRow(label_motivo, input_motivo)
        
        layout.addLayout(form_layout)
        
        layout.addSpacing(10)
        
        # Botones
        btn_layout = QHBoxLayout()
        
        btn_cancelar = QPushButton('❌ Cancelar')
        btn_cancelar.setFixedHeight(40)
        btn_cancelar.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #7f8c8d; }
        """)
        btn_cancelar.clicked.connect(dialogo.reject)
        btn_layout.addWidget(btn_cancelar)
        
        btn_guardar = QPushButton('✅ Agendar Cirugía')
        btn_guardar.setFixedHeight(40)
        btn_guardar.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #27ae60; }
        """)
        btn_guardar.clicked.connect(lambda: self.guardar_reserva(
            dialogo,
            fecha_seleccionada,
            input_hora_inicio.time().toString('HH:mm'),
            input_hora_fin.time().toString('HH:mm'),
            input_motivo.toPlainText()
        ))
        btn_layout.addWidget(btn_guardar)
        
        layout.addLayout(btn_layout)
        
        dialogo.setLayout(layout)
        dialogo.exec()


    def guardar_reserva(self, dialogo, fecha, hora_inicio, hora_fin, motivo):
        """Guardar nueva reserva en base de datos"""
        
        # Validaciones
        if not motivo.strip():
            self.mostrar_error('Por favor ingrese el motivo de la cirugía')
            return
        
        if hora_inicio >= hora_fin:
            self.mostrar_error('La hora de inicio debe ser menor que la hora de fin')
            return
        
        # Verificar conflictos
        if self.hay_conflicto(fecha, hora_inicio, hora_fin):
            self.mostrar_error('⚠️ Conflicto de horario\n\nYa existe una cirugía agendada en ese horario.')
            return
        
        # ⭐ GUARDAR EN BASE DE DATOS PRIMERO
        fecha_inicio_completa = f"{fecha} {hora_inicio}:00"
        fecha_fin_completa = f"{fecha} {hora_fin}:00"

        exito = self.db.guardar_reserva(
            self.usuario_id,
            fecha_inicio_completa,
            fecha_fin_completa,
            motivo
        )

        if not exito:
            self.mostrar_error('❌ Error al guardar la reserva en la base de datos')
            return
        
        # ⭐ Guardar también en lista temporal (para mostrar en la interfaz)
        nueva_reserva = {
            "id": len(self.reservas_temp) + 1,
            "usuario": self.usuario_nombre,  # ← Usa usuario_nombre en vez de email
            "fecha": fecha,
            "hora_inicio": hora_inicio,
            "hora_fin": hora_fin,
            "motivo": motivo
        }
        
        self.reservas_temp.append(nueva_reserva)
        
        # Mensaje de éxito
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('✅ Cirugía Agendada')
        msg.setText('La cirugía ha sido agendada correctamente')
        msg.setInformativeText(
            f'📅 Fecha: {fecha}\n'
            f'🕐 Horario: {hora_inicio} - {hora_fin}\n'
            f'👤 Usuario: {self.usuario_nombre}\n'
            f'📋 Motivo: {motivo[:50]}{"..." if len(motivo) > 50 else ""}\n\n'
            f'✅ Guardado en base de datos'
        )
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()
        
        # Cerrar diálogo y actualizar tabla
        dialogo.accept()
        self.actualizar_horarios(self.calendario.selectedDate())


    def hay_conflicto(self, fecha, hora_inicio, hora_fin):
        """Verificar si hay conflicto de horarios"""
        
        reservas_dia = [r for r in self.reservas_temp if r["fecha"] == fecha]
        
        for reserva in reservas_dia:
            res_inicio = reserva["hora_inicio"]
            res_fin = reserva["hora_fin"]
            
            # Detectar solapamiento
            if not (hora_fin <= res_inicio or hora_inicio >= res_fin):
                return True  # Hay conflicto
        
        return False  # No hay conflicto
    
    def abrir_control_limpieza(self):
        """Pantalla dedicada al control del sistema de limpieza"""
        
        # ⭐ DETENER monitoreo de sensores
        self.hardware.detener()
        QTimer.singleShot(300, self.hardware.leer_sensores)
        
        central_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        
        # ========== HEADER ==========
        header = QLabel('🧹 Control de Sistema de Limpieza UV')
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            QLabel {
                background-color: #8e44ad;
                color: white;
                font-size: 18pt;
                font-weight: bold;
                padding: 20px;
                border-radius: 10px;
            }
        """)
        main_layout.addWidget(header)
        
        # ========== ESTADO DEL SISTEMA ==========
        self.label_estado_limpieza = QLabel('🔴 SISTEMA INACTIVO')
        self.label_estado_limpieza.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.label_estado_limpieza)
        
        # ========== INFORMACIÓN DEL SISTEMA ==========
        info_group = QWidget()
        info_layout = QVBoxLayout()
        
        info_title = QLabel('📋 Información del Sistema')
        info_title.setStyleSheet('font-size: 14pt; font-weight: bold; color: #2c3e50;')
        info_layout.addWidget(info_title)
        
        info_text = QLabel(
            '• El sistema de limpieza UV desinfecta el quirófano\n'
            '• Duración: 30 segundos automáticos\n'
            '• Incluye: LED UV + Ventilador de circulación\n'
            '• Solo administradores pueden activar/desactivar'
        )
        info_text.setStyleSheet('font-size: 11pt; color: #34495e; padding: 10px;')
        info_layout.addWidget(info_text)
        
        info_group.setLayout(info_layout)
        info_group.setStyleSheet("""
            QWidget {
                background-color: #ecf0f1;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        main_layout.addWidget(info_group)
        
        # ========== ESTADO DE ACTUADORES ==========
        actuadores_group = QWidget()
        actuadores_layout = QVBoxLayout()

        actuadores_title = QLabel('⚙️ Estado de Actuadores')
        actuadores_title.setStyleSheet('font-size: 14pt; font-weight: bold; color: #2c3e50;')
        actuadores_layout.addWidget(actuadores_title)

        # ⭐ LED UV con estilo inicial visible
        self.label_led_uv = QLabel('💡 LED UV: ⚪ APAGADO')
        self.label_led_uv.setAlignment(Qt.AlignCenter)
        self.label_led_uv.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                background-color: #f8f9fa;
                padding: 10px;
                border-radius: 5px;
                border: 2px solid #bdc3c7;
                font-size: 12pt;
                font-weight: bold;
            }
        """)
        actuadores_layout.addWidget(self.label_led_uv)

        # ⭐ Ventilador con estilo inicial visible
        self.label_ventilador = QLabel('🌀 Ventilador: ⚪ APAGADO')
        self.label_ventilador.setAlignment(Qt.AlignCenter)
        self.label_ventilador.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                background-color: #f8f9fa;
                padding: 10px;
                border-radius: 5px;
                border: 2px solid #bdc3c7;
                font-size: 12pt;
                font-weight: bold;
            }
        """)
        actuadores_layout.addWidget(self.label_ventilador)

        
        # ========== BOTONES DE CONTROL ==========
        if self.es_admin:
            # Panel informativo sobre el ciclo automático
            panel_info_ciclo = QWidget()
            panel_info_ciclo.setStyleSheet("""
                QWidget {
                    background-color: #fff3cd;
                    border: 2px solid #f39c12;
                    border-radius: 8px;
                    padding: 15px;
                }
            """)
            info_ciclo_layout = QVBoxLayout()
            
            titulo_info = QLabel("⚠️ Información Importante del Sistema")
            titulo_info.setFont(QFont('Arial', 12, QFont.Weight.Bold))
            titulo_info.setStyleSheet("color: #856404; background: transparent; border: none;")
            titulo_info.setAlignment(Qt.AlignCenter)
            info_ciclo_layout.addWidget(titulo_info)
            
            texto_info = QLabel(
                "• El ciclo de limpieza dura <b>30 segundos automáticos</b><br>"
                "• <b>No se puede cancelar</b> una vez iniciado (protocolo de seguridad médica)<br>"
                "• En caso de <b>emergencia</b>: usar botón físico rojo en la pared del quirófano"
            )
            texto_info.setWordWrap(True)
            texto_info.setStyleSheet("color: #856404; background: transparent; border: none; padding: 5px;")
            info_ciclo_layout.addWidget(texto_info)
            
            panel_info_ciclo.setLayout(info_ciclo_layout)
            main_layout.addWidget(panel_info_ciclo)
            
            # Solo botón de ACTIVAR (centrado y más grande)
            self.btn_activar_limpieza = QPushButton('✅ ACTIVAR SISTEMA DE LIMPIEZA')
            self.btn_activar_limpieza.setFixedHeight(60)
            self.btn_activar_limpieza.setStyleSheet("""
                QPushButton {
                    background-color: #27ae60;
                    color: white;
                    font-size: 14pt;
                    font-weight: bold;
                    padding: 15px;
                    border-radius: 10px;
                }
                QPushButton:hover {
                    background-color: #229954;
                }
                QPushButton:disabled {
                    background-color: #95a5a6;
                    color: #ecf0f1;
                }
            """)
            self.btn_activar_limpieza.clicked.connect(self.activar_sistema_limpieza)
            main_layout.addWidget(self.btn_activar_limpieza)

        else:
            advertencia = QLabel('⚠️ Solo los administradores pueden controlar el sistema')
            advertencia.setAlignment(Qt.AlignCenter)
            advertencia.setStyleSheet("""
                QLabel {
                    background-color: #f39c12;
                    color: white;
                    font-size: 12pt;
                    padding: 15px;
                    border-radius: 8px;
                }
            """)
            main_layout.addWidget(advertencia)
        
        # ========== BOTÓN REGRESAR ==========
        btn_regresar = QPushButton('← Regresar al Menú')
        btn_regresar.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                font-size: 12pt;
                padding: 12px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        btn_regresar.clicked.connect(self.mostrar_menu_principal)
        main_layout.addWidget(btn_regresar)
        
        main_layout.addStretch()
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
        
        # Actualizar estado inicial
        self.actualizar_estado_limpieza()

    def activar_sistema_limpieza(self):
        """Activar sistema de limpieza con hardware real"""
        
        # Verificar que sea admin
        if not self.es_admin:
            self.mostrar_error('⛔ Acceso Denegado\n\nSolo los administradores pueden activar el sistema.')
            return
        
        # Diálogo de confirmación
        msg_confirm = QMessageBox(self)
        msg_confirm.setIcon(QMessageBox.Question)
        msg_confirm.setWindowTitle('⚠️ Confirmar Activación')
        msg_confirm.setText('¿Está seguro que desea activar el sistema de limpieza?')
        msg_confirm.setInformativeText('Esta acción iniciará el proceso de desinfección UV y circulación de aire.')
        msg_confirm.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_confirm.setDefaultButton(QMessageBox.No)
        msg_confirm.setStyleSheet(self.get_messagebox_style())
        
        reply = msg_confirm.exec()
        
        if reply == QMessageBox.No:
            return
        
        # ⭐ PASO 1: ACTIVAR HARDWARE PRIMERO (NUEVO)
        print("🔄 Activando hardware...")
        exito_hw = self.hardware.activar_actuadores()
        
        if not exito_hw:
            self.mostrar_error('❌ Error al activar los actuadores físicos.\n\nVerifique la conexión con el NodeMCU.')
            return
        QTimer.singleShot(1000, self.hardware.leer_sensores)
        # ⭐ PASO 2: GUARDAR EN BASE DE DATOS (YA LO TIENES)
        print("💾 Guardando en base de datos...")
        exito_bd = self.db.activar_sistema(self.usuario_id)
        
        if not exito_bd:
            self.mostrar_error('❌ Error al activar en la base de datos.\n\nVerifique la conexión a MySQL.')
            # Nota: El hardware ya se activó, durará 30 segundos automáticamente
            return
        
        # ⭐ PASO 3: ACTUALIZAR UI (YA LO TIENES)
        self.sistema_limpieza_activo = True
        self.actualizar_estado_limpieza()
        
        # ⭐ PASO 4: MENSAJE DE ÉXITO (YA LO TIENES)
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('✅ Sistema Activado')
        msg.setText('El sistema de limpieza ha sido activado correctamente')
        msg.setInformativeText(
            '💡 LED UV y ventilador en funcionamiento (30 segundos automáticos).\n'
            '📝 Registro guardado en el sistema.\n'
            '🔌 Hardware conectado exitosamente.'
        )
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()


    def actualizar_estado_limpieza(self):
        """Actualizar interfaz según estado del sistema"""
        
        # ⭐ PROTECCIÓN: Verificar que los labels existan ANTES de usarlos
        if not hasattr(self, 'label_led_uv') or not hasattr(self, 'label_ventilador'):
            return  # Salir sin hacer nada si no existen
        
        # Verificar que no hayan sido eliminados
        try:
            # Usar el nombre correcto del label de estado
            label_estado = None
            if hasattr(self, 'label_estado_sistema'):
                label_estado = self.label_estado_sistema
            elif hasattr(self, 'label_estado_limpieza'):
                label_estado = self.label_estado_limpieza
            
            if self.sistema_limpieza_activo:
                # Sistema ACTIVO
                if label_estado:
                    label_estado.setText('🛡️ Sistema de Limpieza: ✅ ACTIVO')
                    label_estado.setStyleSheet("""
                        QLabel {
                            color: #27ae60;
                            background-color: #e8f8f5;
                            padding: 15px;
                            border-radius: 8px;
                            border: 2px solid #27ae60;
                        }
                    """)
                
                # LED UV encendido
                self.label_led_uv.setText('💡 LED UV: ✅ ENCENDIDO')
                self.label_led_uv.setStyleSheet("""
                    QLabel {
                        color: #8e44ad;
                        background-color: #f4ecf7;
                        padding: 10px;
                        border-radius: 5px;
                        border: 2px solid #8e44ad;
                    }
                """)
                
                # Ventilador encendido
                self.label_ventilador.setText('🌀 Ventilador: ✅ ENCENDIDO')
                self.label_ventilador.setStyleSheet("""
                    QLabel {
                        color: #3498db;
                        background-color: #ebf5fb;
                        padding: 10px;
                        border-radius: 5px;
                        border: 2px solid #3498db;
                    }
                """)
            else:
                # Sistema DESACTIVADO
                if label_estado:
                    label_estado.setText('🛡️ Sistema de Limpieza: ⚠️ DESACTIVADO')
                    label_estado.setStyleSheet("""
                        QLabel {
                            color: #e74c3c;
                            background-color: #ffebee;
                            padding: 15px;
                            border-radius: 8px;
                            border: 2px solid #e74c3c;
                        }
                    """)
                
                # LED UV apagado
                self.label_led_uv.setText('💡 LED UV: ⚪ APAGADO')
                self.label_led_uv.setStyleSheet("""
                    QLabel {
                        color: #95a5a6;
                        background-color: #f8f9fa;
                        padding: 10px;
                        border-radius: 5px;
                        border: 2px solid #bdc3c7;
                    }
                """)
                
                # Ventilador apagado
                self.label_ventilador.setText('🌀 Ventilador: ⚪ APAGADO')
                self.label_ventilador.setStyleSheet("""
                    QLabel {
                        color: #95a5a6;
                        background-color: #f8f9fa;
                        padding: 10px;
                        border-radius: 5px;
                        border: 2px solid #bdc3c7;
                    }
                """)
        
        except RuntimeError:
            # El widget ya fue eliminado, no hacer nada
            pass


        

    def abrir_monitoreo(self):
        """Pantalla de monitoreo en tiempo real"""
        # ⭐ Widget contenedor del contenido
        content_widget = QWidget()
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        # ===== HEADER =====
        header_layout = QHBoxLayout()
        
        header = QLabel('📊 Monitoreo en Tiempo Real')
        header.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        header.setStyleSheet('color: #2c3e50;')
        header_layout.addWidget(header)
        
        header_layout.addStretch()
        
        # Indicador de actualización
        self.label_actualizacion = QLabel('🔄 Actualizando...')
        self.label_actualizacion.setFont(QFont('Arial', 10))
        self.label_actualizacion.setStyleSheet('color: #7f8c8d;')
        header_layout.addWidget(self.label_actualizacion)
        
        main_layout.addLayout(header_layout)
        
        # ===== LÍNEA SEPARADORA =====
        linea = QFrame()
        linea.setFrameShape(QFrame.HLine)
        linea.setFrameShadow(QFrame.Sunken)
        main_layout.addWidget(linea)
        
        main_layout.addSpacing(20)
        
        # ===== CONTENIDO EN 2 COLUMNAS =====
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # ===== COLUMNA IZQUIERDA: SENSORES =====
        panel_sensores = QGroupBox('📡 Sensores Ambientales')
        panel_sensores.setFont(QFont('Arial', 14, QFont.Weight.Bold))
        panel_sensores.setStyleSheet("""
            QGroupBox {
                border: 3px solid #3498db;
                border-radius: 10px;
                margin-top: 15px;
                padding: 25px;
                background-color: white;
            }
            QGroupBox::title {
                color: #3498db;
            }
        """)
        
        sensores_layout = QVBoxLayout()
        sensores_layout.setSpacing(25)
        
        # Temperatura
        temp_container = QWidget()
        temp_container.setStyleSheet("""
            QWidget {
                background-color: #fff3e0;
                border: 2px solid #ff9800;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        temp_layout = QVBoxLayout()
        temp_layout.setSpacing(10)
        
        temp_titulo = QLabel('🌡️ Temperatura')
        temp_titulo.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        temp_titulo.setStyleSheet('color: #e65100; background: transparent; border: none; padding: 0;')
        temp_layout.addWidget(temp_titulo)
        
        self.label_temp_valor = QLabel('23.5°C')
        self.label_temp_valor.setFont(QFont('Arial', 32, QFont.Weight.Bold))
        self.label_temp_valor.setAlignment(Qt.AlignCenter)
        self.label_temp_valor.setStyleSheet('color: #ff9800; background: transparent; border: none; padding: 0;')
        temp_layout.addWidget(self.label_temp_valor)
        
        self.label_temp_estado = QLabel('🟢 Normal (Rango: 20-24°C)')
        self.label_temp_estado.setFont(QFont('Arial', 10))
        self.label_temp_estado.setAlignment(Qt.AlignCenter)
        self.label_temp_estado.setStyleSheet('color: #2e7d32; background: transparent; border: none; padding: 0;')
        temp_layout.addWidget(self.label_temp_estado)
        
        temp_container.setLayout(temp_layout)
        sensores_layout.addWidget(temp_container)
        
        # Humedad
        hum_container = QWidget()
        hum_container.setStyleSheet("""
            QWidget {
                background-color: #e3f2fd;
                border: 2px solid #2196f3;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        hum_layout = QVBoxLayout()
        hum_layout.setSpacing(10)
        
        hum_titulo = QLabel('💧 Humedad')
        hum_titulo.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        hum_titulo.setStyleSheet('color: #0d47a1; background: transparent; border: none; padding: 0;')
        hum_layout.addWidget(hum_titulo)
        
        self.label_hum_valor = QLabel('55%')
        self.label_hum_valor.setFont(QFont('Arial', 32, QFont.Weight.Bold))
        self.label_hum_valor.setAlignment(Qt.AlignCenter)
        self.label_hum_valor.setStyleSheet('color: #2196f3; background: transparent; border: none; padding: 0;')
        hum_layout.addWidget(self.label_hum_valor)
        
        self.label_hum_estado = QLabel('🟢 Normal (Rango: 40-60%)')
        self.label_hum_estado.setFont(QFont('Arial', 10))
        self.label_hum_estado.setAlignment(Qt.AlignCenter)
        self.label_hum_estado.setStyleSheet('color: #2e7d32; background: transparent; border: none; padding: 0;')
        hum_layout.addWidget(self.label_hum_estado)
        
        hum_container.setLayout(hum_layout)
        sensores_layout.addWidget(hum_container)
        
        # Calidad de Aire
        co2_container = QWidget()
        co2_container.setStyleSheet("""
            QWidget {
                background-color: #f3e5f5;
                border: 2px solid #9c27b0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        co2_layout = QVBoxLayout()
        co2_layout.setSpacing(10)
        
        co2_titulo = QLabel('💨 Calidad de Aire (CO2)')
        co2_titulo.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        co2_titulo.setStyleSheet('color: #4a148c; background: transparent; border: none; padding: 0;')
        co2_layout.addWidget(co2_titulo)
        
        self.label_co2_valor = QLabel('450 ppm')
        self.label_co2_valor.setFont(QFont('Arial', 32, QFont.Weight.Bold))
        self.label_co2_valor.setAlignment(Qt.AlignCenter)
        self.label_co2_valor.setStyleSheet('color: #9c27b0; background: transparent; border: none; padding: 0;')
        co2_layout.addWidget(self.label_co2_valor)
        
        self.label_co2_estado = QLabel('🟢 Excelente (< 600 ppm)')
        self.label_co2_estado.setFont(QFont('Arial', 10))
        self.label_co2_estado.setAlignment(Qt.AlignCenter)
        self.label_co2_estado.setStyleSheet('color: #2e7d32; background: transparent; border: none; padding: 0;')
        co2_layout.addWidget(self.label_co2_estado)
        
        co2_container.setLayout(co2_layout)
        sensores_layout.addWidget(co2_container)
        
        sensores_layout.addStretch()
        panel_sensores.setLayout(sensores_layout)
        content_layout.addWidget(panel_sensores, 50)
        
        # ===== COLUMNA DERECHA: ESTADO SISTEMA =====
        right_column = QVBoxLayout()
        right_column.setSpacing(20)
        
        # Panel estado del sistema
        panel_sistema = QGroupBox('🛡️ Sistema de Limpieza')
        panel_sistema.setFont(QFont('Arial', 14, QFont.Weight.Bold))
        panel_sistema.setStyleSheet("""
            QGroupBox {
                border: 3px solid #2ecc71;
                border-radius: 10px;
                margin-top: 15px;
                padding: 20px;
                background-color: white;
            }
            QGroupBox::title {
                color: #2ecc71;
            }
        """)
        
        sistema_layout = QVBoxLayout()
        sistema_layout.setSpacing(15)
        
        self.label_sistema_estado = QLabel('⚠️ DESACTIVADO')
        self.label_sistema_estado.setFont(QFont('Arial', 18, QFont.Weight.Bold))
        self.label_sistema_estado.setAlignment(Qt.AlignCenter)
        self.label_sistema_estado.setMinimumHeight(60)
        self.label_sistema_estado.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                background-color: #ffebee;
                border: 2px solid #e74c3c;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        sistema_layout.addWidget(self.label_sistema_estado)
        
        # Actuadores
        self.label_led_monitoreo = QLabel('💡 LED UV: APAGADO')
        self.label_led_monitoreo.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        self.label_led_monitoreo.setAlignment(Qt.AlignCenter)
        self.label_led_monitoreo.setMinimumHeight(45)
        self.label_led_monitoreo.setStyleSheet("""
            QLabel {
                color: #95a5a6;
                background-color: #f8f9fa;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        sistema_layout.addWidget(self.label_led_monitoreo)
        
        self.label_vent_monitoreo = QLabel('🌀 Ventilador: APAGADO')
        self.label_vent_monitoreo.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        self.label_vent_monitoreo.setAlignment(Qt.AlignCenter)
        self.label_vent_monitoreo.setMinimumHeight(45)
        self.label_vent_monitoreo.setStyleSheet("""
            QLabel {
                color: #95a5a6;
                background-color: #f8f9fa;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        sistema_layout.addWidget(self.label_vent_monitoreo)
        
        panel_sistema.setLayout(sistema_layout)
        right_column.addWidget(panel_sistema)
        
        # Panel de alertas
        panel_alertas = QGroupBox('⚠️ Alertas y Notificaciones')
        panel_alertas.setFont(QFont('Arial', 13, QFont.Weight.Bold))
        panel_alertas.setStyleSheet("""
            QGroupBox {
                border: 3px solid #f39c12;
                border-radius: 10px;
                margin-top: 15px;
                padding: 20px;
                background-color: white;
            }
            QGroupBox::title {
                color: #f39c12;
            }
        """)
        
        alertas_layout = QVBoxLayout()
        
        self.text_alertas = QTextEdit()
        self.text_alertas.setReadOnly(True)
        self.text_alertas.setMinimumHeight(200)
        self.text_alertas.setStyleSheet("""
            QTextEdit {
                background-color: #fffaf0;
                color: #2c3e50;
                border: 2px solid #f39c12;
                border-radius: 5px;
                padding: 10px;
                font-family: 'Courier New', monospace;
                font-size: 10pt;
            }
        """)
        self.text_alertas.setText('[Sistema] Sin alertas activas\n[Sistema] Monitoreo en tiempo real iniciado')
        alertas_layout.addWidget(self.text_alertas)
        
        panel_alertas.setLayout(alertas_layout)
        right_column.addWidget(panel_alertas)
        
        right_column.addStretch()
        content_layout.addLayout(right_column, 50)
        
        main_layout.addLayout(content_layout)
        
        main_layout.addSpacing(20)
        
        # ===== BOTÓN VOLVER =====
        btn_volver = QPushButton('🔙 Volver al Menú Principal')
        btn_volver.setFixedHeight(45)
        btn_volver.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        btn_volver.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        btn_volver.clicked.connect(self.mostrar_menu_principal)
        main_layout.addWidget(btn_volver)
        
        # ⭐ Aplicar layout al content_widget
        content_widget.setLayout(main_layout)
        
        # ⭐ NUEVO: Envolver en QScrollArea
        scroll_area = QScrollArea()
        scroll_area.setWidget(content_widget)
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #ecf0f1;
            }
            QScrollBar:vertical {
                width: 12px;
                background-color: #ecf0f1;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #95a5a6;
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #7f8c8d;
            }
        """)
        
        # ⭐ Establecer el scroll como central widget
        self.setCentralWidget(scroll_area)
        
        # ⭐ Sincronizar con el estado actual del sistema de limpieza
        self.actualizar_monitoreo_sistema()

        # ⭐ Iniciar hardware
        self.hardware.iniciar()
        QTimer.singleShot(500, self.hardware.leer_sensores)



    # ===== FUNCIÓN AUXILIAR =====

    def actualizar_monitoreo_sistema(self):
        """Actualizar estado del sistema en monitoreo"""
        if hasattr(self, 'sistema_limpieza_activo') and self.sistema_limpieza_activo:
            # Sistema ACTIVO
            self.label_sistema_estado.setText('✅ ACTIVO')
            self.label_sistema_estado.setStyleSheet("""
                QLabel {
                    color: #27ae60;
                    background-color: #e8f8f5;
                    border: 2px solid #27ae60;
                    border-radius: 8px;
                    padding: 15px;
                }
            """)
            
            self.label_led_monitoreo.setText('💡 LED UV: ✅ ENCENDIDO')
            self.label_led_monitoreo.setStyleSheet("""
                QLabel {
                    color: #8e44ad;
                    background-color: #f4ecf7;
                    border: 2px solid #8e44ad;
                    border-radius: 5px;
                    padding: 10px;
                }
            """)
            
            self.label_vent_monitoreo.setText('🌀 Ventilador: ✅ ENCENDIDO')
            self.label_vent_monitoreo.setStyleSheet("""
                QLabel {
                    color: #3498db;
                    background-color: #ebf5fb;
                    border: 2px solid #3498db;
                    border-radius: 5px;
                    padding: 10px;
                }
            """)
        else:
            # Sistema DESACTIVADO
            self.label_sistema_estado.setText('⚠️ DESACTIVADO')
            self.label_sistema_estado.setStyleSheet("""
                QLabel {
                    color: #e74c3c;
                    background-color: #ffebee;
                    border: 2px solid #e74c3c;
                    border-radius: 8px;
                    padding: 15px;
                }
            """)
            
            self.label_led_monitoreo.setText('💡 LED UV: ⚪ APAGADO')
            self.label_led_monitoreo.setStyleSheet("""
                QLabel {
                    color: #95a5a6;
                    background-color: #f8f9fa;
                    border: 2px solid #bdc3c7;
                    border-radius: 5px;
                    padding: 10px;
                }
            """)
            
            self.label_vent_monitoreo.setText('🌀 Ventilador: ⚪ APAGADO')
            self.label_vent_monitoreo.setStyleSheet("""
                QLabel {
                    color: #95a5a6;
                    background-color: #f8f9fa;
                    border: 2px solid #bdc3c7;
                    border-radius: 5px;
                    padding: 10px;
                }
            """)

    
    def abrir_historicos(self):
        """Pantalla de históricos y reportes"""
        central_widget = QWidget(self)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        # ===== HEADER =====
        header = QLabel('📈 Históricos y Reportes')
        header.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        header.setStyleSheet('color: #2c3e50;')
        main_layout.addWidget(header)
        
        # ===== LÍNEA SEPARADORA =====
        linea = QFrame()
        linea.setFrameShape(QFrame.HLine)
        linea.setFrameShadow(QFrame.Sunken)
        main_layout.addWidget(linea)
        
        main_layout.addSpacing(20)
        
        # ===== TABS =====
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 2px solid #3498db;
                border-radius: 5px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #ecf0f1;
                color: #2c3e50;
                padding: 12px 30px;
                margin-right: 5px;
                border: 2px solid #bdc3c7;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
                color: white;
                border-color: #3498db;
            }
            QTabBar::tab:hover:!selected {
                background-color: #d5dbdb;
            }
        """)
        
        # ===== TAB 1: CONDICIONES AMBIENTALES =====
        tab_ambientales = QWidget()
        tab_ambientales.setStyleSheet("background-color: white;")
        layout_ambientales = QVBoxLayout()
        layout_ambientales.setContentsMargins(20, 20, 20, 20)
        layout_ambientales.setSpacing(15)
        
        # Filtros
        filtros_amb = QGroupBox('🔍 Filtros de Búsqueda')
        filtros_amb.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        filtros_amb.setStyleSheet("""
            QGroupBox {
                border: 2px solid #95a5a6;
                border-radius: 5px;
                margin-top: 10px;
                padding: 15px;
                background-color: #f8f9fa;
            }
            QGroupBox::title {
                color: #2c3e50;
            }
        """)
        
        filtros_amb_layout = QHBoxLayout()
        
        # Fecha inicio
        label_fecha_inicio_amb = QLabel('📅 Fecha Inicio:')
        label_fecha_inicio_amb.setStyleSheet('color: black; font-weight: bold;')
        filtros_amb_layout.addWidget(label_fecha_inicio_amb)
        
        self.date_inicio_amb = QDateEdit()
        self.date_inicio_amb.setDate(QDate.currentDate().addDays(-30))
        self.date_inicio_amb.setCalendarPopup(True)
        self.date_inicio_amb.setDisplayFormat('dd/MM/yyyy')
        self.date_inicio_amb.setStyleSheet("""
            QDateEdit {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        filtros_amb_layout.addWidget(self.date_inicio_amb)
        
        # Fecha fin
        label_fecha_fin_amb = QLabel('📅 Fecha Fin:')
        label_fecha_fin_amb.setStyleSheet('color: black; font-weight: bold;')
        filtros_amb_layout.addWidget(label_fecha_fin_amb)
        
        self.date_fin_amb = QDateEdit()
        self.date_fin_amb.setDate(QDate.currentDate())
        self.date_fin_amb.setCalendarPopup(True)
        self.date_fin_amb.setDisplayFormat('dd/MM/yyyy')
        self.date_fin_amb.setStyleSheet("""
            QDateEdit {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        filtros_amb_layout.addWidget(self.date_fin_amb)
        
        # Botón buscar
        btn_buscar_amb = QPushButton('🔍 Buscar')
        btn_buscar_amb.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_buscar_amb.clicked.connect(self.buscar_historico_ambiental)
        filtros_amb_layout.addWidget(btn_buscar_amb)
        
        filtros_amb_layout.addStretch()
        
        # Botón exportar
        btn_exportar_amb = QPushButton('📥 Exportar CSV')
        btn_exportar_amb.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        btn_exportar_amb.clicked.connect(self.exportar_ambiental)
        filtros_amb_layout.addWidget(btn_exportar_amb)
        
        filtros_amb.setLayout(filtros_amb_layout)
        layout_ambientales.addWidget(filtros_amb)
        
        # Tabla
        self.tabla_ambientales = QTableWidget()
        self.tabla_ambientales.setColumnCount(4)
        self.tabla_ambientales.setHorizontalHeaderLabels([
            'Fecha y Hora', 'Temperatura (°C)', 'Humedad (%)', 'CO2 (ppm)'
        ])
        self.tabla_ambientales.horizontalHeader().setStretchLastSection(True)
        self.tabla_ambientales.setAlternatingRowColors(True)
        self.tabla_ambientales.setStyleSheet("""
            QTableWidget {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                gridline-color: #ecf0f1;
            }
            QTableWidget::item {
                padding: 5px;
                color: black;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
            QTableWidget::item:alternate {
                background-color: #f8f9fa;
            }
        """)
        layout_ambientales.addWidget(self.tabla_ambientales)
        
        tab_ambientales.setLayout(layout_ambientales)
        tabs.addTab(tab_ambientales, '🌡️ Condiciones Ambientales')
        
        # ===== TAB 2: ACTIVACIONES DEL SISTEMA =====
        tab_sistema = QWidget()
        tab_sistema.setStyleSheet("background-color: white;")
        layout_sistema = QVBoxLayout()
        layout_sistema.setContentsMargins(20, 20, 20, 20)
        layout_sistema.setSpacing(15)
        
        # Filtros
        filtros_sis = QGroupBox('🔍 Filtros de Búsqueda')
        filtros_sis.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        filtros_sis.setStyleSheet("""
            QGroupBox {
                border: 2px solid #95a5a6;
                border-radius: 5px;
                margin-top: 10px;
                padding: 15px;
                background-color: #f8f9fa;
            }
            QGroupBox::title {
                color: #2c3e50;
            }
        """)
        
        filtros_sis_layout = QHBoxLayout()
        
        # Fecha inicio
        label_fecha_inicio_sis = QLabel('📅 Fecha Inicio:')
        label_fecha_inicio_sis.setStyleSheet('color: black; font-weight: bold;')
        filtros_sis_layout.addWidget(label_fecha_inicio_sis)
        
        self.date_inicio_sis = QDateEdit()
        self.date_inicio_sis.setDate(QDate.currentDate().addDays(-30))
        self.date_inicio_sis.setCalendarPopup(True)
        self.date_inicio_sis.setDisplayFormat('dd/MM/yyyy')
        self.date_inicio_sis.setStyleSheet("""
            QDateEdit {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        filtros_sis_layout.addWidget(self.date_inicio_sis)
        
        # Fecha fin
        label_fecha_fin_sis = QLabel('📅 Fecha Fin:')
        label_fecha_fin_sis.setStyleSheet('color: black; font-weight: bold;')
        filtros_sis_layout.addWidget(label_fecha_fin_sis)
        
        self.date_fin_sis = QDateEdit()
        self.date_fin_sis.setDate(QDate.currentDate())
        self.date_fin_sis.setCalendarPopup(True)
        self.date_fin_sis.setDisplayFormat('dd/MM/yyyy')
        self.date_fin_sis.setStyleSheet("""
            QDateEdit {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        filtros_sis_layout.addWidget(self.date_fin_sis)
        
        # Botón buscar
        btn_buscar_sis = QPushButton('🔍 Buscar')
        btn_buscar_sis.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_buscar_sis.clicked.connect(self.buscar_historico_sistema)
        filtros_sis_layout.addWidget(btn_buscar_sis)
        
        filtros_sis_layout.addStretch()
        
        # Botón exportar
        btn_exportar_sis = QPushButton('📥 Exportar CSV')
        btn_exportar_sis.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        btn_exportar_sis.clicked.connect(self.exportar_sistema)
        filtros_sis_layout.addWidget(btn_exportar_sis)
        
        filtros_sis.setLayout(filtros_sis_layout)
        layout_sistema.addWidget(filtros_sis)
        
        # Tabla
        self.tabla_sistema = QTableWidget()
        self.tabla_sistema.setColumnCount(6)
        self.tabla_sistema.setHorizontalHeaderLabels([
            'Fecha y Hora', 'Acción', 'Usuario', 'Temp (°C)', 'Hum (%)', 'Razón'
        ])
        self.tabla_sistema.horizontalHeader().setStretchLastSection(True)
        self.tabla_sistema.setAlternatingRowColors(True)
        self.tabla_sistema.setStyleSheet("""
            QTableWidget {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                gridline-color: #ecf0f1;
            }
            QTableWidget::item {
                padding: 5px;
                color: black;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
            QTableWidget::item:alternate {
                background-color: #f8f9fa;
            }
        """)
        layout_sistema.addWidget(self.tabla_sistema)
        
        tab_sistema.setLayout(layout_sistema)
        tabs.addTab(tab_sistema, '🛡️ Activaciones del Sistema')
        
        main_layout.addWidget(tabs)
        
        # ===== BOTÓN VOLVER =====
        btn_volver = QPushButton('🔙 Volver al Menú Principal')
        btn_volver.setFixedHeight(45)
        btn_volver.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        btn_volver.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        btn_volver.clicked.connect(self.mostrar_menu_principal)
        main_layout.addWidget(btn_volver)
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
        
        # Cargar datos iniciales
        self.buscar_historico_ambiental()
        self.buscar_historico_sistema()


    # ============================================
    # FUNCIONES AUXILIARES PARA HISTÓRICOS
    # ============================================

    def buscar_historico_ambiental(self):
        """Cargar histórico de condiciones ambientales (simulado)"""
        from datetime import datetime, timedelta
        import random
        
        # Limpiar tabla
        self.tabla_ambientales.setRowCount(0)
        
        # Generar datos simulados (últimos 30 días)
        fecha_inicio = datetime.now() - timedelta(days=30)
        
        for i in range(100):  # 100 registros simulados
            fecha = fecha_inicio + timedelta(hours=i*7)
            
            fila = self.tabla_ambientales.rowCount()
            self.tabla_ambientales.insertRow(fila)
            
            # Fecha y hora
            item_fecha = QTableWidgetItem(fecha.strftime('%d/%m/%Y %H:%M'))
            item_fecha.setTextAlignment(Qt.AlignCenter)
            self.tabla_ambientales.setItem(fila, 0, item_fecha)
            
            # Temperatura
            temp = round(23 + random.uniform(-2, 2), 1)
            item_temp = QTableWidgetItem(f'{temp}')
            item_temp.setTextAlignment(Qt.AlignCenter)
            if temp < 20 or temp > 24:
                item_temp.setBackground(QColor('#ffebee'))
            self.tabla_ambientales.setItem(fila, 1, item_temp)
            
            # Humedad
            hum = round(55 + random.uniform(-10, 10), 0)
            item_hum = QTableWidgetItem(f'{int(hum)}')
            item_hum.setTextAlignment(Qt.AlignCenter)
            if hum < 40 or hum > 60:
                item_hum.setBackground(QColor('#fff9e6'))
            self.tabla_ambientales.setItem(fila, 2, item_hum)
            
            # CO2
            co2 = round(450 + random.uniform(-50, 100), 0)
            item_co2 = QTableWidgetItem(f'{int(co2)}')
            item_co2.setTextAlignment(Qt.AlignCenter)
            if co2 > 600:
                item_co2.setBackground(QColor('#ffebee'))
            self.tabla_ambientales.setItem(fila, 3, item_co2)
        
        # Ajustar columnas
        self.tabla_ambientales.resizeColumnsToContents()


    def buscar_historico_sistema(self):
        """Cargar histórico de activaciones del sistema (simulado)"""
        from datetime import datetime, timedelta
        import random
        
        # Limpiar tabla
        self.tabla_sistema.setRowCount(0)
        
        # Generar datos simulados
        usuarios = ['Dr. García', 'Dra. López', 'Dr. Martínez', 'Dra. Rodríguez']
        acciones = ['✅ ACTIVAR', '🛑 DESACTIVAR']
        razones = ['', '', '', 'Mantenimiento programado', 'Cirugía urgente', 'Fin de jornada']
        
        fecha_inicio = datetime.now() - timedelta(days=30)
        
        for i in range(50):  # 50 registros simulados
            fecha = fecha_inicio + timedelta(hours=i*14)
            
            fila = self.tabla_sistema.rowCount()
            self.tabla_sistema.insertRow(fila)
            
            # Fecha y hora
            item_fecha = QTableWidgetItem(fecha.strftime('%d/%m/%Y %H:%M'))
            item_fecha.setTextAlignment(Qt.AlignCenter)
            self.tabla_sistema.setItem(fila, 0, item_fecha)
            
            # Acción
            accion = random.choice(acciones)
            item_accion = QTableWidgetItem(accion)
            item_accion.setTextAlignment(Qt.AlignCenter)
            if '✅' in accion:
                item_accion.setBackground(QColor('#e8f8f5'))
            else:
                item_accion.setBackground(QColor('#ffebee'))
            self.tabla_sistema.setItem(fila, 1, item_accion)
            
            # Usuario
            usuario = random.choice(usuarios)
            item_usuario = QTableWidgetItem(usuario)
            item_usuario.setTextAlignment(Qt.AlignCenter)
            self.tabla_sistema.setItem(fila, 2, item_usuario)
            
            # Temperatura
            temp = round(23 + random.uniform(-1, 1), 1)
            item_temp = QTableWidgetItem(f'{temp}')
            item_temp.setTextAlignment(Qt.AlignCenter)
            self.tabla_sistema.setItem(fila, 3, item_temp)
            
            # Humedad
            hum = round(55 + random.uniform(-5, 5), 0)
            item_hum = QTableWidgetItem(f'{int(hum)}')
            item_hum.setTextAlignment(Qt.AlignCenter)
            self.tabla_sistema.setItem(fila, 4, item_hum)
            
            # Razón
            razon = random.choice(razones) if '🛑' in accion else ''
            item_razon = QTableWidgetItem(razon)
            self.tabla_sistema.setItem(fila, 5, item_razon)
        
        # Ajustar columnas
        self.tabla_sistema.resizeColumnsToContents()


    def exportar_ambiental(self):
        """Exportar histórico ambiental a CSV"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('📥 Exportar')
        msg.setText('Funcionalidad de exportación\n\nEn producción exportará a:\nhistorico_ambiental_[fecha].csv')
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()
        
        # ⭐ EN PRODUCCIÓN:
        # import csv
        # filename = f'historico_ambiental_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        # with open(filename, 'w', newline='', encoding='utf-8') as file:
        #     writer = csv.writer(file)
        #     # Escribir headers y datos de self.tabla_ambientales


    def exportar_sistema(self):
        """Exportar histórico del sistema a CSV"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('📥 Exportar')
        msg.setText('Funcionalidad de exportación\n\nEn producción exportará a:\nhistorico_sistema_[fecha].csv')
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()
        
    def abrir_mantenimiento(self):
        """Pantalla de mantenimiento (SOLO ADMIN)"""
        
        # ⭐ Validar que sea admin
        if not self.es_admin:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle('⛔ Acceso Denegado')
            msg.setText('Esta función es exclusiva para administradores')
            msg.setInformativeText('Contacte al administrador del sistema si necesita acceso.')
            msg.setStyleSheet(self.get_messagebox_style())
            msg.exec()
            return
        
        # ⭐ Widget contenedor del contenido
        content_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        # ===== HEADER =====
        header = QLabel('⚙️ Mantenimiento del Sistema (Admin)')
        header.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        header.setStyleSheet('color: #e74c3c;')
        main_layout.addWidget(header)
        
        # ===== LÍNEA SEPARADORA =====
        linea = QFrame()
        linea.setFrameShape(QFrame.HLine)
        linea.setFrameShadow(QFrame.Sunken)
        main_layout.addWidget(linea)
        
        main_layout.addSpacing(20)
        
        # ===== TABS =====
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 2px solid #e74c3c;
                border-radius: 5px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #ecf0f1;
                color: #2c3e50;
                padding: 12px 30px;
                margin-right: 5px;
                border: 2px solid #bdc3c7;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #e74c3c;
                color: white;
                border-color: #e74c3c;
            }
            QTabBar::tab:hover:!selected {
                background-color: #d5dbdb;
            }
        """)
        
        # ===== TAB 1: ANÁLISIS DE USO =====
        tab_analisis = QWidget()
        tab_analisis.setStyleSheet("background-color: white;")
        layout_analisis = QVBoxLayout()
        layout_analisis.setContentsMargins(20, 20, 20, 20)
        layout_analisis.setSpacing(15)
        
        # Estadísticas resumidas
        stats_panel = QWidget()
        stats_panel.setStyleSheet("""
            QWidget {
                background-color: #e8f8f5;
                border: 2px solid #2ecc71;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        stats_layout = QGridLayout()
        
        # Stats simuladas
        stats_data = [
            ('📊 Total de cirugías (30 días)', '45 cirugías'),
            ('⏰ Promedio por día', '1.5 cirugías/día'),
            ('🕐 Hora más usada', '10:00 - 12:00 hrs'),
            ('📅 Día más ocupado', 'Miércoles'),
            ('⚙️ Último mantenimiento', 'Hace 15 días'),
            ('✅ Estado general', '🟢 Óptimo')
        ]
        
        for i, (label, value) in enumerate(stats_data):
            row = i // 2
            col = i % 2
            
            stat_widget = QWidget()
            stat_layout = QVBoxLayout()
            stat_layout.setSpacing(5)
            
            lbl = QLabel(label)
            lbl.setFont(QFont('Arial', 10, QFont.Weight.Bold))
            lbl.setStyleSheet('color: #2c3e50; background: transparent; border: none;')
            stat_layout.addWidget(lbl)
            
            val = QLabel(value)
            val.setFont(QFont('Arial', 14, QFont.Weight.Bold))
            val.setStyleSheet('color: #27ae60; background: transparent; border: none;')
            stat_layout.addWidget(val)
            
            stat_widget.setLayout(stat_layout)
            stats_layout.addWidget(stat_widget, row, col)
        
        stats_panel.setLayout(stats_layout)
        layout_analisis.addWidget(stats_panel)
        
        # Recomendaciones
        recom_panel = QGroupBox('💡 Recomendaciones de Mantenimiento')
        recom_panel.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        recom_panel.setStyleSheet("""
            QGroupBox {
                border: 2px solid #3498db;
                border-radius: 8px;
                margin-top: 10px;
                padding: 15px;
                background-color: #ebf5fb;
            }
            QGroupBox::title {
                color: #3498db;
            }
        """)
        
        recom_layout = QVBoxLayout()
        
        recom_text = QLabel(
            '• <b>Mejor horario para mantenimiento:</b> Lunes 6:00 - 8:00 hrs (sin cirugías agendadas)<br>'
            '• <b>Próximo mantenimiento sugerido:</b> En 15 días (cada 30 días)<br>'
            '• <b>Componentes a revisar:</b> Filtros del ventilador, LED UV, sensores DHT22<br>'
            '• <b>Duración estimada:</b> 2-3 horas'
        )
        recom_text.setWordWrap(True)
        recom_text.setStyleSheet('color: #2c3e50; background: transparent; border: none; padding: 10px;')
        recom_layout.addWidget(recom_text)
        
        recom_panel.setLayout(recom_layout)
        layout_analisis.addWidget(recom_panel)
        
        layout_analisis.addStretch()
        tab_analisis.setLayout(layout_analisis)
        tabs.addTab(tab_analisis, '📊 Análisis de Uso')
        
        # ===== TAB 2: CHECKLIST =====
        tab_checklist = QWidget()
        tab_checklist.setStyleSheet("background-color: white;")
        layout_checklist = QVBoxLayout()
        layout_checklist.setContentsMargins(20, 20, 20, 20)
        layout_checklist.setSpacing(15)
        
        # Instrucciones
        instrucciones = QLabel('✅ Marque cada elemento al completarlo. Todos deben estar verificados antes de finalizar.')
        instrucciones.setFont(QFont('Arial', 11))
        instrucciones.setWordWrap(True)
        instrucciones.setStyleSheet('color: #2c3e50; padding: 10px; background-color: #fff9e6; border: 2px solid #f39c12; border-radius: 5px;')
        layout_checklist.addWidget(instrucciones)
        
        # Checklist Pre-Mantenimiento
        pre_panel = QGroupBox('🔧 Pre-Mantenimiento')
        pre_panel.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        pre_panel.setStyleSheet("""
            QGroupBox {
                border: 2px solid #3498db;
                border-radius: 8px;
                margin-top: 10px;
                padding: 15px;
                background-color: white;
            }
            QGroupBox::title {
                color: #3498db;
            }
        """)
        
        pre_layout = QVBoxLayout()
        
        self.checks_pre = []
        items_pre = [
            'Verificar que NO haya cirugías programadas en las próximas 3 horas',
            'Notificar al personal médico sobre el mantenimiento',
            'Desactivar el sistema de limpieza',
            'Desconectar alimentación eléctrica de actuadores',
            'Preparar herramientas y repuestos necesarios'
        ]
        
        for item in items_pre:
            check = QCheckBox(item)
            check.setFont(QFont('Arial', 10))
            check.setStyleSheet('color: #2c3e50; padding: 5px;')
            self.checks_pre.append(check)
            pre_layout.addWidget(check)
        
        pre_panel.setLayout(pre_layout)
        layout_checklist.addWidget(pre_panel)
        
        # Checklist Durante Mantenimiento
        durante_panel = QGroupBox('🔧 Durante Mantenimiento')
        durante_panel.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        durante_panel.setStyleSheet("""
            QGroupBox {
                border: 2px solid #f39c12;
                border-radius: 8px;
                margin-top: 10px;
                padding: 15px;
                background-color: white;
            }
            QGroupBox::title {
                color: #f39c12;
            }
        """)
        
        durante_layout = QVBoxLayout()
        
        self.checks_durante = []
        items_durante = [
            'Limpiar filtros del ventilador',
            'Verificar funcionamiento del LED UV',
            'Calibrar sensores DHT22 (temperatura y humedad)',
            'Calibrar sensor MQ-135 (CO2)',
            'Revisar conexiones eléctricas',
            'Actualizar firmware de NodeMCU (si aplica)'
        ]
        
        for item in items_durante:
            check = QCheckBox(item)
            check.setFont(QFont('Arial', 10))
            check.setStyleSheet('color: #2c3e50; padding: 5px;')
            self.checks_durante.append(check)
            durante_layout.addWidget(check)
        
        durante_panel.setLayout(durante_layout)
        layout_checklist.addWidget(durante_panel)
        
        # Checklist Post-Mantenimiento
        post_panel = QGroupBox('✅ Post-Mantenimiento')
        post_panel.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        post_panel.setStyleSheet("""
            QGroupBox {
                border: 2px solid #2ecc71;
                border-radius: 8px;
                margin-top: 10px;
                padding: 15px;
                background-color: white;
            }
            QGroupBox::title {
                color: #2ecc71;
            }
        """)
        
        post_layout = QVBoxLayout()
        
        self.checks_post = []
        items_post = [
            'Probar LED UV (encendido/apagado)',
            'Probar ventilador (velocidad y ruido)',
            'Verificar lecturas de sensores (valores coherentes)',
            'Reconectar alimentación eléctrica',
            'Realizar prueba completa del sistema',
            'Documentar mantenimiento en bitácora'
        ]
        
        for item in items_post:
            check = QCheckBox(item)
            check.setFont(QFont('Arial', 10))
            check.setStyleSheet('color: #2c3e50; padding: 5px;')
            self.checks_post.append(check)
            post_layout.addWidget(check)
        
        post_panel.setLayout(post_layout)
        layout_checklist.addWidget(post_panel)
        
        # Botón finalizar
        btn_finalizar = QPushButton('✅ Finalizar y Registrar Mantenimiento')
        btn_finalizar.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        btn_finalizar.setFixedHeight(50)
        btn_finalizar.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        btn_finalizar.clicked.connect(self.finalizar_mantenimiento)
        layout_checklist.addWidget(btn_finalizar)
        
        layout_checklist.addStretch()
        tab_checklist.setLayout(layout_checklist)
        tabs.addTab(tab_checklist, '✅ Checklist')
        
        # ===== TAB 3: LOGS =====
        tab_logs = QWidget()
        tab_logs.setStyleSheet("background-color: white;")
        layout_logs = QVBoxLayout()
        layout_logs.setContentsMargins(20, 20, 20, 20)
        layout_logs.setSpacing(15)
        
        # Filtros
        filtros_logs = QHBoxLayout()
        
        label_tipo = QLabel('🔍 Tipo de evento:')
        label_tipo.setStyleSheet('color: black; font-weight: bold;')
        filtros_logs.addWidget(label_tipo)
        
        combo_tipo = QComboBox()
        combo_tipo.addItems(['Todos', 'Errores', 'Advertencias', 'Info', 'Mantenimiento'])
        combo_tipo.setStyleSheet("""
            QComboBox {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        filtros_logs.addWidget(combo_tipo)
        
        filtros_logs.addStretch()
        
        btn_exportar_logs = QPushButton('📥 Exportar Logs')
        btn_exportar_logs.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_exportar_logs.clicked.connect(self.exportar_logs)
        filtros_logs.addWidget(btn_exportar_logs)
        
        layout_logs.addLayout(filtros_logs)
        
        # Tabla de logs
        tabla_logs = QTableWidget()
        tabla_logs.setColumnCount(4)
        tabla_logs.setHorizontalHeaderLabels(['Fecha/Hora', 'Tipo', 'Evento', 'Usuario'])
        tabla_logs.horizontalHeader().setStretchLastSection(True)
        tabla_logs.setAlternatingRowColors(True)
        tabla_logs.setStyleSheet("""
            QTableWidget {
                background-color: white;
                color: black;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                gridline-color: #ecf0f1;
            }
            QTableWidget::item {
                padding: 5px;
                color: black;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
            QTableWidget::item:alternate {
                background-color: #f8f9fa;
            }
        """)
        
        # Datos simulados
        from datetime import datetime, timedelta
        import random
        
        tipos = ['🔴 Error', '🟡 Advertencia', '🟢 Info', '🔧 Mantenimiento']
        eventos = [
            'Sistema iniciado correctamente',
            'Sensor DHT22 desconectado',
            'Mantenimiento programado completado',
            'LED UV activado',
            'Temperatura fuera de rango',
            'Ventilador funcionando correctamente'
        ]
        usuarios = ['Sistema', 'Admin', 'Dr. García', 'Dra. López']
        
        for i in range(30):
            fecha = datetime.now() - timedelta(hours=i*2)
            
            fila = tabla_logs.rowCount()
            tabla_logs.insertRow(fila)
            
            item_fecha = QTableWidgetItem(fecha.strftime('%d/%m/%Y %H:%M'))
            item_fecha.setTextAlignment(Qt.AlignCenter)
            tabla_logs.setItem(fila, 0, item_fecha)
            
            tipo = random.choice(tipos)
            item_tipo = QTableWidgetItem(tipo)
            item_tipo.setTextAlignment(Qt.AlignCenter)
            if '🔴' in tipo:
                item_tipo.setBackground(QColor('#ffebee'))
            elif '🟡' in tipo:
                item_tipo.setBackground(QColor('#fff9e6'))
            tabla_logs.setItem(fila, 1, item_tipo)
            
            item_evento = QTableWidgetItem(random.choice(eventos))
            tabla_logs.setItem(fila, 2, item_evento)
            
            item_usuario = QTableWidgetItem(random.choice(usuarios))
            item_usuario.setTextAlignment(Qt.AlignCenter)
            tabla_logs.setItem(fila, 3, item_usuario)
        
        tabla_logs.resizeColumnsToContents()
        layout_logs.addWidget(tabla_logs)
        
        tab_logs.setLayout(layout_logs)
        tabs.addTab(tab_logs, '📋 Logs del Sistema')
        
        main_layout.addWidget(tabs)
        
        # ===== BOTÓN VOLVER =====
        btn_volver = QPushButton('🔙 Volver al Menú Principal')
        btn_volver.setFixedHeight(45)
        btn_volver.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        btn_volver.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        btn_volver.clicked.connect(self.mostrar_menu_principal)
        main_layout.addWidget(btn_volver)
        
        # ⭐ Aplicar layout al content_widget
        content_widget.setLayout(main_layout)
        
        # ⭐ NUEVO: Envolver en QScrollArea
        scroll_area = QScrollArea()
        scroll_area.setWidget(content_widget)
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #ecf0f1;
            }
            QScrollBar:vertical {
                width: 12px;
                background-color: #ecf0f1;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #95a5a6;
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #7f8c8d;
            }
        """)
        
        # ⭐ Establecer el scroll como central widget
        self.setCentralWidget(scroll_area)



    # ============================================
    # FUNCIONES AUXILIARES PARA MANTENIMIENTO
    # ============================================

    def finalizar_mantenimiento(self):
        """Finalizar y registrar mantenimiento"""
        
        # Verificar que todos los checks estén marcados
        todos_pre = all(check.isChecked() for check in self.checks_pre)
        todos_durante = all(check.isChecked() for check in self.checks_durante)
        todos_post = all(check.isChecked() for check in self.checks_post)
        
        if not (todos_pre and todos_durante and todos_post):
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle('⚠️ Checklist Incompleto')
            msg.setText('Debe completar TODOS los elementos del checklist antes de finalizar.')
            msg.setInformativeText('Revise que todas las casillas estén marcadas.')
            msg.setStyleSheet(self.get_messagebox_style())
            msg.exec()
            return
        
        # Confirmar
        reply = QMessageBox.question(
            self,
            '✅ Confirmar Finalización',
            '¿Confirma que el mantenimiento ha sido completado correctamente?\n\n'
            'Se registrará en el sistema con fecha y hora actual.',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Mensaje de éxito
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Information)
            msg.setWindowTitle('✅ Mantenimiento Registrado')
            msg.setText('El mantenimiento ha sido registrado exitosamente')
            msg.setInformativeText(
                f'📅 Fecha: {datetime.now().strftime("%d/%m/%Y %H:%M")}\n'
                f'👤 Realizado por: {self.usuario_nombre}\n'
                f'✅ Elementos verificados: {len(self.checks_pre) + len(self.checks_durante) + len(self.checks_post)}\n\n'
                'El sistema está listo para operar.'
            )
            msg.setStyleSheet(self.get_messagebox_style())
            msg.exec()
            
            # Desmarcar todos los checks para próximo mantenimiento
            for check in self.checks_pre + self.checks_durante + self.checks_post:
                check.setChecked(False)


    def exportar_logs(self):
        """Exportar logs del sistema"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('📥 Exportar Logs')
        msg.setText('Funcionalidad de exportación de logs\n\n'
                    'En producción exportará a:\n'
                    f'logs_sistema_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt')
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()
    
    def abrir_ayuda(self):
        """Pantalla de ayuda y capacitación"""
        central_widget = QWidget(self)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        # ===== HEADER =====
        header = QLabel('❓ Ayuda y Capacitación')
        header.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        header.setStyleSheet('color: #2c3e50;')
        main_layout.addWidget(header)
        
        # ===== LÍNEA SEPARADORA =====
        linea = QFrame()
        linea.setFrameShape(QFrame.HLine)
        linea.setFrameShadow(QFrame.Sunken)
        main_layout.addWidget(linea)
        
        main_layout.addSpacing(20)
        
        # ===== CONTENIDO EN 2 COLUMNAS =====
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # ===== COLUMNA IZQUIERDA: MENÚ DE AYUDA =====
        menu_ayuda = QGroupBox('📚 Recursos de Ayuda')
        menu_ayuda.setFont(QFont('Arial', 13, QFont.Weight.Bold))
        menu_ayuda.setStyleSheet("""
            QGroupBox {
                border: 3px solid #3498db;
                border-radius: 10px;
                margin-top: 15px;
                padding: 20px;
                background-color: white;
            }
            QGroupBox::title {
                color: #3498db;
            }
        """)
        
        menu_layout = QVBoxLayout()
        menu_layout.setSpacing(15)
        
        # Botón Manual de Usuario
        btn_manual = QPushButton('📖 Manual de Usuario')
        btn_manual.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        btn_manual.setFixedHeight(60)
        btn_manual.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 15px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_manual.clicked.connect(self.abrir_manual)
        menu_layout.addWidget(btn_manual)
        
        # Botón Videos Tutoriales
        btn_videos = QPushButton('🎥 Videos Tutoriales')
        btn_videos.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        btn_videos.setFixedHeight(60)
        btn_videos.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 15px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        btn_videos.clicked.connect(self.abrir_videos)
        menu_layout.addWidget(btn_videos)
        
        # Botón Guía Rápida
        btn_guia = QPushButton('⚡ Guía de Uso Rápido')
        btn_guia.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        btn_guia.setFixedHeight(60)
        btn_guia.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 15px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        btn_guia.clicked.connect(self.mostrar_guia_rapida)
        menu_layout.addWidget(btn_guia)
        
        # Botón Información del Sistema
        btn_info = QPushButton('ℹ️ Información del Sistema')
        btn_info.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        btn_info.setFixedHeight(60)
        btn_info.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 15px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        btn_info.clicked.connect(self.mostrar_info_sistema)
        menu_layout.addWidget(btn_info)
        
        # Botón Contacto Soporte
        btn_soporte = QPushButton('📞 Contactar Soporte Técnico')
        btn_soporte.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        btn_soporte.setFixedHeight(60)
        btn_soporte.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 15px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        btn_soporte.clicked.connect(self.mostrar_soporte)
        menu_layout.addWidget(btn_soporte)
        
        menu_layout.addStretch()
        menu_ayuda.setLayout(menu_layout)
        content_layout.addWidget(menu_ayuda, 40)
        
        # ===== COLUMNA DERECHA: INFORMACIÓN RÁPIDA =====
        info_rapida = QGroupBox('💡 Información Importante')
        info_rapida.setFont(QFont('Arial', 13, QFont.Weight.Bold))
        info_rapida.setStyleSheet("""
            QGroupBox {
                border: 3px solid #2ecc71;
                border-radius: 10px;
                margin-top: 15px;
                padding: 20px;
                background-color: white;
            }
            QGroupBox::title {
                color: #2ecc71;
            }
        """)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(20)
        
        # Botón de Emergencia
        panel_emergencia = QWidget()
        panel_emergencia.setStyleSheet("""
            QWidget {
                background-color: #ffebee;
                border: 2px solid #e74c3c;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        
        emergencia_layout = QVBoxLayout()
        
        titulo_emergencia = QLabel('🚨 Botón de Emergencia Físico')
        titulo_emergencia.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        titulo_emergencia.setStyleSheet('color: #c0392b; background: transparent; border: none; padding: 0;')
        emergencia_layout.addWidget(titulo_emergencia)
        
        texto_emergencia = QLabel(
            '📍 <b>Ubicación:</b> Pared izquierda del quirófano, junto a la puerta principal<br><br>'
            '🔴 <b>Función:</b> Desactivar inmediatamente el sistema de limpieza sin autenticación<br><br>'
            '⚡ <b>Cuándo usar:</b> Solo en emergencias (cirugía urgente, personal en riesgo)'
        )
        texto_emergencia.setFont(QFont('Arial', 10))
        texto_emergencia.setWordWrap(True)
        texto_emergencia.setStyleSheet('color: #2c3e50; background: transparent; border: none; padding: 0;')
        emergencia_layout.addWidget(texto_emergencia)
        
        panel_emergencia.setLayout(emergencia_layout)
        info_layout.addWidget(panel_emergencia)
        
        # Accesos Rápidos
        panel_accesos = QWidget()
        panel_accesos.setStyleSheet("""
            QWidget {
                background-color: #e3f2fd;
                border: 2px solid #2196f3;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        
        accesos_layout = QVBoxLayout()
        
        titulo_accesos = QLabel('🎯 Accesos Rápidos')
        titulo_accesos.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        titulo_accesos.setStyleSheet('color: #0d47a1; background: transparent; border: none; padding: 0;')
        accesos_layout.addWidget(titulo_accesos)
        
        texto_accesos = QLabel(
            '• <b>Agendar cirugía:</b> Menú → Gestión de Agenda<br>'
            '• <b>Activar limpieza:</b> Menú → Control de Limpieza<br>'
            '• <b>Ver sensores:</b> Menú → Monitoreo en Tiempo Real<br>'
            '• <b>Ver historial:</b> Menú → Históricos y Reportes'
        )
        texto_accesos.setFont(QFont('Arial', 10))
        texto_accesos.setWordWrap(True)
        texto_accesos.setStyleSheet('color: #2c3e50; background: transparent; border: none; padding: 0;')
        accesos_layout.addWidget(texto_accesos)
        
        panel_accesos.setLayout(accesos_layout)
        info_layout.addWidget(panel_accesos)
        
        # Versión del Sistema
        panel_version = QWidget()
        panel_version.setStyleSheet("""
            QWidget {
                background-color: #f3e5f5;
                border: 2px solid #9c27b0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        
        version_layout = QVBoxLayout()
        
        titulo_version = QLabel('📋 Información del Sistema')
        titulo_version.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        titulo_version.setStyleSheet('color: #4a148c; background: transparent; border: none; padding: 0;')
        version_layout.addWidget(titulo_version)
        
        texto_version = QLabel(
            '<b>Versión:</b> 1.0 MVP<br>'
            '<b>Fecha:</b> Diciembre 2025<br>'
            '<b>Desarrollado por:</b> Equipo QuirIOT<br>'
            '<b>Contacto:</b> soporte@quiriot.com'
        )
        texto_version.setFont(QFont('Arial', 10))
        texto_version.setWordWrap(True)
        texto_version.setStyleSheet('color: #2c3e50; background: transparent; border: none; padding: 0;')
        version_layout.addWidget(texto_version)
        
        panel_version.setLayout(version_layout)
        info_layout.addWidget(panel_version)
        
        info_layout.addStretch()
        info_rapida.setLayout(info_layout)
        content_layout.addWidget(info_rapida, 60)
        
        main_layout.addLayout(content_layout)
        
        # ===== BOTÓN VOLVER =====
        btn_volver = QPushButton('🔙 Volver al Menú Principal')
        btn_volver.setFixedHeight(45)
        btn_volver.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        btn_volver.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        btn_volver.clicked.connect(self.mostrar_menu_principal)
        main_layout.addWidget(btn_volver)
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)


    # ============================================
    # FUNCIONES AUXILIARES PARA AYUDA
    # ============================================

    def abrir_manual(self):
        """Abrir manual de usuario"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('📖 Manual de Usuario')
        msg.setText('Manual de Usuario - QuirIOT\n\n'
                    'En producción se abrirá el PDF del manual completo.\n\n'
                    'Contenido:\n'
                    '• Introducción al sistema\n'
                    '• Gestión de agenda de cirugías\n'
                    '• Control del sistema de limpieza\n'
                    '• Monitoreo de sensores\n'
                    '• Históricos y reportes\n'
                    '• Resolución de problemas')
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()
        
        # ⭐ EN PRODUCCIÓN:
        # import os
        # os.startfile('manual_usuario.pdf')  # Windows
        # o usar QDesktopServices.openUrl() para multiplataforma


    def abrir_videos(self):
        """Abrir videos tutoriales"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('🎥 Videos Tutoriales')
        msg.setText('Videos Tutoriales Disponibles:\n\n'
                    '1️⃣ Introducción a QuirIOT (5 min)\n'
                    '2️⃣ Cómo agendar una cirugía (3 min)\n'
                    '3️⃣ Activar sistema de limpieza (2 min)\n'
                    '4️⃣ Interpretar datos de sensores (4 min)\n'
                    '5️⃣ Generar reportes (3 min)\n\n'
                    'En producción se abrirá el navegador con los videos.')
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()
        
        # ⭐ EN PRODUCCIÓN:
        # from PySide6.QtGui import QDesktopServices
        # from PySide6.QtCore import QUrl
        # QDesktopServices.openUrl(QUrl('https://quiriot.com/tutoriales'))


    def mostrar_guia_rapida(self):
        """Mostrar guía de uso rápido"""
        dialogo = QDialog(self)
        dialogo.setWindowTitle('⚡ Guía de Uso Rápido')
        dialogo.setFixedSize(600, 500)
        dialogo.setStyleSheet("""
            QDialog {
                background-color: #ecf0f1;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        titulo = QLabel('⚡ Guía de Uso Rápido - QuirIOT')
        titulo.setFont(QFont('Arial', 16, QFont.Weight.Bold))
        titulo.setStyleSheet('color: #2c3e50;')
        titulo.setAlignment(Qt.AlignCenter)
        layout.addWidget(titulo)
        
        texto_guia = QTextEdit()
        texto_guia.setReadOnly(True)
        texto_guia.setStyleSheet("""
            QTextEdit {
                background-color: white;
                color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 5px;
                padding: 15px;
                font-size: 11pt;
            }
        """)
        
        contenido = """
    <h3>📅 Para agendar una cirugía:</h3>
    <ol>
    <li>Ir a <b>Gestión de Agenda</b></li>
    <li>Seleccionar fecha en el calendario</li>
    <li>Hacer clic en <b>➕ Agendar Nueva Cirugía</b></li>
    <li>Llenar formulario y confirmar</li>
    </ol>

    <h3>🛡️ Para activar el sistema de limpieza:</h3>
    <ol>
    <li>Ir a <b>Control de Limpieza</b></li>
    <li>Hacer clic en <b>✅ ACTIVAR Sistema</b></li>
    <li>Confirmar con tu contraseña</li>
    <li>Verificar que LED UV y ventilador estén encendidos</li>
    </ol>

    <h3>📊 Para ver datos de sensores:</h3>
    <ol>
    <li>Ir a <b>Monitoreo en Tiempo Real</b></li>
    <li>Ver temperatura, humedad y CO2 actuales</li>
    <li>Verificar alertas en el panel derecho</li>
    </ol>

    <h3>🚨 En caso de emergencia:</h3>
    <ul>
    <li><b style="color: red;">Presionar el botón físico rojo</b> (pared izquierda del quirófano)</li>
    <li>El sistema se desactivará inmediatamente</li>
    <li>No requiere autenticación</li>
    </ul>
    """
        
        texto_guia.setHtml(contenido)
        layout.addWidget(texto_guia)
        
        btn_cerrar = QPushButton('✅ Entendido')
        btn_cerrar.setFixedHeight(40)
        btn_cerrar.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_cerrar.clicked.connect(dialogo.accept)
        layout.addWidget(btn_cerrar)
        
        dialogo.setLayout(layout)
        dialogo.exec()


    def mostrar_info_sistema(self):
        """Mostrar información del sistema"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('ℹ️ Información del Sistema')
        msg.setText('<b>QuirIOT - Sistema de Gestión de Quirófanos</b>')
        msg.setInformativeText(
            '<b>Versión:</b> 1.0 MVP<br>'
            '<b>Fecha de lanzamiento:</b> Diciembre 2025<br>'
            '<b>Plataforma:</b> PySide6 (Qt for Python)<br>'
            '<b>Backend:</b> C++ con MQTT<br>'
            '<b>Hardware:</b> NodeMCU ESP8266, Raspberry Pi 5<br>'
            '<b>Sensores:</b> DHT22, MQ-135<br>'
            '<b>Actuadores:</b> LED UV, Ventilador 5V<br><br>'
            '<b>Desarrollado por:</b> Equipo QuirIOT<br>'
            '<b>Universidad:</b> [Tu Universidad]<br>'
            '<b>Contacto:</b> soporte@quiriot.com'
        )
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()


    def mostrar_soporte(self):
        """Mostrar información de contacto"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle('📞 Contactar Soporte Técnico')
        msg.setText('<b>Soporte Técnico QuirIOT</b>')
        msg.setInformativeText(
            '📧 <b>Email:</b> soporte@quiriot.com<br>'
            '📱 <b>WhatsApp:</b> +52 123 456 7890<br>'
            '📞 <b>Teléfono:</b> 01 800 QUIRIOT<br>'
            '🕐 <b>Horario:</b> Lunes a Viernes, 9:00 - 18:00 hrs<br><br>'
            '<b>Para emergencias 24/7:</b><br>'
            '🚨 <b>Urgencias:</b> +52 123 456 7891<br><br>'
            '<i>Tiempo de respuesta promedio: 2 horas</i>'
        )
        msg.setStyleSheet(self.get_messagebox_style())
        msg.exec()

    
    def actualizar_estado_limpieza(self):
        """Actualizar indicador visual del sistema de limpieza"""
        
        if not hasattr(self, 'label_estado_limpieza'):
            return
        
        if self.sistema_limpieza_activo:
            self.label_estado_limpieza.setText('🟢 SISTEMA ACTIVO')
            self.label_estado_limpieza.setStyleSheet("""
                QLabel {
                    background-color: #27ae60;
                    color: white;
                    font-size: 14pt;
                    font-weight: bold;
                    padding: 15px;
                    border-radius: 8px;
                }
            """)
            
            if hasattr(self, 'btn_activar_limpieza'):
                self.btn_activar_limpieza.setEnabled(False)
            if hasattr(self, 'btn_desactivar_limpieza'):
                self.btn_desactivar_limpieza.setEnabled(True)
        else:
            self.label_estado_limpieza.setText('🔴 SISTEMA INACTIVO')
            self.label_estado_limpieza.setStyleSheet("""
                QLabel {
                    background-color: #e74c3c;
                    color: white;
                    font-size: 14pt;
                    font-weight: bold;
                    padding: 15px;
                    border-radius: 8px;
                }
            """)
            
            if hasattr(self, 'btn_activar_limpieza'):
                self.btn_activar_limpieza.setEnabled(True)
            if hasattr(self, 'btn_desactivar_limpieza'):
                self.btn_desactivar_limpieza.setEnabled(False)

    def actualizar_temperatura_gui(self, temp):
        """Actualizar temperatura en la pantalla de monitoreo"""
        if hasattr(self, 'label_temp_valor'):
            self.label_temp_valor.setText(f'{temp:.1f}°C')
            
            # Color según rango
            if 20 <= temp <= 24:
                estado = '🟢 Normal (Rango: 20-24°C)'
                color = '#2e7d32'
            else:
                estado = '🔴 Fuera de rango'
                color = '#c62828'
            
            self.label_temp_estado.setText(estado)
            self.label_temp_estado.setStyleSheet(f'color: {color}; background: transparent; border: none; padding: 0;')


    def actualizar_humedad_gui(self, hum):
        """Actualizar humedad en la pantalla de monitoreo"""
        if hasattr(self, 'label_hum_valor'):
            self.label_hum_valor.setText(f'{int(hum)}%')
            
            if 40 <= hum <= 60:
                estado = '🟢 Normal (Rango: 40-60%)'
                color = '#2e7d32'
            else:
                estado = '🟡 Advertencia'
                color = '#f57c00'
            
            self.label_hum_estado.setText(estado)
            self.label_hum_estado.setStyleSheet(f'color: {color}; background: transparent; border: none; padding: 0;')


    def actualizar_co2_gui(self, co2):
        """Actualizar CO2 en la pantalla de monitoreo"""
        if hasattr(self, 'label_co2_valor'):
            self.label_co2_valor.setText(f'{int(co2)} ppm')
            
            if co2 < 600:
                estado = '🟢 Excelente (< 600 ppm)'
                color = '#2e7d32'
            else:
                estado = '🔴 Requiere ventilación'
                color = '#c62828'
            
            self.label_co2_estado.setText(estado)
            self.label_co2_estado.setStyleSheet(f'color: {color}; background: transparent; border: none; padding: 0;')
    def sincronizar_estado_con_hardware(self, estado):
        """Sincronizar el estado de la GUI con el estado real del hardware"""
        
        # ⭐ VERIFICAR que estemos en la pantalla correcta
        if not hasattr(self, 'label_ventilador') or not hasattr(self, 'label_led_uv'):
            return  # No estamos en monitoreo/control, ignorar
        
        # No hacer nada si ya estamos en el estado correcto
        if estado == self.sistema_limpieza_activo:
            return
        
        # Actualizar variable de estado
        self.sistema_limpieza_activo = estado
        
        if estado:
            print("🔄 Hardware ENCENDIDO - Actualizando GUI a ACTIVO")
        else:
            print("🔄 Hardware APAGADO - Actualizando GUI a INACTIVO")
        
        # Actualizar interfaz
        try:
            self.actualizar_estado_limpieza()
        except RuntimeError:
            pass  # Widget ya eliminado
        





if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())
