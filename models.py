"""
Modelos de datos para el sistema
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class Calificaciones:
    parcial1: Optional[float] = None
    parcial2: Optional[float] = None
    parcial3: Optional[float] = None
    
    def obtener_lista(self) -> List[float]:
        return [c for c in [self.parcial1, self.parcial2, self.parcial3] if c is not None]
    
    def calcular_promedio(self) -> float:
        califs = self.obtener_lista()
        return sum(califs) / len(califs) if califs else 0


@dataclass
class Materia:
    id: str
    nombre: str
    calificaciones: Calificaciones = field(default_factory=Calificaciones)
    
    @property
    def promedio(self) -> float:
        return self.calificaciones.calcular_promedio()
    
    @property
    def estado(self) -> str:
        if not self.calificaciones.obtener_lista():
            return "PENDIENTE"
        return "APROBADA" if self.promedio >= 7 else "REPROBADA"


@dataclass
class Alumno:
    id: str
    nombre: str
    matricula: str
    carrera: str
    cuatrimestre: int
    materias: Dict[str, Materia] = field(default_factory=dict)
    fecha_registro: str = field(default_factory=lambda: datetime.now().isoformat())
    activo: bool = True
    
    def agregar_materia(self, materia: Materia):
        self.materias[materia.id] = materia
    
    def obtener_estadisticas(self) -> Dict:
        total = len(self.materias)
        aprobadas = sum(1 for m in self.materias.values() if m.estado == "APROBADA")
        reprobadas = sum(1 for m in self.materias.values() if m.estado == "REPROBADA")
        pendientes = sum(1 for m in self.materias.values() if m.estado == "PENDIENTE")
        
        return {
            "total": total,
            "aprobadas": aprobadas,
            "reprobadas": reprobadas,
            "pendientes": pendientes
        }
