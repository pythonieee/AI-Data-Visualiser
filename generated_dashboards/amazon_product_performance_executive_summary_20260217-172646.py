import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(page_title="Amazon Product Performance", layout="wide")

# 2. Data Loading and Cleaning
@st.cache_data
def load_and_clean_data(path):
    df = pd.read_csv(path)
    
    # Cleaning numeric columns
    def clean_currency(val):
        if isinstance(val, str):
            return val.replace(',', '').replace('$', '').replace('&#8377;', '').replace('\u20b9', '')
        return val

    cols_to_clean = ['discounted_price', 'actual_price', 'discount_percentage', 'rating', 'rating_count']
    for col in cols_to_clean:
        if col in df.columns:
            if col == 'discount_percentage':
                df[col] = df[col].astype(str).str.replace('%', '')
            df[col] = pd.to_numeric(df[col].apply(clean_currency), errors='coerce')
    
    # Handling missing values
    df['rating_count'] = df['rating_count'].fillna(0)
    df['rating'] = df['rating'].fillna(df['rating'].mean())
    
    # Extracting main category
    df['main_category'] = df['category'].str.split('|').str[0]
    
    return df

DATA_PATH = r"E:\Resume Projects\Ai Data Visulaizer\generated_dashboards\data\1771329334_amazon.csv"
try:
    df = load_and_clean_data(DATA_PATH)
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# 3. Sidebar - Key Insights
st.sidebar.title("Executive Insights")
st.sidebar.markdown("### Summary")
st.sidebar.write("The dataset contains 1,465 entries. Average rating: 4.10. Average discount: 47.69%.")

st.sidebar.markdown("### Key Findings")
insights = [
    "Electronics is the dominant category.",
    "Positive correlation between rating volume and scores.",
    "Price cuts (discounts) show low correlation (0.15) with product quality."
]
for insight in insights:
    st.sidebar.info(insight)

st.sidebar.markdown("### Correlations")
st.sidebar.json({"discounted_price": 0.1203, "actual_price": 0.1222, "discount_percentage": 0.1555, "rating_count": 0.1022})

# 4. Main Dashboard UI
st.title("Amazon Product Performance Executive Summary")

col1, col2 = st.columns(2)

with col1:
    # Chart 1: Market Share Pie
    cat_counts = df['main_category'].value_counts().reset_index().head(10)
    cat_counts.columns = ['category', 'count']
    fig1 = px.pie(cat_counts, values='count', names='category', title="Market Share by Product Category (Top 10)")
    st.plotly_chart(fig1, use_container_width=True)

    # Chart 3: Discount Percentage Bar
    avg_disc = df.groupby('main_category')['discount_percentage'].mean().reset_index().sort_values('discount_percentage', ascending=False).head(10)
    fig3 = px.bar(avg_disc, x='main_category', y='discount_percentage', color='main_category', title="Avg Discount % by Category")
    st.plotly_chart(fig3, use_container_width=True)

    # Chart 5: Price Gap Bar
    price_gap = df.groupby('main_category')[['actual_price', 'discounted_price']].mean().reset_index().head(10)
    price_gap_melted = price_gap.melt(id_vars='main_category', var_name='Price Type', value_name='Price')
    fig5 = px.bar(price_gap_melted, x='main_category', y='Price', color='Price Type', barmode='group', title="Actual vs. Discounted Price Gap")
    st.plotly_chart(fig5, use_container_width=True)

with col2:
    # Chart 2: Avg Customer Rating Bar
    avg_rating = df.groupby('main_category')['rating'].mean().reset_index().sort_values('rating', ascending=False).head(10)
    fig2 = px.bar(avg_rating, x='main_category', y='rating', color='main_category', title="Avg Customer Rating per Category")
    st.plotly_chart(fig2, use_container_width=True)

    # Chart 4: Popularity vs Rating Scatter
    top_5_cats = df['main_category'].value_counts().head(5).index
    df_filtered = df[df['main_category'].isin(top_5_cats)]
    fig4 = px.scatter(df_filtered, x='rating_count', y='rating', color='main_category', hover_name='product_name', title="Popularity vs. User Satisfaction")
    st.plotly_chart(fig4, use_container_width=True)

    # Chart 6: Top 10 Most Reviewed Products
    top_reviewed = df.nlargest(10, 'rating_count').copy()
    top_reviewed['short_name'] = top_reviewed['product_name'].str[:40] + "..."
    fig6 = px.bar(top_reviewed, x='rating_count', y='short_name', orientation='h', color='main_category', title="Top 10 Products by Review Volume")
    fig6.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig6, use_container_width=True)

# Footer/Raw Data
if st.checkbox("Show Raw Data"):
    st.dataframe(df.head(50))