from __future__ import annotations

from typing import List, Optional, Tuple
from models import Informatico, Tarea, EstadoTarea


class ITService:
    """
    Servicio en memoria: guarda y modifica datos directamente en listas.
    """

    def __init__(self) -> None:
        self.informaticos: List[Informatico] = []
        self.tareas: List[Tarea] = []
        self._next_informatico_id = 1
        self._next_tarea_id = 1

    # -------------------------
    # Helpers
    # -------------------------
    def _find_informatico_index(self, informatico_id: int) -> int:
        for i, inf in enumerate(self.informaticos):
            if inf.id == informatico_id:
                return i
        raise ValueError(f"Informático con id={informatico_id} no existe")

    def _find_tarea_index(self, tarea_id: int) -> int:
        for i, t in enumerate(self.tareas):
            if t.id == tarea_id:
                return i
        raise ValueError(f"Tarea con id={tarea_id} no existe")

    def get_informatico(self, informatico_id: int) -> Informatico:
        idx = self._find_informatico_index(informatico_id)
        return self.informaticos[idx]

    def get_tarea(self, tarea_id: int) -> Tarea:
        idx = self._find_tarea_index(tarea_id)
        return self.tareas[idx]

    # -------------------------
    # CRUD Informáticos
    # -------------------------
    def crear_informatico(self, nombre: str, especialidad: str) -> Informatico:
        nombre = (nombre or "").strip()
        especialidad = (especialidad or "").strip()
        if not nombre:
            raise ValueError("El nombre no puede estar vacío")
        if not especialidad:
            raise ValueError("La especialidad no puede estar vacía")

        inf = Informatico(
            id=self._next_informatico_id,
            nombre=nombre,
            especialidad=especialidad,
        )
        self._next_informatico_id += 1
        self.informaticos.append(inf)
        return inf

    def editar_informatico(self, informatico_id: int, nombre: str, especialidad: str) -> Informatico:
        idx = self._find_informatico_index(informatico_id)
        nombre = (nombre or "").strip()
        especialidad = (especialidad or "").strip()
        if not nombre:
            raise ValueError("El nombre no puede estar vacío")
        if not especialidad:
            raise ValueError("La especialidad no puede estar vacía")

        self.informaticos[idx].nombre = nombre
        self.informaticos[idx].especialidad = especialidad
        return self.informaticos[idx]

    def eliminar_informatico(self, informatico_id: int, desasignar_tareas: bool = True) -> None:
        idx = self._find_informatico_index(informatico_id)
        # Si se elimina, opcionalmente desasignamos tareas
        if desasignar_tareas:
            for t in self.tareas:
                if t.informatico_id == informatico_id:
                    t.informatico_id = None
        else:
            # Si no se desea desasignar, impedir eliminación si tiene tareas
            for t in self.tareas:
                if t.informatico_id == informatico_id:
                    raise ValueError("No se puede eliminar: tiene tareas asignadas")

        self.informaticos.pop(idx)

    def listar_informaticos(self) -> List[Informatico]:
        return list(self.informaticos)

    # -------------------------
    # CRUD Tareas
    # -------------------------
    def crear_tarea(
        self,
        titulo: str,
        descripcion: str,
        estado: EstadoTarea = "Pendiente",
        informatico_id: Optional[int] = None,
    ) -> Tarea:
        titulo = (titulo or "").strip()
        descripcion = (descripcion or "").strip()
        if not titulo:
            raise ValueError("El título no puede estar vacío")
        if not descripcion:
            raise ValueError("La descripción no puede estar vacía")
        if estado not in ("Pendiente", "En progreso", "Finalizada"):
            raise ValueError("Estado inválido")

        if informatico_id is not None:
            _ = self.get_informatico(informatico_id)  # valida existencia

        tarea = Tarea(
            id=self._next_tarea_id,
            titulo=titulo,
            descripcion=descripcion,
            estado=estado,
            informatico_id=informatico_id,
        )
        self._next_tarea_id += 1
        self.tareas.append(tarea)
        return tarea

    def editar_tarea(
        self,
        tarea_id: int,
        titulo: str,
        descripcion: str,
        estado: EstadoTarea,
        informatico_id: Optional[int],
    ) -> Tarea:
        idx = self._find_tarea_index(tarea_id)

        titulo = (titulo or "").strip()
        descripcion = (descripcion or "").strip()
        if not titulo:
            raise ValueError("El título no puede estar vacío")
        if not descripcion:
            raise ValueError("La descripción no puede estar vacía")
        if estado not in ("Pendiente", "En progreso", "Finalizada"):
            raise ValueError("Estado inválido")

        if informatico_id is not None:
            _ = self.get_informatico(informatico_id)  # valida existencia

        t = self.tareas[idx]
        t.titulo = titulo
        t.descripcion = descripcion
        t.estado = estado
        t.informatico_id = informatico_id
        return t

    def eliminar_tarea(self, tarea_id: int) -> None:
        idx = self._find_tarea_index(tarea_id)
        self.tareas.pop(idx)

    def asignar_tarea(self, tarea_id: int, informatico_id: Optional[int]) -> Tarea:
        idx = self._find_tarea_index(tarea_id)
        if informatico_id is not None:
            _ = self.get_informatico(informatico_id)
        self.tareas[idx].informatico_id = informatico_id
        return self.tareas[idx]

    def cambiar_estado_tarea(self, tarea_id: int, estado: EstadoTarea) -> Tarea:
        if estado not in ("Pendiente", "En progreso", "Finalizada"):
            raise ValueError("Estado inválido")
        idx = self._find_tarea_index(tarea_id)
        self.tareas[idx].estado = estado
        return self.tareas[idx]

    def listar_tareas(self) -> List[Tarea]:
        return list(self.tareas)

    # -------------------------
    # Consultas útiles para UI
    # -------------------------
    def tareas_con_nombre_informatico(self) -> List[Tuple[Tarea, str]]:
        """
        Devuelve (tarea, nombre_informatico) donde nombre_informatico puede ser "Sin asignar".
        """
        lookup = {i.id: i.nombre for i in self.informaticos}
        result = []
        for t in self.tareas:
            nombre = lookup.get(t.informatico_id, "Sin asignar")
            result.append((t, nombre))
        return result
