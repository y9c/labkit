#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.
#
# Created: 2023-11-14 16:23

import streamlit as st

st.set_page_config(layout="wide")

if "df" not in st.session_state:
    st.session_state.df = {
        "Input": [""],
    }

if "dr" not in st.session_state:
    st.session_state.dr = {
        "RC": [""],
    }

# maketrnas
rc = str.maketrans(
    "ACGTNKMRYSWBVHDXacgtnkmryswbvhdx", "TGCANMKYRSWVBHDXTGCANMKYRSWVBHDX"
)


def reverse_complement(seq):
    if not seq:
        return seq
    return seq.translate(rc)[::-1]


def rc_column(df):
    return {"RC": [reverse_complement(b) for b in df["Input"]]}


col1, col2 = st.columns([1, 1])


with col1:
    st.subheader("Input sequence(s)", divider="rainbow")
    edited_df = st.data_editor(
        st.session_state.df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
    )

st.session_state.df = edited_df
st.session_state.dr = rc_column(edited_df)


with col2:
    st.subheader("Reverse Complement", divider="rainbow")
    st.dataframe(
        st.session_state.dr,
        use_container_width=True,
        height=(len(st.session_state.dr["RC"]) + 1) * 35 + 3,
        hide_index=True,
    )
