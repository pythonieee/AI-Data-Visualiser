import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(page_title="Student Academic Performance Executive Overview", layout="wide")

# Load Data
@st.cache_data
def load_data():
    path = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771315939_StudentsPerformance.csv"
    df = pd.read_csv(path)
    # Convert scores to numeric and handle nulls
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

# Sidebar - Insights
st.sidebar.title("Data Insights")
st.sidebar.subheader("Summary")
st.sidebar.write("The dataset evaluates 1,000 students across demographic and academic variables, showing high data integrity. Performance metrics are consistent, though math shows more variability.")

st.sidebar.subheader("Key Insights")
key_insights = [
    "A near-perfect correlation (0.95) exists between reading and writing scores.",
    "Students with 'standard' lunch consistently outperform those with 'free/reduced' lunch.",
    "Completion of a test preparation course correlates with higher scores.",
    "Math scores have the highest volatility and contain the most outliers."
]
for insight in key_insights:
    st.sidebar.markdown(f"- {insight}")

st.sidebar.subheader("Anomalies")
st.sidebar.write("Detected 19 total outliers using the IQR method: 8 in math scores, 6 in reading, and 5 in writing.")

# Main Dashboard
st.title("Student Academic Performance Executive Overview")

# Grid Layout
col1, col2 = st.columns(2)

with col1:
    # Chart 1: Average Performance Across Subjects
    st.subheader("Average Performance Across Subjects")
    subject_avg = df[['math score', 'reading score', 'writing score']].mean().reset_index()
    subject_avg.columns = ['Subject', 'Average Score']
    fig1 = px.bar(subject_avg, x='Subject', y='Average Score', color='Subject',
                 labels={'Subject': 'Subject', 'Average Score': 'Mean Score'})
    st.plotly_chart(fig1, use_container_width=True)
    st.caption("High-level comparison of performance in Math, Reading, and Writing.")

with col2:
    # Chart 2: Impact of Socioeconomic Status on Math Scores
    st.subheader("Impact of Socioeconomic Status on Math Scores")
    lunch_math = df.groupby('lunch')['math score'].mean().reset_index()
    fig2 = px.bar(lunch_math, x='lunch', y='math score', color='lunch',
                 labels={'lunch': 'Lunch Type', 'math score': 'Avg Math Score'})
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("Visualizes the performance gap based on financial assistance status.")

col3, col4 = st.columns(2)

with col3:
    # Chart 3: Effect of Test Preparation on Literacy Scores
    st.subheader("Effect of Test Preparation on Literacy Scores")
    prep_reading = df.groupby('test preparation course')['reading score'].mean().reset_index()
    fig3 = px.bar(prep_reading, x='test preparation course', y='reading score', color='test preparation course',
                 labels={'test preparation course': 'Course Status', 'reading score': 'Avg Reading Score'})
    st.plotly_chart(fig3, use_container_width=True)
    st.caption("Demonstrates the positive correlation between course completion and reading outcomes.")

with col4:
    # Chart 4: Correlation Between Reading and Writing Skills
    st.subheader("Correlation Between Reading and Writing Skills")
    fig4 = px.scatter(df, x='reading score', y='writing score', color='gender',
                     opacity=0.6, trendline="ols",
                     labels={'reading score': 'Reading Score', 'writing score': 'Writing Score'})
    st.plotly_chart(fig4, use_container_width=True)
    st.caption("Highlights the linear relationship (0.95 correlation) between literacy skills.")

col5, col6 = st.columns(2)

with col5:
    # Chart 5: Parental Education Background
    st.subheader("Parental Education Background")
    parental_counts = df['parental level of education'].value_counts().reset_index().head(6)
    parental_counts.columns = ['Education Level', 'Student Count']
    fig5 = px.pie(parental_counts, values='Student Count', names='Education Level', hole=0.3)
    st.plotly_chart(fig5, use_container_width=True)
    st.caption("Educational background distribution of the student body.")

with col6:
    # Chart 6: Math Performance by Race/Ethnicity Group
    st.subheader("Math Performance by Race/Ethnicity Group")
    race_math = df.groupby('race/ethnicity')['math score'].mean().reset_index()
    fig6 = px.bar(race_math, x='race/ethnicity', y='math score', color='race/ethnicity',
                 labels={'race/ethnicity': 'Group', 'math score': 'Avg Math Score'})
    st.plotly_chart(fig6, use_container_width=True)
    st.caption("Compares math scores across different ethnic groups.")