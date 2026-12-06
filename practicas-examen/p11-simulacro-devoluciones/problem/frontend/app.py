"""Frontend Streamlit (HECHO, no tocar).

Arranque, desde la raiz del proyecto:  uv run streamlit run frontend/app.py
Necesita la API en marcha (uv run uvicorn app.main:app).
"""
import streamlit as st

import cliente_api

COLORES = {"bajo": "green", "medio": "orange", "alto": "red"}
TEXTOS = {"bajo": "RIESGO BAJO", "medio": "RIESGO MEDIO", "alto": "RIESGO ALTO"}

st.set_page_config(page_title="Riesgo de devolución", page_icon="🛍️")
st.title("🛍️ ¿Devolverá el cliente este pedido?")
st.caption("Datos sintéticos · Simulacro de examen · Operación de Modelos (MUIAAp)")

with st.form("pedido"):
    col1, col2 = st.columns(2)
    precio = col1.number_input("Precio (EUR)", min_value=0.0, max_value=10000.0, value=59.9)
    categoria = col2.selectbox("Categoría", ["ropa", "calzado", "electronica", "hogar"])
    dias = col1.number_input("Días de entrega", min_value=0, max_value=100, value=3)
    devoluciones = col2.number_input("Devoluciones previas", min_value=0, max_value=200, value=2)
    valoracion = col1.number_input("Valoración del producto", min_value=0.0, max_value=10.0, value=4.2)
    talla = col2.checkbox("Talla distinta de la habitual")
    primera = col2.checkbox("Primera compra del cliente")
    enviado = st.form_submit_button("Calcular riesgo", type="primary")

if enviado:
    valores = {
        "precio_eur": precio,
        "categoria": categoria,
        "dias_entrega": dias,
        "talla_distinta": talla,
        "devoluciones_previas": devoluciones,
        "valoracion_producto": valoracion,
        "es_primera_compra": primera,
    }
    with st.spinner("Consultando la API..."):
        respuesta = cliente_api.consultar(valores)

    if respuesta.ok:
        prediccion = respuesta.prediccion
        st.metric("Probabilidad de devolución", f"{prediccion.probabilidad_devolucion:.0%}")
        st.markdown(f"Estado: :{COLORES[prediccion.riesgo]}[**{TEXTOS[prediccion.riesgo]}**]")
        st.caption(f"Modelo {prediccion.version_modelo}")
    else:
        st.error("No se ha podido calcular el riesgo:")
        for mensaje in respuesta.errores:
            st.markdown(f"- {mensaje}")
