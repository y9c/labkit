import streamlit as st
import streamlit.components.v1 as components

# Page configuration
st.set_page_config(
    page_title="Lab Tools",
    page_icon="🛠️",
    layout="wide",
)

# Include Google Analytics tracking code
with open("google_analytics.html", "r") as f:
    html_code = f.read()
    components.html(html_code, height=0)

# Add the UChicago logo at the top
st.image(
    "https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/1/2295/files/2023/09/University-Logo_1Color_DarkGreystone_RGB.png",
    width=300,  # Adjust width if necessary
)

# Main Title and Introduction
st.write("# Welcome to Lab Tools! 🛠️")

st.markdown(
    """
    **Explore powerful tools to streamline your workflow.**  
    This platform is under active development, so stay tuned for updates!
    """
)

# Sidebar Message
st.sidebar.success("Use the sidebar to select an app.")


# Features Section
st.markdown(
    """
    ## Features
    - 🧩 **MS Tools:** Mass spectrum
    - 🛠️ **qPCR Tools:** qPCR file parsing for Roche machines
    """
)

# Footer
st.markdown("---")
st.markdown(
    """
    © 2024 Tools for Wet-Lab | Built by Chang Ye at the University of Chicago
    """
)

st.snow()
# st.balloons()

