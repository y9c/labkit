import pandas as pd
import plotly.express as px
import streamlit as st

# Page configuration
st.set_page_config(page_title="Sequencing Barcode 🧬", layout="wide")

# Title and instructions
st.title("Sequencing Barcode 🧬")

with st.expander("📝 Barcode Usage"):
    st.header("📝 Barcode Usage", divider="rainbow")

    st.markdown(
        """
    #### 📝 What is a Barcode? 

    Barcodes (index sequences) allow multiple libraries to be pooled and sequenced together in a single run. Barcodes are added during library preparation and can either be:
    - **Single-indexed:** One index sequence (i7).
    - **Dual-indexed:** Two index sequences (i7 and i5).
    """
    )

    st.markdown(
        """
    #### 📝 What is a Barcode orientation? 
    """
    )

    st.markdown("""
    When sequencing a dual-indexed library, there are four main steps:

    Read 1 -- **Index 1 Read (i7)** -- **Index 2 Read (i5)** -- Read 2
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("##### The Forward-Strand Workflow")
        st.image("data/forward_workflow.png", use_container_width=True)
        st.markdown("""
        Note: In sequencing index 2 forward strand bends over to hybridize to the flow cell through the P5 adapter sequence. The P5 oligo on the flow cell acts as a primer to read the i5 index.
        """)

    with col2:
        st.markdown("##### The Reverse-Complement Workflow")
        st.image("data/reverse_workflow.png", use_container_width=True)
        st.markdown("""
        Note: In the reverse-complement workflow, the i7 index is read on the forward strand, but the i5 index is read on the complementary strand.
        """)

    st.markdown(
        """
    #### 📝 Which Orientation to Use?

    **Depending on the sequencer being used, we will require the i5 indexes in your sample sheet to be in either the forward or reverse-complement orientation.**

    > - **MiSeq**: the MiSeq uses a forward-strand workflow, and requires the i5 indexes to be written in the **forward orientation**.
    > - **NovaSeq X Plus**: the NovaSeq X Plus uses a reverse-complement workflow, however, it requires the i5 indexes in the **forward orientation** because the software will automatically reverse-complement the i5 indexes.
    > - **NovaSeq 6000**: the NovaSeq 6000 uses a reverse-complement workflow, and requires the i5 indexes to be written in the **reverse-complement** orientation.
    > - **NextSeq 2000**: the NextSeq 2000 uses a reverse-complement workflow, however, it requires the i5 indexes in the **forward orientation** because the software will automatically reverse-complement the i5 indexes.
    > - **NextSeq 500**: the NextSeq 500 uses a reverse-complement workflow, and requires the i5 indexes to be written in the **reverse-complement** orientation.

    """
    )


## common setting start


# Load whitelist from the barcode TSV
@st.cache_data
def load_whitelist(file_path):
    df = pd.read_csv(file_path, sep="\t")
    df["Paired"] = df["Paired"].astype(bool)
    # if there the indexName columns is not empty but the i7Name / i5Name is empty, fill the i7Name / i5Name with indexName+i7/i5
    df["i7Name"] = df.apply(
        lambda x: x["IndexName"] + "-i7"
        if pd.notna(x["IndexName"]) and pd.isna(x["i7Name"]) and x["Paired"]
        else x["i7Name"],
        axis=1,
    )
    df["i5Name"] = df.apply(
        lambda x: x["IndexName"] + "-i5"
        if pd.notna(x["IndexName"]) and pd.isna(x["i5Name"]) and x["Paired"]
        else x["i5Name"],
        axis=1,
    )
    return df


def reverse_complement(seq):
    complement = str.maketrans("ACGT", "TGCA")
    return seq.translate(complement)[::-1]


# Whitelist file path
whitelist_path = "data/barcode.tsv"
whitelist_df = load_whitelist(whitelist_path)

# Determine kit types based on the Paired column and presence of i7Seq and i5Seq
kit_types = {
    "separate": whitelist_df[
        (whitelist_df["i7Seq"].isna() | whitelist_df["i5Seq"].isna())
    ]["KitName"].unique(),
    "combined": whitelist_df[
        (whitelist_df["i7Seq"].notna()) & (whitelist_df["i5Seq"].notna())
    ]["KitName"].unique(),
}

# Map barcode pairs to their corresponding kits and indices, including unpaired combinations
kit_info = {}

# Iterate over the whitelist DataFrame
for _, row in whitelist_df.iterrows():
    row = row.to_dict()
    i7 = row["i7Seq"]
    i5 = row["i5Seq"]
    kit_name_index = f"{row['KitName']}({row['IndexName']})"

    # Handle paired barcodes
    if pd.notna(i7) and pd.notna(i5):
        key = (i7, i5)
        if key not in kit_info:
            kit_info[key] = set()
        kit_info[key].add(kit_name_index)

    # Handle unpaired i7
    if pd.notna(i7) and pd.isna(i5):
        key = (i7, None)
        if key not in kit_info:
            kit_info[key] = set()
        kit_info[key].add(kit_name_index)

    # Handle unpaired i5
    if pd.isna(i7) and pd.notna(i5):
        key = (None, i5)
        if key not in kit_info:
            kit_info[key] = set()
        kit_info[key].add(kit_name_index)

# Convert sets to joined strings with "||"
kit_info = {key: " || ".join(sorted(value)) for key, value in kit_info.items()}


# Platform configurations with named color encoding
platform_config = {
    "NovaSeq X Plus": {
        "workflow": "Reverse",
        "i5_orientation": "Forward",
        "chemistry": "Two-channel",
        "color_map": {"A": ["blue"], "C": ["blue", "green"], "G": [], "T": ["green"]},
    },
    "NextSeq 2000": {
        "workflow": "Reverse",
        "i5_orientation": "Forward",
        "chemistry": "Two-channel",
        "color_map": {"A": ["blue"], "C": ["blue", "green"], "G": [], "T": ["green"]},
    },
    "NovaSeq 6000": {
        "workflow": "Reverse",
        "i5_orientation": "Reverse",
        "chemistry": "Two-channel",
        "color_map": {"A": ["red"], "C": ["red", "green"], "G": [], "T": ["green"]},
    },
    "NextSeq 500": {
        "workflow": "Reverse",
        "i5_orientation": "Reverse",
        "chemistry": "Two-channel",
        "color_map": {"A": ["red"], "C": ["red", "green"], "G": [], "T": ["green"]},
    },
    "HiSeq": {
        "workflow": "Forward",
        "i5_orientation": "Forward",
        "chemistry": "Four-channel",
        "color_map": {"A": ["red"], "C": ["red"], "G": ["green"], "T": ["green"]},
    },
    "MiSeq": {
        "workflow": "Forward",
        "i5_orientation": "Forward",
        "chemistry": "Four-channel",
        "color_map": {"A": ["red"], "C": ["red"], "G": ["green"], "T": ["green"]},
    },
    "iSeq 100": {
        "workflow": "Forward",
        "i5_orientation": "Forward",
        "chemistry": "One-channel",
        "color_map": {"A": ["blue"], "C": ["red", "green"], "G": [], "T": ["green"]},
    },
    # the detection channels for emission are centered at approximately 532, 570, 635, and 670 nm, respectively.
    "AVITI": {
        "workflow": "Forward",
        "i5_orientation": "Forward",
        "chemistry": "Two-channel",
        "color_map": {
            "A": ["red"],
            "C": ["yellowgreen"],
            "G": ["redorange"],
            "T": ["green"],
        },
    },
}

# Map named colors to specific hex values for Plotly
plotly_color_map = {
    "red": "#E15759",
    "blue": "#4E79A7",
    "green": "#76B041",
    "yellowgreen": "#FFD92F",
    "redorange": "#FF9D98",
}

fill_i5 = {
    # is small RNA or not
    "Reverse": {False: "CGAGATCT", True: "GGGGGGGG"},
    "Forward": {False: "TCTTTCCC", True: "GTTCAGAG"},
}

## common setting end


with st.expander("🔧 Barcode Generator", expanded=False):
    # Select sequencing platform
    st.header("🔧 Barcode Generator", divider="rainbow")

    platform = st.radio(
        "1.Choose your sequencing platform:",
        options=list(platform_config.keys()),
        index=list(platform_config.keys()).index("NovaSeq X Plus"),
        horizontal=True,
    )

    workflow = platform_config[platform]["workflow"]
    i5_orientation = platform_config[platform]["i5_orientation"]

    # Create two columns for kit type and kit name selection
    col1, col2 = st.columns(2)

    # Select kit type in the first column
    with col1:
        selected_kit_type = st.selectbox(
            "2.Select Kit Type", options=list(kit_types.keys())
        )

    # Select kit name based on selected kit type in the second column
    with col2:
        selected_kit_name = st.selectbox(
            "3.Select Kit Name", options=kit_types[selected_kit_type]
        )

    kit_df = whitelist_df[whitelist_df["KitName"] == selected_kit_name]

    # Update options for i7 and i5 based on selected KitName
    index_options = kit_df["IndexName"].dropna().unique()
    i7_options = kit_df["i7Name"].dropna().unique()
    i5_options = kit_df["i5Name"].dropna().unique()

    if selected_kit_type == "separate":
        # Initialize the input DataFrame with an additional column for small RNA
        df_input = pd.DataFrame(columns=["i7Name", "i5Name", "is_small_rna"])
        # Editable data editor for user input with selectbox columns and a checkbox
        df_input = st.data_editor(
            df_input,
            num_rows="dynamic",
            column_config={
                "i7Name": st.column_config.SelectboxColumn(
                    label="i7 Name", options=i7_options, required=True
                ),
                "i5Name": st.column_config.SelectboxColumn(
                    label="i5 Name", options=i5_options, required=False
                ),
                "is_small_rna": st.column_config.CheckboxColumn(
                    label="Small RNA i5?", help="Check if this is a small RNA library"
                ),
            },
            use_container_width=True,
            hide_index=True,
        )
    else:
        df_input = pd.DataFrame(columns=["IndexName", "i7Name", "i5Name"])
        df_input = st.data_editor(
            df_input,
            num_rows="dynamic",
            column_config={
                "IndexName": st.column_config.SelectboxColumn(
                    label="Index Name", options=index_options, required=True
                ),
                "i7Name": st.column_config.SelectboxColumn(
                    label="i7 Name", options=i7_options, required=False
                ),
                "i5Name": st.column_config.SelectboxColumn(
                    label="i5 Name", options=i5_options, required=False
                ),
            },
            use_container_width=True,
            hide_index=True,
        )

    # Function to auto-fill i5 sequence if not provided or if small RNA
    def auto_fill_i5(workflow, is_small_rna):
        return fill_i5[workflow][is_small_rna]

    # Generate i7 and i5 sequences based on user selection
    def generate_sequences(df_input):
        generated_rows = []

        for _, row in df_input.iterrows():
            index_name = row.get("IndexName", "")
            i7_name = row.get("i7Name", "")
            i5_name = row.get("i5Name", "")
            if i7_name is None:
                i7_name = ""
            if i5_name is None:
                i5_name = ""
            if index_name != "" and i7_name == "":
                i7_name = kit_df.loc[
                    kit_df["IndexName"] == index_name, "i7Name"
                ].values[0]
            if index_name != "" and i5_name == "":
                i5_name = kit_df.loc[
                    kit_df["IndexName"] == index_name, "i5Name"
                ].values[0]
            is_small_rna = row.get("is_small_rna", False)

            # Find sequences based on names
            i7_seq = kit_df.loc[kit_df["i7Name"] == i7_name, "i7Seq"].values

            i5_seq = kit_df.loc[kit_df["i5Name"] == i5_name, "i5Seq"].values

            # Auto-fill i5 sequence if not provided or if small RNA
            if i5_name == "" or i5_seq.size == 0 or is_small_rna:
                i5_seq = auto_fill_i5(workflow, is_small_rna)
            else:
                i5_seq = i5_seq[0]

            # Determine i5 sequence orientation
            if i5_orientation == "Reverse":
                i5_seq = reverse_complement(i5_seq)

            generated_rows.append(
                {
                    "KitName": selected_kit_name,
                    "indexName": index_name,
                    "i7Name": i7_name,
                    "i5Name": i5_name,
                    "i7Seq": i7_seq[0] if i7_seq.size > 0 else "",
                    "i5Seq": i5_seq,
                }
            )

        return pd.DataFrame(generated_rows)

    # Generate sequences and display results
    if not df_input.empty:
        df_results = generate_sequences(df_input)
        st.subheader("Generated Barcode Sequences")
        st.dataframe(df_results, use_container_width=True)
    else:
        st.info("Please select i7 and i5 names to generate sequences.")


# code for Barcode Validation (Begin from here)


def validate_barcodes():
    max_len = 8
    validated_rows = []

    def is_empty(s):
        if s is None:
            return True
        elif isinstance(s, str):
            return s.strip() == ""
        else:
            return False

    for _, row in df_input.iterrows():
        i7, i5 = row.get("i7Seq", ""), row.get("i5Seq", "")

        # convert i7 and i5 to upper case and remove whitespace
        i7 = i7.strip().replace(" ", "").upper() if isinstance(i7, str) else ""
        i5 = i5.strip().replace(" ", "").upper() if isinstance(i5, str) else ""

        sample = row.get("Sample", "")
        if sample is None:
            sample = ""
        else:
            sample = sample.replace(".", "-").replace("_", "-")

        data = row.get("Data", 0)
        try:
            data = float(data)
        # or TypeError, ValueError
        except (TypeError, ValueError):
            data = 0

        empty_i7 = is_empty(i7)
        empty_i5 = is_empty(i5)
        i5_autofilled = False

        # Skip rows with both empty i7 and i5
        if empty_i7 and empty_i5:
            validated_rows.append(
                {
                    "Sample": sample,
                    "i7Seq": "",
                    "i5Seq": "",
                    "Kit-Index": "",
                    "Status": "",
                    "Data": data,
                }
            )
            continue

        # trim i7 and i5 to max_len
        i7 = i7[:max_len]
        if workflow == "Reverse":
            i5 = i5[-max_len:]
        else:
            i5 = i5[:max_len]

        if not empty_i7 and empty_i5:
            # Fill in missing i5 based on the selected platform orientation
            i5 = fill_i5[workflow][False]
            i5_autofilled = True
            # if len(i7) == 6, loop of all (i7, None) item in kit_info, whose kitname contains NEB
            # and use the first 6 letter match of (i7[:6], None) match, then update the i7 into full 8 letter i7
            if len(i7) == 6:
                for key, kitname in kit_info.items():
                    if key[0] is not None and key[1] is None and "NEB-E7" in kitname:
                        if key[0][:6] == i7:
                            i7 = key[0]
                            break

        # Check reverse complement orientation for i5
        rc_i5 = reverse_complement(i5) if i5 else None

        status = "Invalid"
        kit_index_names = "Unknown"

        # Validate paired barcodes
        if (i7, i5) in kit_info:
            status = "Valid"
            kit_index_names = kit_info[(i7, i5)]
        elif (i7, rc_i5) in kit_info:  # Reverse complement for paired
            status = "Warning (i5-reverse)"
            kit_index_names = kit_info[(i7, rc_i5)]
        else:
            # Validate unpaired barcodes
            valid_i7 = (i7, None) in kit_info
            valid_i5 = (None, i5) in kit_info or (
                (None, rc_i5) in kit_info if rc_i5 else False
            )

            if valid_i7 and valid_i5:
                kit_name_i7 = kit_info.get((i7, None), "Unknown")
                if (None, i5) in kit_info:  # Forward i5
                    kit_name_i5 = kit_info.get((None, i5), "Unknown")
                    status = "Valid (Combined Unpaired)"
                elif (None, rc_i5) in kit_info:  # Reverse i5
                    kit_name_i5 = kit_info.get((None, rc_i5), "Unknown")
                    status = "Warning (Combined Unpaired, i5-reverse)"
                else:
                    kit_name_i5 = "Unknown"
                kit_index_names = f"{kit_name_i7} + {kit_name_i5}"
            elif valid_i7 and (
                empty_i5
                or i5 == fill_i5[workflow][False]
                or i5 == fill_i5[workflow][True]
            ):
                kit_name_i7 = kit_info.get((i7, None), "Unknown")
                if i5_autofilled:
                    status = "Warning (Single i7, i5 auto filled)"
                else:
                    if i5 == fill_i5[workflow][True]:
                        status = "Warning (Single i7, i5 already filled with small RNA)"
                    elif i5 == fill_i5[workflow][False]:
                        status = "Warning (Single i7, i5 already filled)"
                    else:
                        status = "Invalid"
                kit_index_names = f"{kit_name_i7} (single-end)"
            else:
                status = "Invalid"

        validated_rows.append(
            {
                "Sample": sample,
                "i7Seq": i7,
                "i5Seq": i5 if i5_orientation == "Forward" else rc_i5,
                "Kit-Index": kit_index_names,
                "Status": status,
                "Data": data,
            }
        )

    df_results = pd.DataFrame(
        validated_rows,
        columns=["Sample", "i7Seq", "i5Seq", "Kit-Index", "Status", "Data"],
    )
    # mark duplicate rows if i7 + i5 are the same, and both are not empty
    df_results["Status"] += (
        df_results.duplicated(subset=["i7Seq", "i5Seq"], keep=False)
        & ~df_results[["i7Seq", "i5Seq"]].map(is_empty).all(axis=1)
    ).map({True: " [Duplicate]", False: ""})

    # add default data if no data is provided
    if df_results["Data"].sum() == 0:
        df_results = df_results.assign(Data=1)
    return df_results


# Generate base composition plot using Plotly Express
def plot_base_composition(df_results):
    i7_data = []
    i5_data = []

    for _, row in df_results.iterrows():
        i7, i5 = row.get("i7Seq", ""), row.get("i5Seq", "")
        data = row.get("Data", 0)
        if not i7 or not i5:
            continue

        for pos, base in enumerate(i7):
            if base in color_map:
                for color in color_map[base]:
                    i7_data.append(
                        {
                            "Position": pos + 1,
                            "Base": base,
                            "Type": "i7",
                            "Color": color,
                            "Weight": data,
                        }
                    )

        if workflow == "Reverse":
            i5 = reverse_complement(i5) if i5 else i5

        for pos, base in enumerate(i5):
            if base in color_map:
                for color in color_map[base]:
                    i5_data.append(
                        {
                            "Position": pos + 1,
                            "Base": base,
                            "Type": "i5",
                            "Color": color,
                            "Weight": data,
                        }
                    )

    base_df = pd.DataFrame(
        i7_data + i5_data, columns=["Position", "Base", "Type", "Color", "Weight"]
    )
    total_counts = base_df.groupby(["Type", "Position"])["Weight"].transform("sum")
    base_df["Relative_Signal"] = base_df["Weight"] / total_counts

    fig = px.bar(
        base_df,
        x="Position",
        y="Relative_Signal",
        color="Color",
        facet_col="Type",
        category_orders={"Type": ["i7", "i5"]},
        facet_col_spacing=0.05,  # Reduce spacing between facets
        color_discrete_map=plotly_color_map,
        labels={"Relative_Signal": "Relative_Signal", "Position": "Position"},
    )

    # Adjusting layout for subplot borders and bar spacing
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    fig.update_traces(width=0.98)  # Bars fully aligned without gaps
    fig.update_layout(
        height=266,  # Adjust figure height
        barmode="stack",
        showlegend=True,
        legend_title="Color",
        xaxis=dict(title_font=dict(size=10)),
        yaxis=dict(title_font=dict(size=10)),
        shapes=[
            # Enhanced borders for subplots
            dict(
                type="rect",
                xref="paper",
                yref="paper",
                x0=0.0,
                y0=0.0,
                x1=0.475,
                y1=0.96,
                line=dict(color="silver", width=6, dash="solid"),
            ),
            dict(
                type="rect",
                xref="paper",
                yref="paper",
                x0=0.525,
                y0=0.0,
                x1=1.0,
                y1=0.96,
                line=dict(color="silver", width=6, dash="solid"),
            ),
        ],
    )
    st.plotly_chart(fig, use_container_width=True)


# Highlight rows based on status
def highlight_status(row):
    ncols = len(row)
    if "Invalid" in row["Status"]:
        style = "background-color: pink;"
    elif "Warning" in row["Status"]:
        style = "background-color: gold;"
    else:
        style = ""
    if "[Duplicate]" in row["Status"]:
        style += " color: red;"
        # bold text
        style += "font-weight: bold;"
    return [style] * ncols


with st.expander("🔧 Barcode Validation", expanded=True):
    # Initialize the input DataFrame
    df_input = pd.DataFrame(
        [["", "", "", None]], columns=["Sample", "i7Seq", "i5Seq", "Data"]
    )

    df_results = pd.DataFrame(
        columns=["Sample", "i7Seq", "i5Seq", "Kit-Index", "Status", "Data"]
    )

    st.header("🔧 Barcode Validation", divider="rainbow")
    st.markdown(
        """
    **Enter your i7 and i5 barcode sequences below for validation.**
    The tool will check the barcodes against a whitelist of commercial kits and indices.

    > *Status Descriptions*
    > - **Valid:** Barcode matches a known combination in the whitelist.
    > - **Invalid:** Barcode doesn't match the whitelist.
    > - **Warning (i5-reverse):** i5 sequence was reverse-complemented to match a known whitelist sequence.
    > - **Warning (single i7, i5 auto filled):** i5 sequence was auto-filled to the selected platform.
    > - **[Duplicate]:** Duplicate barcode sequences in the input.
    """
    )

    # Select sequencing platform using radio buttons with NovaSeq X Plus as default
    st.markdown("- Select Sequencing Platform")
    platform = st.radio(
        "Choose your sequencing platform:",
        options=list(platform_config.keys()),
        index=list(platform_config.keys()).index("NovaSeq X Plus"),
        horizontal=True,
        on_change=validate_barcodes,
    )

    workflow = platform_config[platform]["workflow"]
    i5_orientation = platform_config[platform]["i5_orientation"]
    color_map = platform_config[platform]["color_map"]

    # Editable data editor for user input
    df_input = st.data_editor(
        df_input,
        num_rows="dynamic",
        column_config={
            "Sample": "Sample Name",
            "i7Seq": "i7 Sequence*",
            "i5Seq": "i5 Sequence*",
            "Data": "Data (M reads)",
        },
        use_container_width=True,
        hide_index=True,  # Hide the index column
        on_change=validate_barcodes,
    )

    # Validate and display results
    if (
        not df_input.empty
        and not df_input.fillna("")
        .apply(lambda x: x.str.strip().eq("").all(), axis=1)
        .all()
    ):
        df_results = validate_barcodes()
        st.subheader("🔧 Orientation and duplication check")
        # reset index of number start from 1 to row number + ":" + Sample name
        df_styled = (
            df_results.rename(columns={"i7Seq": "i7 Sequence", "i5Seq": "i5 Sequence"})
            .assign(Sample=lambda x: (x.index + 1).astype(str) + ": " + x["Sample"])
            .set_index("Sample")
            .drop(columns=["Data"])
            .style.apply(highlight_status, axis=1)
        )
        st.dataframe(df_styled, use_container_width=True)

        st.subheader("🔧 Sequencing color diversity check")
        st.markdown(
            """
        > Two-channel chemistry requires two dyes and two images to encode data for the four bases. The NovaSeq X Series and NextSeq 1000/2000 use one image from the **green** channel and one image from the **blue** channel. Other two-channel systems use one image from the **green** channel and one image from the **red** channel. Intensities extracted from an image and compared to another image result in four distinct populations, each corresponding to a base. Base calling determines the population that each cluster belongs to.
        """
        )
        plot_base_composition(df_results)
    else:
        st.info("Please enter i7+i5(forward) barcode sequences to validate.")
