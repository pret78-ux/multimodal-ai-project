import pandas as pd
import streamlit as st

st.title("SOCIALMIND AI - Vision Pipeline")
st.write("Student: Lana Hachem | Model: gemini-3.5-flash-lite")
df = pd.read_csv("outputs/image_objects.csv")
selected = st.selectbox("Select image:", sorted(df["image_id"].unique()))
col1, col2 = st.columns(2)
col1.image(f"data/images/{selected}.jpg", caption="Original")
col2.image(f"outputs/annotated/{selected}_annotated.jpg", caption="Annotated")
st.dataframe(df[df["image_id"] == selected])
st.bar_chart(df["label"].value_counts())
st.bar_chart(df["color"].value_counts())
