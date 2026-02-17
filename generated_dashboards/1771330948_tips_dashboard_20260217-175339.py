import streamlit as st
import pandas as pd
import plotly.express as px

# Set page configuration
st.set_page_config(page_title="Restaurant Performance Dashboard", layout="wide")

# Constants
DATA_PATH = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771330948_tips.csv"
INSIGHTS = {
    "summary": "The tips dataset contains 244 records of restaurant transactions. The data is highly integral with no missing values and only one duplicate. The analysis reveals a strong positive relationship between bill size and tipping behavior, with notable differences across service times.",
    "key_insights": [
        "Total bill is the primary driver of tip amounts with a strong positive correlation.",
        "Dinner service produces higher average tips ($3.10) compared to Lunch service ($2.73).",
        "The dataset contains a majority of small groups, with an average party size of 2.57."
    ],
    "correlations": {"total_bill": 0.6757, "size": 0.4893},
    "anomalies": "The IQR method identified 9 outliers in total_bill and 9 outliers in tips, indicating infrequent but significant high-value transactions."
}

@st.cache_data
def load_data():
    try:
        df = pd.read_csv(DATA_PATH)
        # Data Cleaning: Handle non-numeric/nulls for numeric columns
        numeric_cols = ['total_bill', 'tip', 'size']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        df = df.dropna(subset=numeric_cols)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

def main():
    df = load_data()
    
    if df.empty:
        st.warning("Data could not be loaded. Please check the file path.")
        return

    # Sidebar: Key Insights
    st.sidebar.title("Data Insights")
    st.sidebar.subheader("Key Findings")
    for insight in INSIGHTS["key_insights"]:
        st.sidebar.info(insight)
    
    st.sidebar.subheader("Correlations (with Tips)")
    for key, val in INSIGHTS["correlations"].items():
        st.sidebar.metric(label=key.replace('_', ' ').title(), value=val)
    
    st.sidebar.subheader("Anomalies")
    st.sidebar.write(INSIGHTS["anomalies"])

    # Main Dashboard Header
    st.title("Restaurant Performance and Tipping Behavior Analysis")
    st.markdown(f"**Summary:** {INSIGHTS['summary']}")
    
    # Dashboard Grid
    col1, col2 = st.columns(2)

    with col1:
        # Chart 1: Scatter Plot
        fig1 = px.scatter(df, x="total_bill", y="tip", color="smoker",
                         title="Correlation: Total Bill vs Tip (by Smoker Status)",
                         labels={"total_bill": "Total Bill ($)", "tip": "Tip ($)"},
                         template="plotly_white", trendline="ols")
        st.plotly_chart(fig1, use_container_width=True)

        # Chart 3: Bar (Average Tip)
        avg_tip_time = df.groupby('time')['tip'].mean().reset_index()
        fig3 = px.bar(avg_tip_time, x="time", y="tip", color="time",
                     title="Average Tip Amount: Lunch vs. Dinner",
                     labels={"tip": "Average Tip ($)", "time": "Service Time"},
                     template="plotly_white")
        st.plotly_chart(fig3, use_container_width=True)

        # Chart 5: Revenue by Day/Time
        rev_day_time = df.groupby(['day', 'time'])['total_bill'].sum().reset_index()
        fig5 = px.bar(rev_day_time, x="day", y="total_bill", color="time", barmode="group",
                     title="Total Revenue by Day and Service Time",
                     labels={"total_bill": "Total Revenue ($)", "day": "Day of Week"},
                     template="plotly_white")
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        # Chart 2: Box Plot
        fig2 = px.box(df, x="day", y="tip", points="all",
                     title="Tip Distribution across Days of the Week",
                     labels={"tip": "Tip Amount ($)", "day": "Day"},
                     template="plotly_white", category_orders={"day": ["Thur", "Fri", "Sat", "Sun"]})
        st.plotly_chart(fig2, use_container_width=True)

        # Chart 4: Violin Plot
        fig4 = px.violin(df, x="day", y="total_bill", color="sex", box=True, points="all",
                        title="Spending Density by Day and Gender",
                        labels={"total_bill": "Total Bill ($)", "day": "Day"},
                        template="plotly_white")
        st.plotly_chart(fig4, use_container_width=True)

        # Chart 6: Transaction Volume
        vol_size = df.groupby('size').size().reset_index(name='count')
        fig6 = px.bar(vol_size, x="size", y="count", 
                     title="Transaction Volume by Party Size",
                     labels={"count": "Number of Transactions", "size": "Party Size"},
                     template="plotly_white")
        st.plotly_chart(fig6, use_container_width=True)

if __name__ == "__main__":
    main()