import streamlit as st
import pandas as pd
from datetime import date, datetime
from pathlib import Path

# -----------------------------------
# CONFIGURACIÓN
# -----------------------------------

st.set_page_config(
    page_title="Control Agrícola Senegal",
    page_icon="🌾",
    layout="wide"
)

EXCEL_FILE = "registro_agricola.xlsx"

COSTE_JORNAL = 3500

TRABAJOS = [
    "Preparación terreno",
    "Plantación",
    "Riego",
    "Fertilización",
    "Tratamiento fitosanitario",
    "Escarda",
    "Recolección",
    "Carga camión",
    "Otro"
]

MAQUINARIA = [
    "Ninguna",
    "Tractor",
    "Motobomba",
    "Generador",
    "Pulverizador",
    "Otra"
]

# -----------------------------------
# FUNCIONES
# -----------------------------------

def cargar_datos():
    if Path(EXCEL_FILE).exists():
        return pd.read_excel(EXCEL_FILE)

    return pd.DataFrame(columns=[
        "Fecha",
        "Finca",
        "Parcela",
        "Cultivo",
        "Trabajo",
        "Personal Fijo",
        "Jornaleros",
        "Coste Jornaleros",
        "Maquinaria",
        "Horas",
        "Observaciones"
    ])


def guardar_datos(df):
    df.to_excel(EXCEL_FILE, index=False)


# -----------------------------------
# TÍTULO
# -----------------------------------

st.title("🌾 Control Agrícola Senegal")

st.markdown("---")

# -----------------------------------
# SELECCIÓN FINCA
# -----------------------------------

finca = st.selectbox(
    "🏡 Finca",
    ["Guelor", "Sipane", "Thienaba"]
)

# Parcelas

if finca == "Guelor":

    parcelas = [f"G{i}" for i in range(1, 56)]

    cultivo = "Cebolla"

elif finca == "Sipane":

    parcelas = [f"S{i}" for i in range(5, 21)]

    cultivo = "Cebolla"

else:

    parcelas = [f"T{i}" for i in range(1, 27)]

    cultivo = st.selectbox(
        "🌱 Cultivo",
        ["Papaya", "Pimiento", "Cebolla"]
    )

# -----------------------------------
# FORMULARIO
# -----------------------------------

with st.form("registro", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:

        fecha = st.date_input(
            "📅 Fecha",
            value=date.today()
        )

        parcela = st.selectbox(
            "📍 Parcela",
            parcelas
        )

        trabajo = st.selectbox(
            "🔧 Trabajo",
            TRABAJOS
        )

        personal_fijo = st.number_input(
            "👨‍🌾 Personal fijo",
            min_value=0,
            value=0
        )

        jornaleros = st.number_input(
            "👷 Jornaleros",
            min_value=0,
            value=0
        )

    with col2:

        maquinaria = st.selectbox(
            "🚜 Maquinaria",
            MAQUINARIA
        )

        horas = st.number_input(
            "⏱️ Horas trabajadas",
            min_value=0.5,
            max_value=24.0,
            step=0.5,
            value=8.0
        )

        observaciones = st.text_area(
            "📝 Observaciones"
        )

    coste_jornaleros = jornaleros * COSTE_JORNAL

    st.info(
        f"💰 Coste jornaleros: {coste_jornaleros:,.0f} CFA"
    )

    guardar = st.form_submit_button(
        "✅ Guardar Registro",
        use_container_width=True
    )

    if guardar:

        df = cargar_datos()

        nuevo = pd.DataFrame([{
            "Fecha": fecha,
            "Finca": finca,
            "Parcela": parcela,
            "Cultivo": cultivo,
            "Trabajo": trabajo,
            "Personal Fijo": personal_fijo,
            "Jornaleros": jornaleros,
            "Coste Jornaleros": coste_jornaleros,
            "Maquinaria": maquinaria,
            "Horas": horas,
            "Observaciones": observaciones
        }])

        df = pd.concat(
            [df, nuevo],
            ignore_index=True
        )

        guardar_datos(df)

        st.success("Registro guardado correctamente")

# -----------------------------------
# REGISTROS
# -----------------------------------

st.markdown("---")

st.subheader("📋 Últimos registros")

df = cargar_datos()

if not df.empty:

    st.dataframe(
        df.sort_index(ascending=False).head(20),
        use_container_width=True
    )

    with open(EXCEL_FILE, "rb") as file:

        st.download_button(
            "📥 Descargar Excel",
            file.read(),
            file_name=f"Registro_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# -----------------------------------
# DASHBOARD
# -----------------------------------

if not df.empty:

    st.markdown("---")

    st.subheader("📊 Resumen")

    total_registros = len(df)

    total_jornaleros = df["Jornaleros"].sum()

    total_coste = df["Coste Jornaleros"].sum()

    total_horas = df["Horas"].sum()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Registros",
        total_registros
    )

    c2.metric(
        "Jornaleros",
        int(total_jornaleros)
    )

    c3.metric(
        "Coste Total",
        f"{total_coste:,.0f} CFA"
    )

    c4.metric(
        "Horas",
        f"{total_horas:.1f}"
    )

    st.markdown("### Coste por finca")

    coste_finca = (
        df.groupby("Finca")["Coste Jornaleros"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(coste_finca)