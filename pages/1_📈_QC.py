#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


from itertools import cycle

import streamlit as st
from utils.qc import extract_img_pdf, parse_multi_pdf

# Streamlit app layout
st.title("QC parser (.pdf)")


# File uploader widget
uploaded_files = st.file_uploader(
    "Choose a PDF file", accept_multiple_files=True, type="pdf"
)
if uploaded_files is not None and len(uploaded_files) > 0:
    # Parse the PDF
    info = parse_multi_pdf(uploaded_files)
    try:
        info = parse_multi_pdf(uploaded_files)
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
            for f in uploaded_files:
                for n, img in extract_img_pdf(f):
                    if n in samples:
                        next(cols).image(img, use_column_width=True, caption=n)

    except Exception as e:
        st.error(f"An error occurred while parsing the PDF: {e}")

# hide_streamlit_style = """
#             <style>
#             [data-testid="stToolbar"] {visibility: hidden !important;}
#             footer {visibility: hidden !important;}
#             </style>
#             """
# st.markdown(hide_streamlit_style, unsafe_allow_html=True)
