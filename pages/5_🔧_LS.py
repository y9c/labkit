#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy.optimize import brentq, minimize_scalar

# Streamlit app layout
st.set_page_config(layout="wide")
st.title("Lib size estimation")


@np.vectorize
def estimate_lib_size(N, C):
    # Define the function f(X) = C/X - (1 - exp(-N/X))
    func = lambda X: C / X - (1 - np.exp(-N / X))
    # Try to dynamically find suitable bounds
    lower_bound = C
    upper_bound = N * 10
    if func(lower_bound) * func(upper_bound) > 0:
        res = minimize_scalar(
            lambda X: abs(func(X)),
            bounds=(lower_bound, upper_bound),
            method="bounded",
        )
        return res.x if res.success else None
    else:
        X_solution = brentq(func, lower_bound, upper_bound)
        return X_solution


total_num = st.number_input(
    "Total number of reads:",
    value=None,
    step=1,
    placeholder="Type a number...",
)
uniq_num = st.number_input(
    "Unique number of reads:",
    value=None,
    step=1,
    placeholder="Type a number...",
)


# File uploader widget
if total_num is not None and uniq_num is not None:
    if total_num < uniq_num:
        st.error(
            "The total number of reads should be greater than the unique number."
        )
    else:
        p = 0.9
        N = total_num
        C = uniq_num

        X = estimate_lib_size(N, C)
        xm = -np.log(1 - p) * X

        x1 = np.linspace(0, N, 100)
        y1 = X * (1 - np.exp(-x1 / X))
        x2 = np.linspace(N, xm, 100)
        y2 = X * (1 - np.exp(-x2 / X))

        fig = go.Figure()
        # Solid line before N
        fig.add_trace(
            go.Scatter(
                x=x1,
                y=y1,
                mode="lines",
                line=dict(color="black"),
                showlegend=False,
            )
        )
        # Dashed line after N
        fig.add_trace(
            go.Scatter(
                x=x2,
                y=y2,
                mode="lines",
                line=dict(color="black" if xm > N else "white", dash="dash"),
                showlegend=False,
            )
        )
        # Horizontal line at X
        fig.add_hline(
            y=X, line=dict(color="black", dash="dot", width=0.8), opacity=0.3
        )
        # Scatter points
        fig.add_trace(
            go.Scatter(
                x=[N],
                y=[C],
                mode="markers",
                marker=dict(color="blue", size=100),
                showlegend=False,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[xm],
                y=[p * X],
                mode="markers",
                marker=dict(color="white", line=dict(color="black"), size=100),
                showlegend=False,
            )
        )

        # Annotations
        fig.add_annotation(
            x=N,
            y=C,
            text=f"{N:,}→{C:,}",
            showarrow=True,
            arrowhead=1,
            opacity=0.6,
            font=dict(family="sans serif", size=18, color="RebeccaPurple"),
        )
        fig.add_annotation(
            x=xm,
            y=p * X,
            text=f"{xm:,.0f}→{p * X:,.0f}",
            showarrow=True,
            arrowhead=1,
            opacity=0.6,
            font=dict(family="sans serif", size=18, color="crimson"),
        )

        # Texts
        fig.add_annotation(
            xref="paper",
            x=1,
            y=0.12,
            text=f"# Required reads for {p:.0%}"
            + "<br>"
            + "# Observed unique reads",
            showarrow=False,
            xanchor="right",
            yanchor="bottom",
        )

        fig.update_traces(
            mode="lines",
            hovertemplate=f"%{{y:.2s}}",
            hoverinfo="text + x + y",
        )

        # Axis labels
        fig.update_layout(
            xaxis_title="# Mapped reads",
            yaxis_title="# Unique reads",
            template="simple_white",
            font=dict(
                family="Rockwell",
                size=24,  # Set the font size here
            ),
            hoverlabel=dict(
                bgcolor="white",
                font_size=22,
                font_family="Rockwell",
            ),
        )
        st.plotly_chart(fig, use_container_width=True, height=1000)
