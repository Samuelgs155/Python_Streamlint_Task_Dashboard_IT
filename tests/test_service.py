import pytest
from service import ITService


def test_crud_informaticos():
    svc = ITService()
    i1 = svc.crear_informatico("Ana", "Redes")
    assert i1.id == 1

    i2 = svc.crear_informatico("Luis", "Backend")
    assert len(svc.listar_informaticos()) == 2

    svc.editar_informatico(i2.id, "Luis Pérez", "Backend")
    assert svc.get_informatico(i2.id).nombre == "Luis Pérez"

    # Eliminar desasignando tareas
    t = svc.crear_tarea("X", "Y", "Pendiente", i1.id)
    assert t.informatico_id == i1.id

    svc.eliminar_informatico(i1.id, desasignar_tareas=True)
    assert len(svc.listar_informaticos()) == 1
    assert svc.get_tarea(t.id).informatico_id is None


def test_crud_tareas_y_estado():
    svc = ITService()
    i1 = svc.crear_informatico("Ana", "Redes")

    t1 = svc.crear_tarea("Revisar", "Desc", "Pendiente", i1.id)
    assert t1.estado == "Pendiente"

    svc.cambiar_estado_tarea(t1.id, "En progreso")
    assert svc.get_tarea(t1.id).estado == "En progreso"

    svc.asignar_tarea(t1.id, None)
    assert svc.get_tarea(t1.id).informatico_id is None

    svc.editar_tarea(t1.id, "Nuevo", "Nueva desc", "Finalizada", i1.id)
    t1r = svc.get_tarea(t1.id)
    assert t1r.titulo == "Nuevo"
    assert t1r.estado == "Finalizada"
    assert t1r.informatico_id == i1.id

    svc.eliminar_tarea(t1.id)
    assert len(svc.listar_tareas()) == 0


def test_validaciones():
    svc = ITService()
    with pytest.raises(ValueError):
        svc.crear_informatico("", "Redes")

    with pytest.raises(ValueError):
        svc.crear_tarea("", "d", "Pendiente", None)

    with pytest.raises(ValueError):
        svc.crear_tarea("t", "", "Pendiente", None)

    with pytest.raises(ValueError):
        svc.crear_tarea("t", "d", "NO_EXISTE", None)  # estado inválido

    # asignación a informático inexistente
    with pytest.raises(ValueError):
        svc.crear_tarea("t", "d", "Pendiente", 999)
