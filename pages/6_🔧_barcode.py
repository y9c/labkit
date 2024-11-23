import pandas as pd
import streamlit as st

# Page configuration
# st.set_page_config(page_title="Barcode Validator 📝", layout="wide")

# Title and instructions
st.title("Barcode Validator 🧬")

st.markdown(
    """
### What is a Barcode? 

Barcodes (index sequences) allow multiple libraries to be pooled and sequenced together in a single run. Barcodes are added during library preparation and can either be:
- **Single-indexed:** One index sequence (i7).
- **Dual-indexed:** Two index sequences (i7 and i5).
"""
)

st.markdown(
    """
### What is a Barcode orientation? 
"""
)

col1, col2 = st.columns(2)

with col1:
    st.markdown("##### The Forward-Strand Workflow")
    st.image("data/forward_workflow.png", use_container_width=True)
    st.markdown("""
    When sequencing a dual-indexed library, there are four main steps:  
    - **Read 1**: The Read 1 sequencing primer is annealed to the forward strand and SBS chemistry is performed to read the DNA insert.
    - **Index 1 Read**: The Read 1 product is washed away and a new primer is annealed upstream from the i7 index to perform the Index 1 Read.
    - **Index 2 Read**: The Index 1 Read product is washed away and the forward strand bends over to hybridize to the flow cell through the P5 adapter sequence. The P5 oligo on the flow cell acts as a primer to read the i5 index.
    - **Read 2**: The Index 2 Read product is washed away and the complementary strand is resynthesized. The forward strand is washed away, and a new primer anneals to the complementary strand to read the DNA insert.
    """)

with col2:
    st.markdown("##### The Reverse-Complement Workflow")
    st.image("data/reverse_workflow.png", use_container_width=True)
    st.markdown("""
    In the reverse-complement workflow, the i7 index is read on the forward strand, but the i5 index is read on the complementary strand. The process involves:  
    - Similar steps to the forward-strand workflow, except the i5 index sequence is derived from the complementary strand.
    """)


st.markdown(
    """
### Which Orientation to Use?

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
    # Convert 'Paired' column to boolean
    df["Paired"] = df["Paired"].astype(bool)
    return df


def reverse_complement(seq):
    if not seq or not isinstance(seq, str):  # Handle None or invalid input
        return None
    complement = str.maketrans("ACGT", "TGCA")
    return seq.translate(complement)[::-1]


# Whitelist file path
whitelist_path = "data/barcode.tsv"
whitelist_df = load_whitelist(whitelist_path)

# Extract paired and unpaired whitelist information
whitelist_paired = set(
    (row["i7Seq"], row["i5Seq"])
    for _, row in whitelist_df[
        whitelist_df["Paired"]
        & whitelist_df["i7Seq"].notna()
        & whitelist_df["i5Seq"].notna()
    ].iterrows()
)

whitelist_unpaired_i7 = set(
    row["i7Seq"]
    for _, row in whitelist_df[
        ~whitelist_df["Paired"] & whitelist_df["i7Seq"].notna()
    ].iterrows()
)

whitelist_unpaired_i5 = set(
    row["i5Seq"]
    for _, row in whitelist_df[
        ~whitelist_df["Paired"] & whitelist_df["i5Seq"].notna()
    ].iterrows()
)

# Create a dictionary to map barcode pairs to their corresponding kits and indices
kit_info = {}
for _, row in whitelist_df.iterrows():
    key = (row["i7Seq"], row["i5Seq"])
    if key not in kit_info:
        kit_info[key] = set()
    kit_info[key].add((row["KitName"], row["IndexName"]))

# Initialize the input DataFrame
df_input = pd.DataFrame(columns=["i7Seq", "i5Seq"])

st.markdown(
    """
### Barcode Validation
**Enter your i7 and i5 barcode sequences below for validation.**  
The tool will check the barcodes against the whitelist of commercal kits and indices.

> *Status Descriptions*
> - **Valid:** Barcode matches a known combination in the whitelist.
> - **Invalid:** Barcode doesn't match the whitelist.
> - **Warning (i5-reverse):** i5 sequence was reverse-complemented to match a known whitelist sequence.
"""
)

# Editable data editor for user input
df_input = st.data_editor(
    df_input,
    num_rows="dynamic",
    column_config={"i7Seq": "i7 Sequence", "i5Seq": "i5 Sequence"},
    use_container_width=True,
    hide_index=True,  # Hide the index column
)


# Validation function
def validate_barcodes(df_input):
    validated_rows = []

    for _, row in df_input.iterrows():
        i7, i5 = row.get("i7Seq"), row.get("i5Seq")

        # Trim white spaces
        i7 = i7.strip() if isinstance(i7, str) else i7
        i5 = i5.strip() if isinstance(i5, str) else i5

        # Skip validation for rows with both empty or whitespace-only values
        if not i7 and not i5:
            validated_rows.append(
                {"i7Seq": "", "i5Seq": "", "Kit-Index": "", "Status": ""}
            )
            continue

        status = "Invalid"
        kit_index_names = "Unknown"

        # Paired barcode validation
        if (i7, i5) in whitelist_paired:
            status = "Valid"
            kit_index_names = " || ".join(
                sorted(
                    f"{kit} - {index}"
                    for kit, index in kit_info.get((i7, i5), {("Unknown", "Unknown")})
                )
            )
        else:
            # Check for i5 reverse complement for paired validation
            rc_i5 = reverse_complement(i5)
            if (i7, rc_i5) in whitelist_paired:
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
                # Unpaired barcode validation
                valid_i7 = i7 in whitelist_unpaired_i7
                valid_i5 = i5 in whitelist_unpaired_i5
                warning = ""

                # Attempt reverse complement if i5 is not valid
                if not valid_i5 and i5:
                    if rc_i5 in whitelist_unpaired_i5:
                        valid_i5 = True
                        warning = "(i5-reverse)"
                        kit_index_names = " || ".join(
                            sorted(
                                f"{kit} - {index}"
                                for kit, index in kit_info.get(
                                    (i7, rc_i5), {("Unknown", "Unknown")}
                                )
                            )
                        )

                if valid_i7 and valid_i5:
                    status = f"Valid {warning}".strip()
                elif valid_i7 or valid_i5:
                    status = f"Invalid {warning}".strip()

        validated_rows.append(
            {
                "i7Seq": i7,
                "i5Seq": i5,
                "Kit-Index": kit_index_names,
                "Status": status,
            }
        )
    # One-based index for display
    df = pd.DataFrame(validated_rows)
    df.index += 1
    return df


# Highlight rows based on status
def highlight_status(row):
    if "Invalid" in row["Status"]:
        return ["background-color: red"] * len(row)
    elif "i5-reverse" in row["Status"]:
        return ["background-color: yellow"] * len(row)
    else:
        return [""] * len(row)


# Validate and display results
if not df_input.empty:
    results_df = validate_barcodes(df_input)

    if not results_df.empty:
        st.markdown("### Validation Results")
        styled_df = results_df.style.apply(
            highlight_status,
            axis=1,
        )
        st.dataframe(styled_df, use_container_width=True)
    else:
        st.info("No results to display. Please enter valid data.")
else:
    st.info("Please enter barcode sequences to validate.")
