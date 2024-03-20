#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2024 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.
#
# Created: 2024-03-15 18:10


import streamlit as st
import streamlit_authenticator as stauth

# Create the SQL connection to pets_db as specified in your secrets file.
conn = st.connection("seq_db", type="sql")

# Insert some data with conn.session.
with conn.session as s:
    s.execute(
        "CREATE TABLE IF NOT EXISTS libraries (sample_id TEXT, person TEXT, i7 TEXT, i5 TEXT);"
    )
    # s.execute("DELETE FROM libraries;")
    samples = {"A1": "yiding", "A2": "yiding", "C2": "yec", "test3": "yec"}

    for k, v in samples.items():
        exists = s.execute(
            "SELECT 1 FROM libraries WHERE sample_id = :sample_id LIMIT 1;",
            params=dict(sample_id=k),
        ).fetchone()
        if exists:
            continue
        s.execute(
            "INSERT INTO libraries (sample_id, person) VALUES (:sample_id, :person);",
            params=dict(sample_id=k, person=v),
        )
        s.commit()


data = conn.query("select * from libraries")
print(data.set_index("sample_id"))
df = st.data_editor(
    data.set_index("sample_id"),
    num_rows="dynamic",
    use_container_width=True,
    hide_index=False,
)
