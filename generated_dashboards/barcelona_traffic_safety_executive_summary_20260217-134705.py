import streamlit as st
import pandas as pd
import plotly.express as px

# --- PAGE CONFIG ---
st.set_page_config(page_title="Barcelona Traffic Safety Dashboard", layout="wide")

# --- DATA LOADING ---
DATA_PATH = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771316162_accidents_2017.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    
    # Handle numeric columns
    numeric_cols = ['Mild injuries', 'Serious injuries', 'Victims', 'Vehicles involved', 'Hour', 'Day']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
    # Standardize categorical ordering
    month_order = ['January', 'February', 'March', 'April', 'May', 'June', 
                   'July', 'August', 'September', 'October', 'November', 'December']
    weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    if 'Month' in df.columns:
        df['Month'] = pd.Categorical(df['Month'], categories=month_order, ordered=True)
    if 'Weekday' in df.columns:
        df['Weekday'] = pd.Categorical(df['Weekday'], categories=weekday_order, ordered=True)
        
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# --- SIDEBAR INSIGHTS ---
st.sidebar.title("Executive Insights")
insights = {
    "summary": "This traffic accident dataset tracks incident details across Barcelona, including temporal, geographical, and severity data. The dataset is largely complete with no missing values, though 4 duplicate entries were identified.",
    "key_insights": [
        "Fridays are the most common days for accidents, with peak activity occurring at 14:00 (2 PM).",
        "The Eixample district records the highest frequency of traffic incidents compared to other districts.",
        "Incident severity is primarily characterized by mild injuries, which scale closely with the number of vehicles involved."
    ],
    "correlations": {"Mild injuries": 0.96, "Vehicles involved": 0.35, "Serious injuries": 0.21},
    "anomalies": "Using the IQR method on the 'Victims' feature, 2,954 incidents were identified as anomalies."
}

st.sidebar.info(insights["summary"])
st.sidebar.subheader("Key Takeaways")
for point in insights["key_insights"]:
    st.sidebar.markdown(f"- {point}")
st.sidebar.subheader("Anomalies")
st.sidebar.warning(insights["anomalies"])

# --- MAIN DASHBOARD ---
st.title("Barcelona Traffic Safety Executive Summary")

# Row 1: Key Metrics
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Incidents", len(df))
m2.metric("Total Victims", int(df['Victims'].sum()))
m3.metric("Avg Vehicles/Accident", round(df['Vehicles involved'].mean(), 2))
m4.metric("Serious Injuries", int(df['Serious injuries'].sum()))

# Layout Grid
col1, col2 = st.columns(2)

with col1:
    # 1. Accidents by District
    dist_data = df['District Name'].value_counts().reset_index().head(10)
    dist_data.columns = ['District Name', 'Count']
    fig1 = px.bar(dist_data, x='District Name', y='Count', color='District Name',
                 title="Total Incidents by District (Top 10)")
    st.plotly_chart(fig1, use_container_width=True)

    # 2. Monthly Trend
    monthly_data = df.groupby('Month').size().reset_index(name='Count')
    fig2 = px.line(monthly_data, x='Month', y='Count', markers=True,
                  title="Accident Trends by Month")
    st.plotly_chart(fig2, use_container_width=True)

    # 3. Weekly Distribution
    weekday_data = df.groupby('Weekday').size().reset_index(name='Count')
    fig3 = px.bar(weekday_data, x='Weekday', y='Count', color='Weekday',
                 title="Weekly Distribution of Incidents")
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    # 4. Hourly Peak
    hourly_data = df.groupby('Hour').size().reset_index(name='Count')
    fig4 = px.line(hourly_data, x='Hour', y='Count', 
                  title="Incident Frequency by Hour of Day (24h Scale)")
    st.plotly_chart(fig4, use_container_width=True)

    # 5. Part of Day Pie
    part_data = df['Part of the day'].value_counts().reset_index()
    part_data.columns = ['Part of the day', 'Count']
    fig5 = px.pie(part_data, values='Count', names='Part of the day',
                 title="Share of Incidents by Time of Day")
    st.plotly_chart(fig5, use_container_width=True)

    # 6. Vehicles vs Victims Scatter
    fig6 = px.scatter(df, x='Vehicles involved', y='Victims', color='Part of the day',
                     opacity=0.5, title="Correlation: Vehicles Involved vs Total Victims",
                     marginal_x="box", marginal_y="box")
    st.plotly_chart(fig6, use_container_width=True)

# Row 3: Full Width
st.subheader("Severity Deep Dive")
# 7. Injury Type Comparison
inj_data = df.groupby('District Name')[['Mild injuries', 'Serious injuries']].sum().reset_index()
inj_data = inj_data.sort_values(by='Mild injuries', ascending=False).head(5)
fig7 = px.bar(inj_data, x='District Name', y=['Mild injuries', 'Serious injuries'],
             barmode='group', title="Mild vs Serious Injuries by Top 5 Districts")
st.plotly_chart(fig7, use_container_width=True)

# Data Table
with st.expander("View Raw Data"):
    st.dataframe(df.head(100))