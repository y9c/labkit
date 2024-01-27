import streamlit as st

st.set_page_config(page_title="Hello", page_icon="👋", layout="wide")

st.write("# Welcome! 👋")

st.sidebar.success("Select a app on the sidebar.")

st.markdown(
    """
    Tools by YC. still under development.
"""
)
