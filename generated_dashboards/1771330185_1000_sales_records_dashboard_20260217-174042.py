import streamlit as st
import pandas as pd
import plotly.express as px

# Set page configuration
st.set_page_config(page_title="Global Sales Dashboard", layout="wide")

# Constants
DATA_PATH = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771330185_1000 Sales Records.csv"

# Load Data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv(DATA_PATH)
        
        # Convert Date Columns with dayfirst=True to handle DD-MM-YYYY
        df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True, errors='coerce')
        df['Ship Date'] = pd.to_datetime(df['Ship Date'], dayfirst=True, errors='coerce')
        
        # Ensure numeric types and handle nulls
        numeric_cols = ['Units Sold', 'Unit Price', 'Unit Cost', 'Total Revenue', 'Total Cost', 'Total Profit']
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Drop rows where critical data or date conversion failed
        df = df.dropna(subset=['Total Profit', 'Total Revenue', 'Units Sold', 'Order Date'])
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

df = load_data()

# Sidebar Insights
st.sidebar.title("Data Insights")
st.sidebar.markdown("### Summary")
st.sidebar.write("The dataset contains 1,000 global sales records across 7 regions and 12 item types. High-volume transactions with a focus on profitability.")

st.sidebar.markdown("### Key Findings")
st.sidebar.markdown("- **Sub-Saharan Africa** is the most active region.")
st.sidebar.markdown("- **Cosmetics & Office Supplies** are top-selling items.")
st.sidebar.markdown("- Sales split: **Online (50.5%) vs Offline (49.5%)**.")
st.sidebar.markdown("- **Revenue** has a 0.89 correlation with Profit.")

st.sidebar.markdown("### Anomalies")
st.sidebar.info("Detected 55 high-profit outliers (IQR method) exceeding $1.22M per order.")

# Dashboard Title
st.title("Global Sales Performance & Profitability Analysis")

if not df.empty:
    # Row 1: Key Performance Charts
    col1, col2 = st.columns(2)

    with col1:
        # c1: Total Profit by Geographic Region
        region_profit = df.groupby('Region')['Total Profit'].sum().reset_index().sort_values('Total Profit', ascending=False)
        fig1 = px.bar(region_profit, x='Region', y='Total Profit', color='Region',
                     title="Total Profit by Geographic Region",
                     labels={'Total Profit': 'Sum of Profit ($)'})
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        # c2: Monthly Total Profit Trend
        df_trend = df.set_index('Order Date').resample('M')['Total Profit'].sum().reset_index()
        fig2 = px.line(df_trend, x='Order Date', y='Total Profit',
                      title="Monthly Total Profit Trend",
                      labels={'Total Profit': 'Monthly Profit ($)'})
        st.plotly_chart(fig2, use_container_width=True)

    # Row 2: Correlations and Volume
    col3, col4 = st.columns(2)

    with col3:
        # c3: Revenue vs. Profit Correlation
        fig3 = px.scatter(df, x='Total Revenue', y='Total Profit', color='Item Type',
                         title="Revenue vs. Profit Correlation",
                         hover_data=['Country'],
                         labels={'Total Revenue': 'Revenue ($)', 'Total Profit': 'Profit ($)'})
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        # c4: Units Sold by Item Type
        item_units = df.groupby('Item Type')['Units Sold'].sum().reset_index().sort_values('Units Sold', ascending=False)
        fig4 = px.bar(item_units, x='Item Type', y='Units Sold', color='Item Type',
                     title="Units Sold by Item Type",
                     labels={'Units Sold': 'Total Units'})
        st.plotly_chart(fig4, use_container_width=True)

    # Row 3: Distribution and Market Share
    col5, col6 = st.columns(2)

    with col5:
        # c5: Profit Distribution by Item Type
        fig5 = px.box(df, x='Item Type', y='Total Profit', color='Item Type',
                     title="Profit Distribution by Item Type (Detecting Outliers)",
                     labels={'Total Profit': 'Profit Distribution ($)'})
        st.plotly_chart(fig5, use_container_width=True)

    with col6:
        # c6: Sales Channel Market Share
        channel_share = df['Sales Channel'].value_counts().reset_index()
        channel_share.columns = ['Sales Channel', 'Count']
        fig6 = px.pie(channel_share, values='Count', names='Sales Channel',
                     title="Sales Channel Market Share",
                     hole=0.4,
                     color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig6, use_container_width=True)

else:
    st.warning("Please check the data source path.")

# Footer
st.markdown("---")
st.caption("Dashboard generated based on 1000 Sales Records schema.")