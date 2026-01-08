from dataclasses import dataclass
from typing import Literal, Optional

EstadoTarea = Literal["Pendiente", "En progreso", "Finalizada"]


@dataclass
class Informatico:
    id: int
    nombre: str
    especialidad: str


@dataclass
class Tarea:
    id: int
    titulo: str
    descripcion: str
    estado: EstadoTarea = "Pendiente"
    informatico_id: Optional[int] = None
