#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


import streamlit as st

from run import parse_qc_pdf

# Streamlit app layout
st.title("PDF Quality Control Data Parser")


# File uploader widget
uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")
if uploaded_file is not None:
    # Parse the PDF
    try:
        info = parse_qc_pdf(uploaded_file)
        # Display the table
        st.write("Parsed Table:")
        st.dataframe(info)
    except Exception as e:
        st.error(f"An error occurred while parsing the PDF: {e}")

hide_streamlit_style = """
            <style>
            [data-testid="stToolbar"] {visibility: hidden !important;}
            footer {visibility: hidden !important;}
            </style>
            """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)
