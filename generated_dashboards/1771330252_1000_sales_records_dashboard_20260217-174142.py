import streamlit as st
import pandas as pd
import plotly.express as px

# Set Page Config
st.set_page_config(page_title="Global Sales Performance & Profitability Analysis", layout="wide")

# Data Loading and Preprocessing
DATA_PATH = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771330252_1000 Sales Records.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    
    # Clean and convert numeric columns
    numeric_cols = ['Units Sold', 'Unit Price', 'Unit Cost', 'Total Revenue', 'Total Cost', 'Total Profit']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Convert date columns
    df['Order Date'] = pd.to_datetime(df['Order Date'], errors='coerce')
    df['Ship Date'] = pd.to_datetime(df['Ship Date'], errors='coerce')
    
    # Drop rows where crucial numeric data might be missing after conversion
    df = df.dropna(subset=['Total Profit', 'Total Revenue', 'Order Date'])
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Sidebar - EDA Insights
st.sidebar.title("Data Insights")
st.sidebar.subheader("Summary")
st.sidebar.info("The sales dataset contains 1,000 records across various regions and product categories. Sub-Saharan Africa is the most frequent region. Average profit per transaction is approx. 390,103.")

st.sidebar.subheader("Key Findings")
insights = [
    "Sub-Saharan Africa is the most frequent region.",
    "Cosmetics and Clothes are common items.",
    "Units Sold and Revenue drive Total Profit (volume-driven model).",
    "48 transactions identified as anomalies (>1.22M profit)."
]
for point in insights:
    st.sidebar.write(f"- {point}")

st.sidebar.subheader("Correlations")
st.sidebar.write("Total Revenue vs Profit: 0.895")
st.sidebar.write("Units Sold vs Profit: 0.584")

# Main Dashboard Title
st.title("Global Sales Performance Dashboard")

# Top Row Metrics
col_m1, col_m2, col_m3, col_m4 = st.columns(4)
col_m1.metric("Total Revenue", f"${df['Total Revenue'].sum():,.0f}")
col_m2.metric("Total Profit", f"${df['Total Profit'].sum():,.0f}")
col_m3.metric("Total Units Sold", f"{df['Units Sold'].sum():,.0f}")
col_m4.metric("Avg Profit/Order", f"${df['Total Profit'].mean():,.0f}")

# Layout Grid
row1_col1, row1_col2 = st.columns(2)
row2_col1, row2_col2 = st.columns(2)
row3_col1, row3_col2 = st.columns(2)

# Chart 1: Total Profit by Geographic Region (Bar)
with row1_col1:
    region_profit = df.groupby('Region')['Total Profit'].sum().sort_values(ascending=False).reset_index()
    fig1 = px.bar(region_profit, x='Region', y='Total Profit', color='Region',
                 title="Total Profit by Geographic Region",
                 labels={'Total Profit': 'Profit ($)'},
                 template="plotly_white")
    st.plotly_chart(fig1, use_container_width=True)

# Chart 2: Revenue Generation by Item Category (Bar)
with row1_col2:
    item_revenue = df.groupby('Item Type')['Total Revenue'].sum().sort_values(ascending=False).reset_index()
    fig2 = px.bar(item_revenue, x='Item Type', y='Total Revenue', color='Item Type',
                 title="Revenue Generation by Item Category",
                 labels={'Total Revenue': 'Revenue ($)'},
                 template="plotly_white")
    st.plotly_chart(fig2, use_container_width=True)

# Chart 3: Profitability vs. Sales Volume Correlation (Scatter)
with row2_col1:
    fig3 = px.scatter(df, x='Units Sold', y='Total Profit', color='Sales Channel',
                     title="Profitability vs. Sales Volume Correlation",
                     trendline="ols",
                     labels={'Units Sold': 'Units Sold', 'Total Profit': 'Profit ($)'},
                     template="plotly_white")
    st.plotly_chart(fig3, use_container_width=True)

# Chart 4: Monthly Total Profit Trend (Line)
with row2_col2:
    df_trend = df.set_index('Order Date').resample('M')['Total Profit'].sum().reset_index()
    fig4 = px.line(df_trend, x='Order Date', y='Total Profit',
                  title="Monthly Total Profit Trend",
                  labels={'Total Profit': 'Monthly Profit ($)'},
                  template="plotly_white")
    st.plotly_chart(fig4, use_container_width=True)

# Chart 5: Distribution of Transactional Profit (Histogram)
with row3_col1:
    fig5 = px.histogram(df, x='Total Profit', nbins=50,
                       title="Distribution of Transactional Profit & Outliers",
                       labels={'Total Profit': 'Profit Range ($)'},
                       template="plotly_white",
                       color_discrete_sequence=['indianred'])
    # Vertical line for anomaly threshold mentioned in EDA (1.22M)
    fig5.add_vline(x=1222562, line_dash="dash", line_color="black", annotation_text="Anomaly Threshold")
    st.plotly_chart(fig5, use_container_width=True)

# Chart 6: Profit Share by Sales Channel (Pie)
with row3_col2:
    channel_profit = df.groupby('Sales Channel')['Total Profit'].sum().reset_index()
    fig6 = px.pie(channel_profit, values='Total Profit', names='Sales Channel',
                 title="Profit Share by Sales Channel",
                 hole=0.4,
                 template="plotly_white")
    st.plotly_chart(fig6, use_container_width=True)

# Data Table Section
with st.expander("View Raw Sales Data"):
    st.dataframe(df.sort_values(by='Order Date', ascending=False), use_container_width=True)