# database_manager.py
import mysql.connector
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        """Conectar a la base de datos"""
        try:
            self.conn = mysql.connector.connect(
                host="localhost",
                user="root",              
                password="230405Agp",              
                database="quiriot_db",
                autocommit=False
            )
            self.cursor = self.conn.cursor(dictionary=True)
            print("✅ Conectado a MySQL correctamente")
            self.conectado = True
        except mysql.connector.Error as err:
            print(f"❌ Error MySQL: {err}")
            self.conectado = False
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            self.conectado = False
    
    def login(self, email, password):
        """Login con base de datos real - CUALQUIER password es aceptado por ahora"""
        if not self.conectado:
            print("❌ No se puede hacer login sin conexión a BD")
            return None
        
        try:
            # Buscar usuario por email usando TU estructura
            query = "SELECT * FROM usuarios WHERE email = %s"
            self.cursor.execute(query, (email,))
            usuario = self.cursor.fetchone()
            
            if not usuario:
                print(f"⚠️ Usuario no encontrado: {email}")
                return None
            
            print(f"✅ Usuario encontrado: {usuario['nombre']}")
            
            # Verificar si es admin basado en el rol
            es_admin = self.es_admin(usuario['id_usuario'])
            
            return {
                'id': usuario['id_usuario'],
                'email': usuario['email'],
                'nombre': usuario['nombre'],
                'es_admin': es_admin
            }
            
        except Exception as e:
            print(f"❌ Error en login: {e}")
            return None
    
    def es_admin(self, id_usuario):
        """
        Verificar si tiene rol de MEDICO o ANESTESIOLOGO
        Según tu estructura: rol_usuario tiene columna 'rol' tipo ENUM
        """
        if not self.conectado:
            return False
        
        try:
            # ⭐ AJUSTADO A TU ESTRUCTURA: columna 'rol' en vez de 'nombre'
            query = "SELECT rol FROM rol_usuario WHERE id_usuario = %s"
            self.cursor.execute(query, (id_usuario,))
            roles = self.cursor.fetchall()
            
            # Revisa cada rol
            for rol_row in roles:
                rol_nombre = rol_row['rol']
                
                if rol_nombre in ['MEDICO', 'ANESTESIOLOGO']:
                    print(f"✅ Usuario {id_usuario} es ADMIN (rol: {rol_nombre})")
                    return True
            
            print(f"ℹ️ Usuario {id_usuario} es usuario normal (ENFERMERO)")
            return False
            
        except Exception as e:
            print(f"❌ Error verificando rol: {e}")
            return False
    
    def guardar_reserva(self, usuario_id, fecha_inicio, fecha_fin, motivo):
        """Guardar reserva en la base de datos - tabla reservan"""
        if not self.conectado:
            print("❌ No conectado a BD")
            return False
        
        try:
            # ⭐ Ajustado a TU estructura exacta
            query = """
                INSERT INTO reservan (id_usuario, id_quirofano, fecha_inicio, 
                                    fecha_fin, motivo_cirugia, estado_reserva)
                VALUES (%s, 1, %s, %s, %s, 'PROGRAMADA')
            """
            self.cursor.execute(query, (usuario_id, fecha_inicio, fecha_fin, motivo))
            self.conn.commit()
            print(f"✅ Reserva guardada en BD (ID: {self.cursor.lastrowid})")
            return True
            
        except Exception as e:
            print(f"❌ Error al guardar reserva: {e}")
            self.conn.rollback()
            return False

    
    def activar_sistema(self, usuario_id):
        """Activar sistema de limpieza"""
        if not self.conectado:
            print("❌ No conectado a BD")
            return False
        
        try:
            # Actualizar estado del quirófano
            query1 = "UPDATE quirofanos SET sistema_limpieza_activo = TRUE WHERE id_quirofano = 1"
            self.cursor.execute(query1)
            
            # Registrar en historial (sin temperatura ni humedad)
            query2 = """
                INSERT INTO historial_sistema_limpieza 
                (id_quirofano, id_usuario, accion)
                VALUES (1, %s, 'ACTIVAR')
            """
            self.cursor.execute(query2, (usuario_id,))
            
            self.conn.commit()
            print(f"✅ Sistema activado y registrado en BD")
            return True
            
        except Exception as e:
            print(f"❌ Error al activar sistema: {e}")
            self.conn.rollback()
            return False


    def desactivar_sistema(self, usuario_id, razon=""):
        """Desactivar sistema de limpieza"""
        if not self.conectado:
            print("❌ No conectado a BD")
            return False
        
        try:
            # Actualizar estado del quirófano
            query1 = "UPDATE quirofanos SET sistema_limpieza_activo = FALSE WHERE id_quirofano = 1"
            self.cursor.execute(query1)
            
            # Registrar en historial con razón
            query2 = """
                INSERT INTO historial_sistema_limpieza 
                (id_quirofano, id_usuario, accion, razon)
                VALUES (1, %s, 'DESACTIVAR', %s)
            """
            self.cursor.execute(query2, (usuario_id, razon))
            
            self.conn.commit()
            print(f"✅ Sistema desactivado y registrado en BD")
            return True
            
        except Exception as e:
            print(f"❌ Error al desactivar sistema: {e}")
            self.conn.rollback()
            return False
