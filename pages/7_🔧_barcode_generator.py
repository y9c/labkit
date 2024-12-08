import streamlit as st
import pandas as pd

# Load whitelist data
@st.cache_data
def load_whitelist(file_path):
    return pd.read_csv(file_path, sep="\t")

# Function to get reverse complement of a sequence
def reverse_complement(seq):
    complement = str.maketrans("ACGT", "TGCA")
    return seq.translate(complement)[::-1]

# Load the whitelist
whitelist_path = "data/barcode.tsv"
whitelist_df = load_whitelist(whitelist_path)

# Determine kit types based on the Paired column and presence of i7Seq and i5Seq
kit_types = {
    "separate": whitelist_df[(whitelist_df['i7Seq'].isna() | whitelist_df['i5Seq'].isna())]['KitName'].unique(),
    "combined": whitelist_df[(whitelist_df['i7Seq'].notna()) & (whitelist_df['i5Seq'].notna())]['KitName'].unique()
}

# Platform configurations
platform_config = {
    "NovaSeq X Plus": {"workflow": "Reverse", "i5_orientation": "Forward"},
    "NextSeq 2000": {"workflow": "Reverse", "i5_orientation": "Forward"},
    "NovaSeq 6000": {"workflow": "Reverse", "i5_orientation": "Reverse"},
    "NextSeq 500": {"workflow": "Reverse", "i5_orientation": "Reverse"},
    "HiSeq": {"workflow": "Forward", "i5_orientation": "Forward"},
    "MiSeq": {"workflow": "Forward", "i5_orientation": "Forward"},
    "iSeq 100": {"workflow": "Forward", "i5_orientation": "Forward"},
    "AVITI": {"workflow": "Forward", "i5_orientation": "Forward"},
}

# Select sequencing platform
st.header("🔧 Barcode Generator", divider="rainbow")

platform = st.radio(
    "1. Choose your sequencing platform:",
    options=list(platform_config.keys()),
    index=list(platform_config.keys()).index("NovaSeq X Plus"),
    horizontal=True
)

workflow = platform_config[platform]["workflow"]
i5_orientation = platform_config[platform]["i5_orientation"]

# Create two columns for kit type and kit name selection
col1, col2 = st.columns(2)

# Select kit type in the first column
with col1:
    selected_kit_type = st.selectbox("2.Select Kit Type", options=list(kit_types.keys()))

# Select kit name based on selected kit type in the second column
with col2:
    selected_kit_name = st.selectbox("3. Select Kit Name", options=kit_types[selected_kit_type])

# Update options for i7 and i5 based on selected KitName
def update_options(kit_name):
    i7_options = whitelist_df[whitelist_df['KitName'] == kit_name]['i7Name'].dropna().unique()
    i5_options = whitelist_df[whitelist_df['KitName'] == kit_name]['i5Name'].dropna().unique()
    return i7_options, i5_options

i7_options, i5_options = update_options(selected_kit_name)

# Initialize the input DataFrame with an additional column for small RNA
df_input = pd.DataFrame(
    [["", "", False]], columns=["i7Name", "i5Name", "is_small_rna"]
)

# Editable data editor for user input with selectbox columns and a checkbox
df_input = st.data_editor(
    df_input,
    num_rows="dynamic",
    column_config={
        "i7Name": st.column_config.SelectboxColumn(
            label="i7 Name",
            options=i7_options,
            required=True
        ),
        "i5Name": st.column_config.SelectboxColumn(
            label="i5 Name",
            options=i5_options,
            required=False
        ),
        "is_small_rna": st.column_config.CheckboxColumn(
            label="Small RNA i5?",
            help="Check if this is a small RNA library"
        ),
    },
    use_container_width=True,
    hide_index=True
)

# Function to auto-fill i5 sequence if not provided or if small RNA
def auto_fill_i5(workflow, is_small_rna):
    if is_small_rna:
        return "GGGGGGGG" if workflow == "Forward" else "CCCCCCCC"
    fill_i5 = {"Reverse": "CGAGATCT", "Forward": "TCTTTCCC"}
    return fill_i5[workflow]

# Generate i7 and i5 sequences based on user selection
def generate_sequences(df_input):
    generated_rows = []

    for _, row in df_input.iterrows():
        i7_name = row.get("i7Name", "")
        i5_name = row.get("i5Name", "")
        if i5_name is None:
            i5_name = ""
        is_small_rna = row.get("is_small_rna", False)

        # Find sequences based on names
        i7_seq = whitelist_df.loc[
            (whitelist_df['KitName'] == selected_kit_name) & 
            (whitelist_df['i7Name'] == i7_name), 
            'i7Seq'
        ].values
        
        i5_seq = whitelist_df.loc[
            (whitelist_df['KitName'] == selected_kit_name) & 
            (whitelist_df['i5Name'] == i5_name), 
            'i5Seq'
        ].values

        # Auto-fill i5 sequence if not provided or if small RNA
        if i5_name == "" or i5_seq.size == 0 or is_small_rna:
            i5_seq = auto_fill_i5(workflow, is_small_rna)
        else:
            i5_seq = i5_seq[0]

        # Determine i5 sequence orientation
        if i5_orientation == "Reverse":
            i5_seq = reverse_complement(i5_seq)

        generated_rows.append({
            "KitName": selected_kit_name,
            "i7Name": i7_name,
            "i5Name": i5_name,
            "i7Seq": i7_seq[0] if i7_seq.size > 0 else "",
            "i5Seq": i5_seq,
        })

    return pd.DataFrame(generated_rows)

# Generate sequences and display results
if not df_input.empty:
    df_results = generate_sequences(df_input)
    st.subheader("Generated Barcode Sequences")
    st.dataframe(df_results, use_container_width=True)
else:
    st.info("Please select i7 and i5 names to generate sequences.") 