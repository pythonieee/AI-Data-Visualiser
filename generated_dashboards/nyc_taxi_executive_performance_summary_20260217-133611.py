import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# Set Page Config
st.set_page_config(layout="wide", page_title="NYC Taxi Executive Summary")

# Constants
DATA_PATH = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771315496_uber.csv"

@st.cache_data
def load_and_preprocess_data():
    df = pd.read_csv(DATA_PATH)
    
    # 1. Handle non-numeric/nulls
    df['fare_amount'] = pd.to_numeric(df['fare_amount'], errors='coerce')
    df['passenger_count'] = pd.to_numeric(df['passenger_count'], errors='coerce')
    df['pickup_datetime'] = pd.to_datetime(df['pickup_datetime'], errors='coerce')
    
    # Drop critical nulls
    df = df.dropna(subset=['fare_amount', 'pickup_datetime', 'pickup_longitude', 'pickup_latitude', 'dropoff_longitude', 'dropoff_latitude'])
    
    # 2. Feature Engineering
    # Extract Month/Hour
    df['pickup_month'] = df['pickup_datetime'].dt.strftime('%Y-%m')
    df['pickup_hour'] = df['pickup_datetime'].dt.hour
    
    # Haversine Distance Proxy
    def haversine(lon1, lat1, lon2, lat2):
        lon1, lat1, lon2, lat2 = map(np.radians, [lon1, lat1, lon2, lat2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        return 6371 * c # KM

    df['trip_distance_proxy'] = haversine(
        df['pickup_longitude'], df['pickup_latitude'],
        df['dropoff_longitude'], df['dropoff_latitude']
    )
    
    # Filter 0,0 coordinates for distance analysis
    df_clean_geo = df[(df['pickup_longitude'] != 0) & (df['pickup_latitude'] != 0) & 
                      (df['dropoff_longitude'] != 0) & (df['dropoff_latitude'] != 0)].copy()
    
    # Fare Categories
    def bin_fare(x):
        if x < 10: return 'Budget (<$10)'
        elif x <= 22: return 'Standard ($10-$22)'
        else: return 'Premium (>$22)'
    df['fare_category'] = df['fare_amount'].apply(bin_fare)
    
    return df, df_clean_geo

# Load Data
try:
    df, df_clean_geo = load_and_preprocess_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Sidebar - EDA Insights
st.sidebar.title("Executive Insights")
st.sidebar.markdown("### Summary")
st.sidebar.write("The dataset contains taxi trip records with 200,000 entries. Average fare is approx $11.35.")
st.sidebar.markdown("### Key Observations")
st.sidebar.markdown("- Distance is the primary driver of fare cost.")
st.sidebar.markdown("- Peak fares occur around 5 AM.")
st.sidebar.markdown("- 6-passenger trips command higher avg fares ($12.19).")
st.sidebar.markdown("- ~2% of records have invalid GPS (0,0).")
st.sidebar.markdown("### Anomalies")
st.sidebar.write("17,167 outliers detected (fares > $22.25) via IQR. 3,963 records have impossible 0.0 coordinates.")

# Main Dashboard
st.title("NYC Taxi Executive Performance Summary")

# Row 1
col1, col2 = st.columns(2)

with col1:
    # Monthly Average Fare Trends
    monthly_data = df.groupby('pickup_month')['fare_amount'].mean().reset_index()
    fig1 = px.line(monthly_data, x='pickup_month', y='fare_amount', 
                  title="Monthly Average Fare Trends", 
                  labels={'pickup_month': 'Month', 'fare_amount': 'Avg Fare ($)'},
                  template="plotly_white")
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    # Average Fare by Hour of Day
    hourly_data = df.groupby('pickup_hour')['fare_amount'].mean().reset_index()
    fig2 = px.line(hourly_data, x='pickup_hour', y='fare_amount', 
                  title="Average Fare by Hour of Day",
                  labels={'pickup_hour': 'Hour (24h)', 'fare_amount': 'Avg Fare ($)'},
                  markers=True, template="plotly_white")
    st.plotly_chart(fig2, use_container_width=True)

# Row 2
col3, col4 = st.columns(2)

with col3:
    # Market Share by Passenger Count
    pass_dist = df['passenger_count'].value_counts().reset_index().head(6)
    pass_dist.columns = ['passenger_count', 'count']
    fig3 = px.pie(pass_dist, values='count', names='passenger_count', 
                 title="Market Share by Passenger Count",
                 hole=0.4)
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    # Average Fare by Passenger Group
    pass_fare = df[df['passenger_count'] <= 6].groupby('passenger_count')['fare_amount'].mean().reset_index()
    fig4 = px.bar(pass_fare, x='passenger_count', y='fare_amount', color='passenger_count',
                 title="Average Fare by Passenger Count",
                 labels={'passenger_count': 'Passengers', 'fare_amount': 'Avg Fare ($)'},
                 template="plotly_white")
    st.plotly_chart(fig4, use_container_width=True)

# Row 3
col5, col6 = st.columns(2)

with col5:
    # Fare Amount vs Trip Distance
    # Sampling for performance
    sample_df = df_clean_geo.sample(min(len(df_clean_geo), 5000))
    fig5 = px.scatter(sample_df, x='trip_distance_proxy', y='fare_amount', 
                     opacity=0.4, title="Fare Amount vs. Trip Distance (Sample 5k)",
                     labels={'trip_distance_proxy': 'Distance Proxy (KM)', 'fare_amount': 'Fare ($)'},
                     trendline="ols", template="plotly_white")
    st.plotly_chart(fig5, use_container_width=True)

with col6:
    # Volume by Fare Range
    fare_vol = df['fare_category'].value_counts().reset_index()
    fare_vol.columns = ['fare_category', 'trip_count']
    fig6 = px.bar(fare_vol, x='fare_category', y='trip_count', color='fare_category',
                 title="Volume by Fare Range",
                 labels={'fare_category': 'Fare Tier', 'trip_count': 'Total Trips'},
                 category_orders={"fare_category": ["Budget (<$10)", "Standard ($10-$22)", "Premium (>$22)"]},
                 template="plotly_white")
    st.plotly_chart(fig6, use_container_width=True)