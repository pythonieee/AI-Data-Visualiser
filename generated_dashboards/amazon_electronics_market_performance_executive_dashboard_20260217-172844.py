import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# Set page config
st.set_page_config(layout="wide", page_title="Amazon Electronics Market Dashboard")

# Constants
DATA_PATH = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771329456_amazon.csv"

def clean_currency(value):
    if isinstance(value, str):
        return float(value.replace('INR', '').replace(chr(8377), '').replace(',', '').strip())
    return value

def clean_percentage(value):
    if isinstance(value, str):
        return float(value.replace('%', '').strip())
    return value

def clean_rating(value):
    try:
        return float(str(value).replace(',', '').strip())
    except ValueError:
        return np.nan

@st.cache_data
def load_and_preprocess_data():
    df = pd.read_csv(DATA_PATH)
    
    # Numeric conversions
    df['discounted_price'] = df['discounted_price'].apply(clean_currency)
    df['actual_price'] = df['actual_price'].apply(clean_currency)
    df['discount_percentage'] = df['discount_percentage'].apply(clean_percentage)
    df['rating'] = df['rating'].apply(clean_rating)
    df['rating_count'] = pd.to_numeric(df['rating_count'].astype(str).str.replace(',', ''), errors='coerce')
    
    # Drop rows where critical numeric conversions failed
    df = df.dropna(subset=['discounted_price', 'actual_price', 'rating', 'rating_count'])
    
    # Simplify category for visualization (taking the primary category)
    df['main_category'] = df['category'].apply(lambda x: str(x).split('|')[0] if '|' in str(x) else str(x))
    
    return df

try:
    df = load_and_preprocess_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Sidebar - Key Insights
st.sidebar.title("Market Insights")
st.sidebar.markdown("### Summary")
st.sidebar.info("This dataset encompasses Amazon product listings primarily in the electronics and accessories category. Prices and ratings have been cleaned for analysis.")

st.sidebar.markdown("### Key Insights")
insights = [
    "Aggressive pricing strategies: discounts frequently 43% - 90%.",
    "Cables & Accessories show high market penetration (94k+ reviews).",
    "Customer satisfaction tightly clustered between 3.9 and 4.2.",
    "Feature-rich descriptions focus on durability and compatibility."
]
for insight in insights:
    st.sidebar.write(f"- {insight}")

st.sidebar.markdown("### Statistics")
st.sidebar.write(f"**Total Products:** {len(df)}")
st.sidebar.write(f"**Avg Discount:** {df['discount_percentage'].mean():.1f}%")

# Main Dashboard
st.title("Amazon Electronics Market Performance Executive Dashboard")

# Define Top 10 Categories by volume for filtering consistency
top_10_cats = df['main_category'].value_counts().nlargest(10).index.tolist()
df_top_cats = df[df['main_category'].isin(top_10_cats)]

# Row 1: Market Composition & Engagement
col1, col2 = st.columns(2)

with col1:
    # category_distribution_pie
    pie_data = df.copy()
    pie_data['category_display'] = pie_data['main_category'].apply(lambda x: x if x in top_10_cats else 'Other')
    fig1 = px.pie(pie_data, names='category_display', title="Market Composition: Top 10 Categories",
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    # top_engaged_products_bar
    top_eng = df.nlargest(10, 'rating_count').copy()
    top_eng['short_name'] = top_eng['product_name'].str[:40] + "..."
    fig2 = px.bar(top_eng, x='rating_count', y='short_name', orientation='h',
                 color='main_category', title="Top 10 Products by Customer Engagement",
                 labels={'rating_count': 'Review Volume', 'short_name': 'Product'})
    fig2.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig2, use_container_width=True)

# Row 2: Pricing Analysis
col3, col4 = st.columns(2)

with col3:
    # avg_discount_by_category_bar
    disc_data = df_top_cats.groupby('main_category')['discount_percentage'].mean().reset_index()
    fig3 = px.bar(disc_data, x='main_category', y='discount_percentage', 
                 color='main_category', title="Average Discount % by Category",
                 labels={'discount_percentage': 'Avg Discount %', 'main_category': 'Category'})
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    # price_gap_analysis_bar
    gap_data = df_top_cats.groupby('main_category')[['discounted_price', 'actual_price']].mean().reset_index()
    fig4 = px.bar(gap_data, x='main_category', y=['actual_price', 'discounted_price'],
                 barmode='group', title="Avg Actual vs Discounted Price",
                 labels={'value': 'Price (INR)', 'main_category': 'Category'})
    st.plotly_chart(fig4, use_container_width=True)

# Row 3: Quality & Correlation
col5, col6 = st.columns(2)

with col5:
    # customer_satisfaction_bar
    sat_data = df_top_cats.groupby('main_category')['rating'].mean().reset_index()
    fig5 = px.bar(sat_data, x='main_category', y='rating',
                 color='rating', title="Average Customer Rating by Category",
                 range_y=[3.0, 5.0], color_continuous_scale='RdYlGn')
    st.plotly_chart(fig5, use_container_width=True)

with col6:
    # rating_vs_engagement_scatter
    fig6 = px.scatter(df_top_cats, x='rating', y='rating_count', 
                     color='main_category', size='discounted_price',
                     hover_name='product_name', title="Rating Score vs. Review Volume",
                     labels={'rating': 'Rating Score', 'rating_count': 'Review Volume'})
    st.plotly_chart(fig6, use_container_width=True)

# Footer/Data Table
with st.expander("View Raw Filtered Data"):
    st.dataframe(df[['product_name', 'main_category', 'discounted_price', 'rating', 'rating_count']])