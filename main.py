import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from service import ITService

st.set_page_config(page_title="Microservicio IT", layout="wide")


# -------------------------
# Estado en memoria persistente (por sesión)
# -------------------------
def get_service() -> ITService:
    if "svc" not in st.session_state:
        st.session_state.svc = ITService()
        # Datos demo opcionales
        st.session_state.svc.crear_informatico("Ana", "Redes")
        st.session_state.svc.crear_informatico("Luis", "Backend")
        st.session_state.svc.crear_tarea("Revisar router", "Cambiar configuración VLAN", "Pendiente", 1)
        st.session_state.svc.crear_tarea("Deploy API", "Subir a entorno de staging", "En progreso", 2)
    return st.session_state.svc


svc = get_service()

st.title("Microservicio IT 🧰")
st.caption("CRUD en memoria + Dashboard (Streamlit)")

# -------------------------
# Sidebar filtros
# -------------------------
st.sidebar.header("Filtros 🔎")

estados = ["(Todos)", "Pendiente", "En progreso", "Finalizada"]
filtro_estado = st.sidebar.selectbox("Estado", estados, index=0)

informaticos = svc.listar_informaticos()
inf_options = ["(Todos)"] + [f"{i.id} - {i.nombre}" for i in informaticos] + ["(Sin asignar)"]
filtro_inf = st.sidebar.selectbox("Informático", inf_options, index=0)

# -------------------------
# Helpers UI
# -------------------------
def tareas_to_df():
    rows = []
    for t, nombre_inf in svc.tareas_con_nombre_informatico():
        rows.append(
            {
                "id": t.id,
                "titulo": t.titulo,
                "descripcion": t.descripcion,
                "estado": t.estado,
                "informatico": nombre_inf,
                "informatico_id": t.informatico_id,
            }
        )
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(columns=["id", "titulo", "descripcion", "estado", "informatico", "informatico_id"])
    return df


def aplicar_filtros(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if filtro_estado != "(Todos)":
        out = out[out["estado"] == filtro_estado]

    if filtro_inf == "(Sin asignar)":
        out = out[out["informatico_id"].isna()]
    elif filtro_inf != "(Todos)":
        inf_id = int(filtro_inf.split(" - ")[0])
        out = out[out["informatico_id"] == inf_id]

    return out


def informatico_selectbox(label: str, key: str, allow_none: bool = True):
    options = []
    if allow_none:
        options.append(("Sin asignar", None))
    for i in svc.listar_informaticos():
        options.append((f"{i.id} - {i.nombre}", i.id))
    display = [o[0] for o in options]
    selected = st.selectbox(label, display, key=key)
    return dict(options)[selected]


# -------------------------
# Sección: CRUD Informáticos
# -------------------------
st.subheader("Gestión de Informáticos 👩‍💻👨‍💻")

colA, colB = st.columns([1, 1])

with colA:
    st.markdown("### Crear informático")
    with st.form("form_crear_inf", clear_on_submit=True):
        nombre = st.text_input("Nombre")
        especialidad = st.text_input("Especialidad")
        submitted = st.form_submit_button("Crear")
        if submitted:
            try:
                svc.crear_informatico(nombre, especialidad)
                st.success("Informático creado")
                st.rerun()
            except Exception as e:
                st.error(str(e))

with colB:
    st.markdown("### Editar / Eliminar informático")
    inf_list = svc.listar_informaticos()
    if not inf_list:
        st.info("No hay informáticos")
    else:
        selected = st.selectbox(
            "Selecciona un informático",
            [f"{i.id} - {i.nombre} ({i.especialidad})" for i in inf_list],
            key="inf_edit_select",
        )
        inf_id = int(selected.split(" - ")[0])
        inf_obj = svc.get_informatico(inf_id)

        with st.form("form_editar_inf"):
            nombre_e = st.text_input("Nombre", value=inf_obj.nombre)
            esp_e = st.text_input("Especialidad", value=inf_obj.especialidad)
            c1, c2 = st.columns(2)
            ok = c1.form_submit_button("Guardar cambios")
            borrar = c2.form_submit_button("Eliminar")

            if ok:
                try:
                    svc.editar_informatico(inf_id, nombre_e, esp_e)
                    st.success("Informático actualizado")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

            if borrar:
                try:
                    svc.eliminar_informatico(inf_id, desasignar_tareas=True)
                    st.warning("Informático eliminado (tareas desasignadas)")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

st.divider()

# -------------------------
# Sección: CRUD Tareas
# -------------------------
st.subheader("Gestión de Tareas 📝")

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### Crear tarea")
    with st.form("form_crear_tarea", clear_on_submit=True):
        titulo = st.text_input("Título")
        descripcion = st.text_area("Descripción")
        estado = st.selectbox("Estado", ["Pendiente", "En progreso", "Finalizada"])
        inf_id = informatico_selectbox("Asignar a", key="crear_tarea_inf", allow_none=True)
        submitted = st.form_submit_button("Crear tarea")
        if submitted:
            try:
                svc.crear_tarea(titulo, descripcion, estado, inf_id)
                st.success("Tarea creada")
                st.rerun()
            except Exception as e:
                st.error(str(e))

with col2:
    st.markdown("### Editar / Eliminar tarea")
    tareas = svc.listar_tareas()
    if not tareas:
        st.info("No hay tareas")
    else:
        selected = st.selectbox(
            "Selecciona una tarea",
            [f"{t.id} - {t.titulo} ({t.estado})" for t in tareas],
            key="tarea_edit_select",
        )
        tarea_id = int(selected.split(" - ")[0])
        tarea_obj = svc.get_tarea(tarea_id)

        with st.form("form_editar_tarea"):
            titulo_e = st.text_input("Título", value=tarea_obj.titulo)
            desc_e = st.text_area("Descripción", value=tarea_obj.descripcion)
            estado_e = st.selectbox(
                "Estado",
                ["Pendiente", "En progreso", "Finalizada"],
                index=["Pendiente", "En progreso", "Finalizada"].index(tarea_obj.estado),
            )
            inf_id_e = informatico_selectbox("Asignar a", key="editar_tarea_inf", allow_none=True)

            c1, c2, c3 = st.columns(3)
            ok = c1.form_submit_button("Guardar cambios")
            cambiar_estado = c2.form_submit_button("Solo cambiar estado")
            borrar = c3.form_submit_button("Eliminar")

            if ok:
                try:
                    svc.editar_tarea(tarea_id, titulo_e, desc_e, estado_e, inf_id_e)
                    st.success("Tarea actualizada")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

            if cambiar_estado:
                try:
                    svc.cambiar_estado_tarea(tarea_id, estado_e)
                    st.success("Estado actualizado")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

            if borrar:
                try:
                    svc.eliminar_tarea(tarea_id)
                    st.warning("Tarea eliminada")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

st.divider()

# -------------------------
# Tabla tareas + Dashboard
# -------------------------
st.subheader("Dashboard 📊")

df = tareas_to_df()
df_f = aplicar_filtros(df)

left, right = st.columns([2, 1])

with left:
    st.markdown("### Tabla de tareas")
    st.dataframe(
        df_f[["id", "titulo", "descripcion", "estado", "informatico"]].sort_values("id"),
        use_container_width=True,
        hide_index=True,
    )

with right:
    # KPI porcentaje finalizadas (global, sin filtros)
    total = len(df)
    finalizadas = int((df["estado"] == "Finalizada").sum()) if total else 0
    pct = (finalizadas / total * 100) if total else 0
    st.metric("✅ % tareas finalizadas", f"{pct:.1f}%", f"{finalizadas}/{total}")

# Gráficos (global, sin filtros para visión general)
st.markdown("### Gráficos")

c1, c2 = st.columns(2)

with c1:
    st.markdown("#### Tareas por estado")
    estado_counts = df["estado"].value_counts().reindex(["Pendiente", "En progreso", "Finalizada"]).fillna(0)

    fig1 = plt.figure()
    plt.bar(estado_counts.index, estado_counts.values)
    plt.xlabel("Estado")
    plt.ylabel("Cantidad")
    st.pyplot(fig1)

with c2:
    st.markdown("#### Tareas por informático")
    inf_counts = df["informatico"].value_counts()

    fig2 = plt.figure()
    plt.bar(inf_counts.index, inf_counts.values)
    plt.xticks(rotation=30, ha="right")
    plt.xlabel("Informático")
    plt.ylabel("Cantidad")
    st.pyplot(fig2)

st.caption("Nota: Los datos viven en memoria (listas). Se reinician al reiniciar el servidor o la sesión.")
