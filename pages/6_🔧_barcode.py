import pandas as pd
import plotly.express as px
import streamlit as st

# Page configuration
st.set_page_config(page_title="Barcode Validator 🧬", layout="wide")

# Title and instructions
st.title("Barcode Validator 🧬")

st.markdown(
    """
### 📝 What is a Barcode? 

Barcodes (index sequences) allow multiple libraries to be pooled and sequenced together in a single run. Barcodes are added during library preparation and can either be:
- **Single-indexed:** One index sequence (i7).
- **Dual-indexed:** Two index sequences (i7 and i5).
"""
)

st.markdown(
    """
### 📝 What is a Barcode orientation? 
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
### 📝 Which Orientation to Use?

**Depending on the sequencer being used, we will require the i5 indexes in your sample sheet to be in either the forward or reverse-complement orientation.**

> - **MiSeq**: the MiSeq uses a forward-strand workflow, and requires the i5 indexes to be written in the **forward orientation**.
> - **NovaSeq X Plus**: the NovaSeq X Plus uses a reverse-complement workflow, however, it requires the i5 indexes in the **forward orientation** because the software will automatically reverse-complement the i5 indexes.
> - **NovaSeq 6000**: the NovaSeq 6000 uses a reverse-complement workflow, and requires the i5 indexes to be written in the **reverse-complement** orientation.
> - **NextSeq 2000**: the NextSeq 2000 uses a reverse-complement workflow, however, it requires the i5 indexes in the **forward orientation** because the software will automatically reverse-complement the i5 indexes.
> - **NextSeq 500**: the NextSeq 500 uses a reverse-complement workflow, and requires the i5 indexes to be written in the **reverse-complement** orientation.

"""
)


# Load whitelist from the barcode TSV
@st.cache_data
def load_whitelist(file_path):
    df = pd.read_csv(file_path, sep="\t")
    df["Paired"] = df["Paired"].astype(bool)
    return df


def reverse_complement(seq):
    complement = str.maketrans("ACGT", "TGCA")
    return seq.translate(complement)[::-1]


# Whitelist file path
whitelist_path = "data/barcode.tsv"
whitelist_df = load_whitelist(whitelist_path)

# Extract paired and unpaired whitelist information
whitelist_paired = set(
    (row["i7Seq"], row["i5Seq"])
    for _, row in whitelist_df[whitelist_df["Paired"]].iterrows()
)
whitelist_unpaired_i7 = set(
    row["i7Seq"] for _, row in whitelist_df[~whitelist_df["Paired"]].iterrows()
)
whitelist_unpaired_i5 = set(
    row["i5Seq"] for _, row in whitelist_df[~whitelist_df["Paired"]].iterrows()
)

# Map barcode pairs to their corresponding kits and indices
kit_info = {}
for _, row in whitelist_df.iterrows():
    key = (row["i7Seq"], row["i5Seq"])
    if key not in kit_info:
        kit_info[key] = set()
    kit_info[key].add((row["KitName"], row["IndexName"]))

# Sequencing platform configuration
platform_config = {
    "NovaSeq X Plus": {"workflow": "Reverse", "i5_orientation": "Forward"},
    "NextSeq 2000": {"workflow": "Reverse", "i5_orientation": "Forward"},
    "AVITI": {"workflow": "Forward", "i5_orientation": "Forward"},
    "NextSeq 500": {"workflow": "Reverse", "i5_orientation": "Reverse"},
    "MiSeq": {"workflow": "Forward", "i5_orientation": "Forward"},
    "NovaSeq 6000": {"workflow": "Reverse", "i5_orientation": "Reverse"},
}

fill_i5 = {"Reverse": "CGAGATCT", "Forward": "TCTTTCCC"}

st.markdown(
    """
### Barcode Validation
**Enter your i7 and i5 barcode sequences below for validation.**
The tool will check the barcodes against a whitelist of commercial kits and indices.

> *Status Descriptions*
> - **Valid:** Barcode matches a known combination in the whitelist.
> - **Invalid:** Barcode doesn't match the whitelist.
> - **Warning (i5-reverse):** i5 sequence was reverse-complemented to match a known whitelist sequence.
"""
)

# Initialize the input DataFrame
df_input = pd.DataFrame([["", ""]], columns=["i7Seq", "i5Seq"])

df_results = pd.DataFrame(columns=["i7Seq", "i5Seq", "Kit-Index", "Status"])


# Validation function
def validate_barcodes():
    validated_rows = []
    for _, row in df_input.iterrows():
        i7, i5 = row.get("i7Seq", ""), row.get("i5Seq", "")

        # Skip rows with both empty i7 and i5
        if not i7 and not i5:
            validated_rows.append(
                {"i7Seq": "", "i5Seq": "", "Kit-Index": "", "Status": ""}
            )
            continue
        elif i7 and not i5:
            i5 = fill_i5[i5_orientation]

        # Determine the i5 sequence orientation
        if i5_orientation == "Reverse":
            i5 = reverse_complement(i5) if i5 else i5

        status = "Invalid"
        kit_index_names = "Unknown"

        # Validate paired barcodes
        if (i7, i5) in whitelist_paired:
            status = "Valid"
            kit_index_names = " || ".join(
                sorted(
                    f"{kit} - {index}"
                    for kit, index in kit_info.get((i7, i5), {("Unknown", "Unknown")})
                )
            )
        else:
            # Check reverse complement for i5
            rc_i5 = reverse_complement(i5)
            if (i7, rc_i5) in whitelist_paired and workflow == "Reverse":
                status = "Valid (i5-reverse)"
                kit_index_names = " || ".join(
                    sorted(
                        f"{kit} - {index}"
                        for kit, index in kit_info.get(
                            (i7, rc_i5), {("Unknown", "Unknown")}
                        )
                    )
                )
            else:
                # Validate unpaired barcodes
                valid_i7 = i7 in whitelist_unpaired_i7
                valid_i5 = i5 in whitelist_unpaired_i5 or (
                    rc_i5 in whitelist_unpaired_i5 if workflow == "Reverse" else False
                )
                if valid_i7 and valid_i5:
                    status = "Valid"
                elif valid_i7 or valid_i5:
                    status = "Invalid"

        validated_rows.append(
            {"i7Seq": i7, "i5Seq": i5, "Kit-Index": kit_index_names, "Status": status}
        )
    df_results = pd.DataFrame(validated_rows)
    return df_results


# Generate base composition plot using Plotly Express
def plot_base_composition(df_results):
    bases = ["A", "C", "G", "T"]
    i7_data = []
    i5_data = []

    for _, row in df_results.iterrows():
        i7, i5 = row.get("i7Seq", ""), row.get("i5Seq", "")
        i7 = "" if i7 is None else i7
        i5 = "" if i5 is None else i5
        if not i7 and not i5:
            continue
        elif i7 and not i5:
            i5 = fill_i5[i5_orientation]

        i5 = reverse_complement(i5) if workflow == "Reverse" else i5

        for pos, base in enumerate(i7[:8]):
            if base in bases:
                i7_data.append({"Position": pos + 1, "Base": base, "Type": "i7"})

        for pos, base in enumerate(i5[:8]):
            if base in bases:
                i5_data.append({"Position": pos + 1, "Base": base, "Type": "i5"})

    base_df = pd.DataFrame(i7_data + i5_data)

    fig = px.bar(
        base_df,
        x="Position",
        color="Base",
        y=base_df.groupby(["Position", "Base"])["Base"].transform("count"),
        facet_col="Type",
        color_discrete_map={
            "A": "#FF0000",
            "C": "#00FF00",
            "G": "#0000FF",
            "T": "#FFFF00",
        },
        labels={"y": "Count", "x": "Position"},
        title="Base Composition by Position",
    )
    fig.update_layout(barmode="stack")
    st.plotly_chart(fig, use_container_width=True)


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


# Editable data editor for user input
df_input = st.data_editor(
    df_input,
    num_rows="dynamic",
    column_config={"i7Seq": "i7 Sequence", "i5Seq": "i5 Sequence"},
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
    st.markdown("### Validation Results")
    st.dataframe(df_results, use_container_width=True)

    st.markdown("### Base Composition Plot")
    plot_base_composition(df_results)
else:
    st.info("Please enter barcode sequences to validate.")
