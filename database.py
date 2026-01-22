"""
Base de datos en memoria para el sistema
"""
import json
from datetime import datetime
from typing import Dict, List, Optional
import os

# Archivo para persistencia
DATABASE_FILE = "data.json"

def cargar_datos() -> Dict:
    """Carga los datos desde el archivo JSON"""
    if os.path.exists(DATABASE_FILE):
        with open(DATABASE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "alumnos": {},
        "admin": {
            "username": "admin",
            "password": "admin123"
        },
        "contador_id": 0
    }

def guardar_datos(datos: Dict):
    """Guarda los datos en el archivo JSON"""
    with open(DATABASE_FILE, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)

class Database:
    def __init__(self):
        self.datos = cargar_datos()
    
    def _guardar(self):
        guardar_datos(self.datos)
    
    def generar_id(self) -> int:
        self.datos["contador_id"] += 1
        self._guardar()
        return self.datos["contador_id"]
    
    # ========== CRUD ALUMNOS ==========
    def crear_alumno(self, nombre: str, matricula: str, carrera: str, cuatrimestre: int) -> Dict:
        """Crea un nuevo alumno"""
        id_alumno = str(self.generar_id())
        alumno = {
            "id": id_alumno,
            "nombre": nombre,
            "matricula": matricula,
            "carrera": carrera,
            "cuatrimestre": cuatrimestre,
            "materias": {},
            "fecha_registro": datetime.now().isoformat(),
            "activo": True
        }
        self.datos["alumnos"][id_alumno] = alumno
        self._guardar()
        return alumno
    
    def obtener_alumno(self, id_alumno: str) -> Optional[Dict]:
        """Obtiene un alumno por ID"""
        return self.datos["alumnos"].get(id_alumno)
    
    def obtener_todos_alumnos(self) -> List[Dict]:
        """Obtiene todos los alumnos"""
        return list(self.datos["alumnos"].values())
    
    def actualizar_alumno(self, id_alumno: str, datos: Dict) -> Optional[Dict]:
        """Actualiza un alumno"""
        if id_alumno in self.datos["alumnos"]:
            self.datos["alumnos"][id_alumno].update(datos)
            self._guardar()
            return self.datos["alumnos"][id_alumno]
        return None
    
    def eliminar_alumno(self, id_alumno: str) -> bool:
        """Elimina un alumno"""
        if id_alumno in self.datos["alumnos"]:
            del self.datos["alumnos"][id_alumno]
            self._guardar()
            return True
        return False
    
    # ========== CRUD MATERIAS ==========
    def agregar_materia(self, id_alumno: str, nombre_materia: str) -> Optional[Dict]:
        """Agrega una materia a un alumno"""
        alumno = self.datos["alumnos"].get(id_alumno)
        if alumno:
            id_materia = str(self.generar_id())
            materia = {
                "id": id_materia,
                "nombre": nombre_materia,
                "calificaciones": {
                    "parcial1": None,
                    "parcial2": None,
                    "parcial3": None
                },
                "promedio": 0,
                "estado": "PENDIENTE"
            }
            alumno["materias"][id_materia] = materia
            self._guardar()
            return materia
        return None
    
    def actualizar_calificaciones(self, id_alumno: str, id_materia: str, 
                                   parcial: str, calificacion: float) -> Optional[Dict]:
        """Actualiza la calificación de un parcial"""
        alumno = self.datos["alumnos"].get(id_alumno)
        if alumno and id_materia in alumno["materias"]:
            materia = alumno["materias"][id_materia]
            materia["calificaciones"][parcial] = calificacion
            
            # Recalcular promedio
            califs = [c for c in materia["calificaciones"].values() if c is not None]
            if califs:
                materia["promedio"] = round(sum(califs) / len(califs), 2)
                materia["estado"] = "APROBADA" if materia["promedio"] >= 7 else "REPROBADA"
            
            self._guardar()
            return materia
        return None
    
    def eliminar_materia(self, id_alumno: str, id_materia: str) -> bool:
        """Elimina una materia"""
        alumno = self.datos["alumnos"].get(id_alumno)
        if alumno and id_materia in alumno["materias"]:
            del alumno["materias"][id_materia]
            self._guardar()
            return True
        return False
    
    # ========== AUTENTICACIÓN ==========
    def verificar_admin(self, username: str, password: str) -> bool:
        """Verifica credenciales del administrador"""
        admin = self.datos.get("admin", {})
        return admin.get("username") == username and admin.get("password") == password


# Instancia global
db = Database()

