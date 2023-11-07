#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


from itertools import cycle

import streamlit as st

from run import extract_img_pdf, parse_qc_pdf

# Streamlit app layout
st.title("PDF Quality Control Data Parser")


# File uploader widget
uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")
if uploaded_file is not None:
    # Parse the PDF
    try:
        info = parse_qc_pdf(uploaded_file)
        # Display the table
        samples = info["nM"].keys()
        st.write("Parsed Table:")
        st.dataframe(
            info,
            use_container_width=True,
            height=(len(samples) + 1) * 35 + 3,
        )

        if st.button("Extract Images"):
            st.write("Parsed Images:")
            cols = cycle(st.columns(3))
            for n, img in extract_img_pdf(uploaded_file):
                if n in samples:
                    next(cols).image(img, use_column_width=True, caption=n)

    except Exception as e:
        st.error(f"An error occurred while parsing the PDF: {e}")

hide_streamlit_style = """
            <style>
            [data-testid="stToolbar"] {visibility: hidden !important;}
            footer {visibility: hidden !important;}
            </style>
            """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)
