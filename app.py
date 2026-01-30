import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="AED Remover", page_icon="💰")

st.title("Excel/CSV AED Text Remover")
st.write("Upload your file, and I'll strip out 'AED' and convert the values to numbers.")

uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file:
    # 1. Load Data
    ext = uploaded_file.name.split('.')[-1]
    if ext == 'csv':
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    # 2. Process Data
    def clean_aed(val):
        if isinstance(val, str):
            # Remove AED and commas
            cleaned = val.replace('AED', '').replace('aed', '').replace(',', '').strip()
            try:
                return pd.to_numeric(cleaned)
            except:
                return cleaned
        return val

    processed_df = df.map(clean_aed)
    
    st.success("File processed successfully!")
    st.subheader("Preview:")
    st.dataframe(processed_df.head(10))

    # 3. Prepare for Download
    output = BytesIO()
    if ext == 'csv':
        processed_df.to_csv(output, index=False)
        mime_type = "text/csv"
    else:
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            processed_df.to_excel(writer, index=False)
        mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    
    st.download_button(
        label="📥 Download Cleaned File",
        data=output.getvalue(),
        file_name=f"cleaned_{uploaded_file.name}",
        mime=mime_type
    )
