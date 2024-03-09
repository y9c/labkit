#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


import tempfile

import numpy as np
import plotly.express as px
import streamlit as st
from utils.ms import read_ms_mzXML, read_ms_txt

# Streamlit app layout
st.set_page_config(layout="wide")
st.title("MS parser (.mzXML)")


# File uploader widget
uploaded_files = st.file_uploader(
    "Choose a mzXML | txt file",
    accept_multiple_files=True,
    type=["mzXML", "txt"],
)
if uploaded_files is not None and len(uploaded_files) > 0:
    try:
        for uploaded_file in uploaded_files:
            if uploaded_file.name.endswith(".mzXML"):
                ft = "mzXML"
            else:
                ft = "txt"

            with tempfile.NamedTemporaryFile(
                delete=True, suffix="." + ft
            ) as temp_file:
                name_base = uploaded_file.name.rsplit(".", 1)[0]
                temp_file.write(uploaded_file.getvalue())
                temp_file_path = temp_file.name
                if ft == "mzXML":
                    msp = read_ms_mzXML(temp_file_path)
                else:
                    msp = read_ms_txt(temp_file_path)
                data = msp.to_dataframe()
                st.subheader(name_base, divider="rainbow")
                fig = px.line(data, x="mz", y="intensity")
                for group in msp.group_peaks():
                    xs = group[:, 0]
                    ys = group[:, 1]
                    idx = np.argmax(ys)
                    fig.add_annotation(
                        text=f"({xs[idx]:.2f}, {ys[idx]/1000:.2f}k)",
                        showarrow=True,
                        x=xs[idx],
                        y=ys[idx],
                        align="left",
                    )
                fig.update_layout(
                    clickmode="event+select",
                    legend=dict(
                        orientation="h",
                        yanchor="top",
                        y=-0.12,
                        xanchor="center",
                        x=0.5,
                        traceorder="normal",
                        bgcolor=None,
                        borderwidth=0,
                        itemsizing="constant",
                        tracegroupgap=0,
                        entrywidth=1 / 12,
                        entrywidthmode="fraction",
                    ),
                    height=550,
                )
                fig.update_xaxes(showline=True, linewidth=1, linecolor="black")
                fig.update_yaxes(showline=True, linewidth=1, linecolor="black")

                st.plotly_chart(fig, use_container_width=True, height=550)

    except Exception as e:
        st.error(f"An error occurred while parsing the mzXML: {e}")

# hide_streamlit_style = """
#             <style>
#             [data-testid="stToolbar"] {visibility: hidden !important;}
#             footer {visibility: hidden !important;}
#             </style>
#             """
# st.markdown(hide_streamlit_style, unsafe_allow_html=True)
