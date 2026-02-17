import streamlit as st
import pandas as pd
import plotly.express as px

# Configuration
st.set_page_config(page_title="Student Performance Executive Overview", layout="wide")

# Data Loading
@st.cache_data
def load_data():
    path = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771316028_StudentsPerformance.csv"
    df = pd.read_csv(path)
    
    # Cleaning/Processing
    score_cols = ['math score', 'reading score', 'writing score']
    for col in score_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    df = df.dropna(subset=score_cols)
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Sidebar Insights
st.sidebar.title("Data Insights")
st.sidebar.markdown("### Summary")
st.sidebar.info("This dataset explores student performance across math, reading, and writing, revealing how preparation and socioeconomic factors like lunch programs influence academic outcomes.")

st.sidebar.markdown("### Key Insights")
insights = [
    "Students who completed a test preparation course averaged significantly higher scores (72.67) compared to those who did not (65.04).",
    "Lunch type serves as a strong socioeconomic indicator, with students on standard lunch outperforming those on free/reduced lunch by over 8 points on average.",
    "Reading and writing scores show a near-perfect correlation, indicating that proficiency in one verbal area almost certainly predicts success in the other."
]
for insight in insights:
    st.sidebar.write(f"- {insight}")

st.sidebar.markdown("### Correlations")
st.sidebar.json({"reading_writing": 0.95, "math_reading": 0.82, "math_writing": 0.8})

st.sidebar.markdown("### Anomalies")
st.sidebar.warning("19 total anomalies detected: 8 in math, 6 in reading, and 5 in writing, typically representing students with scores significantly below their peers.")

# Header
st.title("Student Performance Executive Overview")
st.markdown("---")

# Layout Grid
col1, col2 = st.columns(2)

with col1:
    # 1. Test Prep Impact
    prep_data = df.groupby('test preparation course')['math score'].mean().reset_index()
    fig1 = px.bar(prep_data, x='test preparation course', y='math score', 
                 color='test preparation course', title="Impact of Test Preparation on Math Performance",
                 labels={'math score': 'Avg Math Score'})
    st.plotly_chart(fig1, use_container_width=True)

    # 2. Reading vs Writing Correlation
    fig2 = px.scatter(df, x='reading score', y='writing score', color='gender',
                     title="Correlation: Reading vs. Writing Proficiency",
                     trendline="ols")
    st.plotly_chart(fig2, use_container_width=True)

    # 3. Gender Distribution
    gender_data = df['gender'].value_counts().reset_index()
    gender_data.columns = ['gender', 'count']
    fig3 = px.pie(gender_data, values='count', names='gender', 
                 title="Student Population by Gender", hole=0.4)
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    # 4. Socioeconomic Lunch Impact
    lunch_data = df.groupby('lunch')['math score'].mean().reset_index()
    fig4 = px.bar(lunch_data, x='lunch', y='math score', color='lunch',
                 title="Average Math Score by Lunch Type",
                 labels={'math score': 'Avg Math Score'})
    st.plotly_chart(fig4, use_container_width=True)

    # 5. Parental Education
    edu_data = df.groupby('parental level of education')['reading score'].mean().reset_index()
    edu_data = edu_data.sort_values(by='reading score', ascending=False)
    fig5 = px.bar(edu_data, x='parental level of education', y='reading score',
                 color='parental level of education', title="Reading Scores by Parental Education Level",
                 labels={'reading score': 'Avg Reading Score'})
    fig5.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig5, use_container_width=True)

    # 6. Ethnic Group Performance
    ethnic_data = df.groupby('race/ethnicity')['writing score'].mean().reset_index()
    fig6 = px.bar(ethnic_data, x='race/ethnicity', y='writing score',
                 color='race/ethnicity', title="Writing Scores by Race/Ethnicity Group",
                 labels={'writing score': 'Avg Writing Score'})
    st.plotly_chart(fig6, use_container_width=True)

# Footer/Data View
if st.checkbox("Show Raw Data"):
    st.dataframe(df)