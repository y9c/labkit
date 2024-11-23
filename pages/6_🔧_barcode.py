import pandas as pd
import streamlit as st

# Page configuration
st.set_page_config(page_title="Barcode Validator", layout="wide")


# Load whitelist from the barcode TSV
@st.cache_data
def load_whitelist(file_path):
    df = pd.read_csv(file_path, sep="\t")
    # Convert 'Paired' column to boolean
    df["Paired"] = df["Paired"].map({"TRUE": True, "FALSE": False})
    return df


# Whitelist file path
whitelist_path = "data/barcode.tsv"
whitelist_df = load_whitelist(whitelist_path)

# Extract whitelist information
whitelist = set(zip(whitelist_df["i7Seq"], whitelist_df["i5Seq"]))
kit_info = {
    (row["i7Seq"], row["i5Seq"]): (row["KitName"], row["IndexName"], row["Paired"])
    for _, row in whitelist_df.iterrows()
}

# Initialize session state for user input
if "user_input" not in st.session_state:
    st.session_state["user_input"] = pd.DataFrame(columns=["i7Seq", "i5Seq"])

# Reset index to ensure it's a default RangeIndex
st.session_state["user_input"] = st.session_state["user_input"].reset_index(drop=True)

# Title and instructions
st.title("Barcode Validator 🧬")
st.markdown(
    """
    **Enter your i7 and i5 barcode sequences below for validation.**  
    The tool will check the barcodes against the whitelist in `data/barcode.tsv`.
    """
)

# Editable data editor for user input
edited_df = st.data_editor(
    st.session_state["user_input"],
    num_rows="dynamic",
    column_config={"i7Seq": "i7 Sequence", "i5Seq": "i5 Sequence"},
    use_container_width=True,
    hide_index=True,  # Hide the index column
)

# Update session state with edited data
st.session_state["user_input"] = edited_df


# Validation function
def validate_barcodes(input_df, whitelist, kit_info):
    validated_rows = []
    for _, row in input_df.iterrows():
        i7, i5 = row["i7Seq"], row["i5Seq"]
        is_valid = False
        kit_name = "Unknown"
        index_name = "Unknown"
        paired_status = "Unknown"

        if (i7, i5) in whitelist:
            is_valid = True
            kit_name, index_name, paired_status = kit_info[(i7, i5)]
        else:
            # Check for unpaired matches
            i7_matches = [k for k in kit_info if k[0] == i7 and not kit_info[k][2]]
            i5_matches = [k for k in kit_info if k[1] == i5 and not kit_info[k][2]]
            if i7_matches or i5_matches:
                is_valid = True
                if i7_matches:
                    kit_name, index_name, paired_status = kit_info[i7_matches[0]]
                elif i5_matches:
                    kit_name, index_name, paired_status = kit_info[i5_matches[0]]

        validated_rows.append(
            {
                "i7Seq": i7,
                "i5Seq": i5,
                "KitName": kit_name,
                "IndexName": index_name,
                "Paired": paired_status,
                "Valid": is_valid,
            }
        )
    return pd.DataFrame(validated_rows)


# Validate and display results
if not st.session_state["user_input"].empty:
    results_df = validate_barcodes(st.session_state["user_input"], whitelist, kit_info)

    # Highlight invalid rows
    def highlight_invalid(row):
        return ["background-color: red" if not row["Valid"] else "" for _ in row]

    st.markdown("### Validation Results")
    st.dataframe(results_df.style.apply(highlight_invalid, axis=1))
else:
    st.info("Please enter barcode sequences to validate.")
