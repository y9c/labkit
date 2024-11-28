#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


from itertools import cycle

import streamlit as st
from utils.qc import extract_img_pdf, parse_multi_pdf

# Streamlit app layout
st.set_page_config(layout="wide")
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
        # st.dataframe(
        #     info,
        #     use_container_width=False,
        #     height=(len(samples) + 1) * 35 + 3,
        # )

        info["dillution"] = {k: 1.0 for k in info["nM"]}
        placeholder = st.empty()
        edited_df = placeholder.data_editor(
            info,
            use_container_width=False,
            height=(len(samples) + 1) * 35 + 3,
        )
        # Check if there are changes in the editor
        if st.button("Update table"):
            if edited_df is not None:
                info["dillution"] = edited_df["dillution"]
                real = {}
                for k, v in edited_df["dillution"].items():
                    try:
                        real[k] = v * edited_df["nM"].get(k, None)
                    except:
                        pass
                info["real nM"] = real
            edited_df = placeholder.data_editor(
                info,
                use_container_width=False,
                height=(len(samples) + 1) * 35 + 3,
            )

        n_cols = st.number_input(
            "How many images per row?",
            value=3,
            min_value=1,
            max_value=4,
            step=1,
        )

        col1, col2, col3 = st.columns(3)
        dm = col1.checkbox("Dark Mode", value=False)
        tl = col2.checkbox("Embed Title", value=False)
        tp = col3.checkbox("Transparent Background", value=False)

        if st.button("Extract Images"):
            st.write("Parsed Images:")
            cols = cycle(st.columns(int(n_cols)))
            for f in uploaded_files:
                for n, img in extract_img_pdf(
                    f, mode="Dark" if dm else "Light", title=tl, transparent=tp
                ):
                    if n in samples:
                        next(cols).image(
                            img, use_container_width=True, caption="" if tl else n
                        )

    except Exception as e:
        st.error(f"An error occurred while parsing the PDF: {e}")

# hide_streamlit_style = """
#             <style>
#             [data-testid="stToolbar"] {visibility: hidden !important;}
#             footer {visibility: hidden !important;}
#             </style>
#             """
# st.markdown(hide_streamlit_style, unsafe_allow_html=True)
