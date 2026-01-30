import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="PPC Data Cleaner", page_icon="📊", layout="wide")

st.title("Amazon Report Currency Cleaner")
st.write("Upload your Sponsored Products or Brands reports to strip 'AED' and fix formatting.")

uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])

if uploaded_file:
    ext = uploaded_file.name.split('.')[-1]
    try:
        # 1. Load Data with encoding protection
        if ext == 'csv':
            try:
                df = pd.read_csv(uploaded_file, encoding='utf-8-sig')
            except UnicodeDecodeError:
                df = pd.read_csv(uploaded_file, encoding='cp1252')
        else:
            df = pd.read_excel(uploaded_file)
        
        # 2. Clean Column Headers
        df.columns = [str(col).replace('AED', '').replace('aed', '').strip() for col in df.columns]

        # 3. Clean Every Cell
        def clean_value(val):
            if isinstance(val, str):
                # Remove currency and commas (important for numbers > 999)
                cleaned = val.replace('AED', '').replace('aed', '').replace(',', '').strip()
                try:
                    return pd.to_numeric(cleaned)
                except:
                    return cleaned
            return val

        processed_df = df.map(clean_value)
        
        st.success(f"Successfully processed {uploaded_file.name}")
        st.dataframe(processed_df.head(10))

        # 4. Export logic
        output = BytesIO()
        if ext == 'csv':
            processed_df.to_csv(output, index=False)
            mime_type = "text/csv"
        else:
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                processed_df.to_excel(writer, index=False)
            mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        
        st.download_button(
            label="📥 Download Cleaned Report",
            data=output.getvalue(),
            file_name=f"cleaned_{uploaded_file.name}",
            mime=mime_type,
            use_container_width=True
        )
        
    except Exception as e:
        st.error(f"Something went wrong: {e}")
