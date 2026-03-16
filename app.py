import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="BizIntelligence Aroma & Grano", layout="wide")
st.title("BI Dashboard: Aroma & Grano")

@st.cache_data
def cargar_datos():
    return pd.read_csv("ventas_pro.csv")

df = cargar_datos()

df = df.drop_duplicates(subset=['id'])
df['cantidad'] = pd.to_numeric(df['cantidad'], errors='coerce')
df['cantidad'] = df['cantidad'].fillna(1)
df['fecha'] = pd.to_datetime(df['fecha'])

df['Ingreso_Bruto'] = df['precio'] * df['cantidad']

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Ventas Totales", f"${df['Ingreso_Bruto'].sum():,.0f}")

with col2:
    st.metric("Pedidos Totales", len(df))

with col3:
    st.metric("Productos Únicos", df['producto'].nunique())

st.divider()
st.header("Sondeo de Categorías")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Productos Únicos", df['producto'].nunique())

with col2:
    st.write(df['tipo'].unique())

with col3:
    st.write(df['producto'].value_counts())

st.text_area(
    "Explicación Paso 1",
    value="En esta sección se realiza un sondeo inicial del dataset para identificar los tipos de productos disponibles y la frecuencia con la que aparecen en las ventas."
)

st.divider()
st.header("Reporte Ejecutivo")

reporte = df.rename(columns={
    'id': 'ID Pedido',
    'producto': 'Producto',
    'Ingreso_Bruto': 'Venta Total ($)'
}).sort_values(by='Venta Total ($)', ascending=False)

st.dataframe(reporte[['ID Pedido', 'Producto', 'Venta Total ($)']].head(10))

st.text_area(
    "Explicación Paso 2",
    value="Se crea un reporte ejecutivo ordenado por el ingreso generado por cada pedido, permitiendo identificar fácilmente los productos con mayor impacto en las ventas."
)

st.sidebar.header("Panel de Auditoría")

tipos = df['tipo'].unique()

filtro_tipo = st.sidebar.multiselect(
    "Filtrar por Tipo",
    options=tipos,
    default=tipos
)

monto_min = st.sidebar.slider(
    "Ventas superiores a",
    0,
    int(df['Ingreso_Bruto'].max()),
    0
)

df_filtrado = df[(df['tipo'].isin(filtro_tipo)) & (df['Ingreso_Bruto'] > monto_min)]

st.divider()
st.header("Pedidos Filtrados")
st.dataframe(df_filtrado)

st.text_area(
    "Explicación Paso 3",
    value="Se aplican filtros dinámicos para analizar únicamente los pedidos que cumplen ciertas condiciones como el tipo de producto y un monto mínimo de ventas."
)

st.divider()
st.header("Análisis Agregado")

resumen = df.groupby('tipo')['Ingreso_Bruto'].agg(['sum','count','mean']).round(2)

st.dataframe(resumen)
st.bar_chart(resumen['sum'], use_container_width=True)

st.text_area(
    "Explicación Paso 4",
    value="Se agrupan los datos por tipo de producto para calcular estadísticas como la suma total de ingresos, la cantidad de ventas y el promedio de ingresos por categoría."
)

st.divider()
st.header("Contacto de Proveedores")

proveedores = pd.DataFrame({
    'producto': ['Espresso','Latte','Capuccino','Muffin','Cold Brew','Pastel de Chocolate'],
    'Proveedor': ['Granos del Cauca','Lácteos Central','Lácteos Central','Trigo & Sal','Refrescantes S.A.','Delicias Doña Ana']
})

df_maestro = pd.merge(df, proveedores, on='producto', how='left')

st.dataframe(df_maestro[['id','producto','Proveedor']])

st.text_area(
    "Explicación Paso 5",
    value="Se realiza una unión entre la tabla de ventas y la tabla de proveedores para identificar qué proveedor está asociado a cada producto vendido."
)