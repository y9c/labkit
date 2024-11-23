import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Lab Tools",
    page_icon="🛠️",
    layout="wide",
)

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
