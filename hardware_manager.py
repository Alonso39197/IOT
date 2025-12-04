# hardware_manager.py
from PySide6.QtCore import QObject, Signal, QTimer, QEventLoop
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtCore import QUrl
import json

class HardwareManager(QObject):
    # Señales para actualizar la GUI
    temperatura_actualizada = Signal(float)
    humedad_actualizada = Signal(float)
    co2_actualizado = Signal(int)
    estado_ventilador_actualizado = Signal(bool)  
    estado_led_actualizado = Signal(bool)
    
    def __init__(self):
        super().__init__()
        
        # ⭐ CONFIGURACIÓN REAL DE TU BACKEND
        self.ip_nodemcu = "10.229.201.120"
        self.url_datos = f"http://{self.ip_nodemcu}/datos"
        self.url_control = f"http://{self.ip_nodemcu}/control"
        self.url_mantenimiento = f"http://{self.ip_nodemcu}/mantenimiento"
        
        self.conectado = False
        self.network_manager = QNetworkAccessManager()
        
        # Timer para leer sensores cada 5 segundos
        self.timer_sensores = QTimer()
        self.timer_sensores.timeout.connect(self.leer_sensores)
        
        # Últimos valores leídos
        self.ultima_temperatura = 0.0
        self.ultima_humedad = 0.0
        self.ultimo_co2 = 0
        
    def iniciar(self):
        """Iniciar lectura de sensores"""
        print(f"🔌 Iniciando monitoreo en {self.url_datos}")
        self.leer_sensores()  # Primera lectura inmediata
        self.timer_sensores.start(5000)  # Cada 5 segundos
        
    def detener(self):
        """Detener lectura de sensores"""
        self.timer_sensores.stop()
        print("⏸️  Monitoreo detenido")
        
    def leer_sensores(self):
        """
        Leer valores de sensores desde NodeMCU
        """
        try:
            request = QNetworkRequest(QUrl(self.url_datos))
            request.setAttribute(QNetworkRequest.Attribute.CacheLoadControlAttribute, QNetworkRequest.CacheLoadControl.AlwaysNetwork)
            reply = self.network_manager.get(request)
            
            # Esperar respuesta con timeout
            loop = QEventLoop()
            reply.finished.connect(loop.quit)
            
            # Timer de timeout de 3 segundos
            timer = QTimer()
            timer.setSingleShot(True)
            timer.timeout.connect(loop.quit)
            timer.start(3000)
            
            loop.exec()
            
            if reply.error() == QNetworkReply.NetworkError.NoError:
                data = reply.readAll()
                texto = bytes(data).decode('utf-8').strip()
                
                print(f"📥 Respuesta del NodeMCU: {texto[:150]}")
                
                # Intentar parsear JSON
                json_data = json.loads(texto)
                
                # Extraer datos de sensores
                temperatura = json_data.get('temperatura', 23.5)
                humedad = json_data.get('humedad', 55.0)
                co2 = json_data.get('calidadAirePPM', 450)
                
                # ⭐ Extraer estado de actuadores
                ventilador_on = json_data.get('ventiladorEncendido', False)
                led_on = json_data.get('ledEncendido', False)
                
                # Guardar valores
                self.ultima_temperatura = temperatura
                self.ultima_humedad = humedad
                self.ultimo_co2 = co2
                
                # Emitir señales para actualizar GUI
                self.temperatura_actualizada.emit(temperatura)
                self.humedad_actualizada.emit(humedad)
                self.co2_actualizado.emit(co2)
                
                # ⭐ Emitir estado de actuadores
                self.estado_ventilador_actualizado.emit(ventilador_on)
                self.estado_led_actualizado.emit(led_on)
                
                self.conectado = True
                print(f"📊 Sensores: {temperatura}°C | {humedad}% | {co2}ppm | 🌀 Ventilador: {ventilador_on} | 💡 LED: {led_on}")
                
            else:
                print(f"⚠️  Error de red: {reply.errorString()}")
                # ⭐ MODO SIMULACIÓN si falla
                self._usar_datos_simulados()
                
            reply.deleteLater()
            
        except json.JSONDecodeError as e:
            print(f"⚠️  JSON inválido del NodeMCU: {e}")
            # ⭐ MODO SIMULACIÓN si el JSON está mal
            self._usar_datos_simulados()
            
        except Exception as e:
            print(f"❌ Excepción leyendo sensores: {e}")
            # ⭐ MODO SIMULACIÓN para cualquier otro error
            self._usar_datos_simulados()


    
    def activar_actuadores(self):
        """
        Activar sistema de limpieza (POST a /mantenimiento)
        """
        try:
            print("🔄 Enviando comando de activación...")
            
            request = QNetworkRequest(QUrl(self.url_mantenimiento))
            request.setHeader(QNetworkRequest.ContentTypeHeader, "application/json")
            
            reply = self.network_manager.post(request, b"")
            
            # Esperar respuesta
            loop = QEventLoop()
            reply.finished.connect(loop.quit)
            loop.exec()
            
            if reply.error() == QNetworkReply.NoError:
                response = bytes(reply.readAll()).decode('utf-8')
                
                if "OK" in response or "true" in response:
                    print("✅ Sistema de limpieza ACTIVADO (30 segundos)")
                    
                    # Forzar lectura inmediata para actualizar estado
                    QTimer.singleShot(500, self.leer_sensores)
                    
                    reply.deleteLater()
                    return True
                else:
                    print(f"⚠️  Respuesta inesperada: {response}")
                    reply.deleteLater()
                    return False
            else:
                print(f"❌ Error de red: {reply.errorString()}")
                reply.deleteLater()
                return False
                
        except Exception as e:
            print(f"❌ Excepción activando actuadores: {e}")
            return False
    
    def controlar_manual(self, ventilador_on=False, led_on=False):
        """
        Control manual de ventilador y LED (si lo necesitas después)
        """
        try:
            ventilador = "on" if ventilador_on else "off"
            led = "on" if led_on else "off"
            
            url = f"{self.url_control}?ventilador={ventilador}&led={led}"
            print(f"🎛️  Control manual: {url}")
            
            request = QNetworkRequest(QUrl(url))
            reply = self.network_manager.get(request)
            
            loop = QEventLoop()
            reply.finished.connect(loop.quit)
            loop.exec()
            
            success = reply.error() == QNetworkReply.NoError
            reply.deleteLater()
            
            return success
            
        except Exception as e:
            print(f"❌ Error en control manual: {e}")
            return False
    def desactivar_actuadores(self):
        """
        Enviar comando GET al NodeMCU para DESACTIVAR actuadores
        Usa endpoint /control?ventilador=off&led=off
        """
        try:
            # Construir URL con parámetros
            url_control = f"http://{self.ip_nodemcu}/control?ventilador=off&led=off"
            
            print(f"📤 Enviando GET a {url_control}")
            
            request = QNetworkRequest(QUrl(url_control))
            reply = self.network_manager.get(request)
            
            # Esperar respuesta
            loop = QEventLoop()
            reply.finished.connect(loop.quit)
            
            timer = QTimer()
            timer.setSingleShot(True)
            timer.timeout.connect(loop.quit)
            timer.start(5000)
            
            loop.exec()
            
            if reply.error() == QNetworkReply.NetworkError.NoError:
                respuesta = bytes(reply.readAll()).decode('utf-8')
                print(f"✅ Respuesta NodeMCU (desactivar): {respuesta}")
                reply.deleteLater()
                return True
            else:
                print(f"❌ Error al desactivar: {reply.errorString()}")
                reply.deleteLater()
                return False
                
        except Exception as e:
            print(f"❌ Excepción al desactivar actuadores: {e}")
            return False

        
    def _usar_datos_simulados(self):
        """Usar datos simulados cuando el hardware no responde"""
        import random
        
        temperatura = round(23.5 + random.uniform(-1.5, 1.5), 1)
        humedad = round(55 + random.uniform(-10, 10), 0)
        co2 = round(450 + random.uniform(-50, 100), 0)
        
        self.ultima_temperatura = temperatura
        self.ultima_humedad = humedad
        self.ultimo_co2 = co2
        
        self.temperatura_actualizada.emit(temperatura)
        self.humedad_actualizada.emit(humedad)
        self.co2_actualizado.emit(co2)
        
        # Estados simulados
        self.estado_ventilador_actualizado.emit(False)
        self.estado_led_actualizado.emit(False)
        
        self.conectado = False
        print(f"🎲 Modo simulación: {temperatura}°C | {humedad}% | {co2}ppm")


