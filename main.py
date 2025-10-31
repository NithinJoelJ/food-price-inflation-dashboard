import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import json
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings('ignore')

# Configure the page
st.set_page_config(
    page_title="Food Price & Inflation Dashboard",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_KEY = "E25315D7-93D6-3E9E-A54B-384E03C75C40"
BASE_URL = "https://quickstats.nass.usda.gov/api/api_GET/"


class AgriculturalDataAPI:
    def __init__(self, api_key):
        self.api_key = api_key

    def fetch_data(self, params):
        """Fetch data from USDA API"""
        params['key'] = self.api_key
        params['format'] = 'JSON'

        try:
            response = requests.get(BASE_URL, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Error fetching data: {e}")
            return None

    def get_commodity_prices(self, commodity, years=5):
        """Get commodity prices for specified years"""
        end_year = datetime.now().year
        start_year = end_year - years

        params = {
            'commodity_desc': commodity,
            'statisticcat_desc': 'PRICE RECEIVED',
            'unit_desc': 'DOLLARS',
            'year__GE': start_year,
            'agg_level_desc': 'NATIONAL',
            'frequency_desc': 'MONTHLY'
        }

        return self.fetch_data(params)


# Initialize API
api = AgriculturalDataAPI(API_KEY)


# Sample data generation for demonstration
def generate_sample_data():
    """Generate sample agricultural data for demonstration"""
    commodities = ['CORN', 'SOYBEANS', 'WHEAT', 'COTTON', 'CATTLE', 'HOGS', 'MILK']

    # Create date range for last 5 years
    dates = pd.date_range(start='2019-01-01', end=datetime.now(), freq='M')

    data = []
    for commodity in commodities:
        # Generate realistic price patterns with trends and seasonality
        base_price = np.random.uniform(50, 200)
        trend = np.random.uniform(-0.5, 0.8)
        seasonal_amplitude = np.random.uniform(5, 20)

        for date in dates:
            # Add trend and seasonality
            months_passed = (date.year - 2019) * 12 + date.month
            seasonal = seasonal_amplitude * np.sin(2 * np.pi * date.month / 12)
            noise = np.random.normal(0, 3)

            price = base_price + trend * months_passed + seasonal + noise
            price = max(price, 10)  # Ensure positive prices

            data.append({
                'commodity': commodity,
                'date': date,
                'price': round(price, 2),
                'year': date.year,
                'month': date.month,
                'region': 'NATIONAL'
            })

    return pd.DataFrame(data)


# Generate enhanced regional data for maps
def generate_regional_map_data():
    """Generate comprehensive regional data for map visualizations"""
    states = ['AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
              'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
              'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
              'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
              'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY']

    commodities = ['CORN', 'SOYBEANS', 'WHEAT', 'COTTON', 'CATTLE', 'HOGS', 'MILK']

    regional_data = []

    for state in states:
        for commodity in commodities:
            # Generate base prices with regional variations
            base_prices = {
                'CORN': np.random.uniform(3.5, 6.0),
                'SOYBEANS': np.random.uniform(8.0, 14.0),
                'WHEAT': np.random.uniform(4.0, 7.5),
                'COTTON': np.random.uniform(0.65, 0.95),
                'CATTLE': np.random.uniform(120, 180),
                'HOGS': np.random.uniform(60, 100),
                'MILK': np.random.uniform(16, 22)
            }

            base_price = base_prices[commodity]
            regional_variation = np.random.uniform(0.7, 1.3)
            price = base_price * regional_variation

            # Production volume (for dot density map)
            production_volume = np.random.randint(1000, 100000)

            # Price change for distortion map
            price_change = np.random.uniform(-15, 15)

            regional_data.append({
                'state': state,
                'commodity': commodity,
                'price': round(price, 2),
                'production_volume': production_volume,
                'price_change_pct': round(price_change, 1),
                'region': get_region_from_state(state)
            })

    return pd.DataFrame(regional_data)


def get_region_from_state(state):
    """Map states to regions"""
    northeast = ['CT', 'ME', 'MA', 'NH', 'RI', 'VT', 'NJ', 'NY', 'PA']
    midwest = ['IL', 'IN', 'IA', 'KS', 'MI', 'MN', 'MO', 'NE', 'ND', 'OH', 'SD', 'WI']
    south = ['AL', 'AR', 'DE', 'FL', 'GA', 'KY', 'LA', 'MD', 'MS', 'NC', 'OK', 'SC', 'TN', 'TX', 'VA', 'WV']
    west = ['AK', 'AZ', 'CA', 'CO', 'HI', 'ID', 'MT', 'NV', 'NM', 'OR', 'UT', 'WA', 'WY']

    if state in northeast:
        return 'Northeast'
    elif state in midwest:
        return 'Midwest'
    elif state in south:
        return 'South'
    elif state in west:
        return 'West'
    else:
        return 'Other'


# Load data
@st.cache_data
def load_data():
    """Load and cache data"""
    return generate_sample_data()


@st.cache_data
def load_map_data():
    """Load and cache map data"""
    return generate_regional_map_data()


# Create the Streamlit app
def main():
    st.title("🌾 Food Price & Inflation Impact Dashboard")
    st.markdown("### Advanced Data Visualization Techniques - CSI3005")

    # Sidebar for user inputs
    st.sidebar.header("Dashboard Controls")

    # User type selection
    user_type = st.sidebar.radio("Select User Type:", ["Consumer", "Farmer"])

    # Date range selection
    col1, col2 = st.sidebar.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=datetime(2022, 1, 1))
    with col2:
        end_date = st.date_input("End Date", value=datetime.now())

    # Commodity selection
    commodities = ['CORN', 'SOYBEANS', 'WHEAT', 'COTTON', 'CATTLE', 'HOGS', 'MILK']
    selected_commodities = st.sidebar.multiselect(
        "Select Commodities:",
        commodities,
        default=['CORN', 'WHEAT', 'CATTLE']
    )

    # Load data
    df = load_data()
    map_df = load_map_data()

    # Filter data based on selections
    filtered_df = df[
        (df['commodity'].isin(selected_commodities)) &
        (df['date'] >= pd.to_datetime(start_date)) &
        (df['date'] <= pd.to_datetime(end_date))
        ]

    filtered_map_df = map_df[map_df['commodity'].isin(selected_commodities)]

    if filtered_df.empty:
        st.warning("No data available for the selected filters.")
        return

    # Main dashboard
    st.header(f"📊 Agricultural Price Analysis - {user_type} View")

    # Visualization 1: Multi-Line Chart - Price Trends (Module 1, 5)
    st.subheader("1. Multi-Commodity Price Trends")
    fig1 = px.line(
        filtered_df,
        x='date',
        y='price',
        color='commodity',
        title='Commodity Price Trends Over Time',
        labels={'price': 'Price ($)', 'date': 'Date'}
    )
    st.plotly_chart(fig1, use_container_width=True)

    # MAP VISUALIZATION 1: Choropleth Map - Regional Price Variations
    st.subheader("2. Regional Price Variations - Choropleth Map")

    if selected_commodities:
        # Aggregate data for selected commodities
        state_avg_prices = filtered_map_df.groupby('state')['price'].mean().reset_index()

        fig_choropleth = px.choropleth(
            state_avg_prices,
            locations='state',
            locationmode='USA-states',
            color='price',
            scope='usa',
            color_continuous_scale='Viridis',
            title='Average Commodity Prices by State',
            labels={'price': 'Average Price ($)'}
        )

        fig_choropleth.update_layout(
            geo=dict(
                lakecolor='rgb(255, 255, 255)',
                landcolor='rgb(217, 217, 217)'
            )
        )
        st.plotly_chart(fig_choropleth, use_container_width=True)

    # Visualization 3: Heatmap - Monthly Price Changes (Module 5)
    st.subheader("3. Monthly Price Change Heatmap")

    # Prepare data for heatmap
    heatmap_data = filtered_df.pivot_table(
        index='commodity',
        columns=filtered_df['date'].dt.strftime('%Y-%m'),
        values='price',
        aggfunc='mean'
    ).pct_change(axis=1) * 100

    fig4 = px.imshow(
        heatmap_data.iloc[:, -12:],  # Last 12 months
        aspect='auto',
        title='Monthly Price Change Percentage Heatmap',
        color_continuous_scale='RdYlGn_r'
    )
    st.plotly_chart(fig4, use_container_width=True)

    # MAP VISUALIZATION 2: Dot Density Map - Production Distribution
    st.subheader("4. Agricultural Production Distribution - Dot Density Map")

    if selected_commodities:
        # Create a scatter plot on map for production density
        fig_dot_density = px.scatter_geo(
            filtered_map_df,
            lat=np.random.uniform(25, 49, len(filtered_map_df)),  # Simulated latitudes
            lon=np.random.uniform(-125, -66, len(filtered_map_df)),  # Simulated longitudes
            size='production_volume',
            color='commodity',
            hover_name='state',
            hover_data={'price': True, 'production_volume': True},
            scope='usa',
            title='Production Volume Distribution by State and Commodity',
            size_max=30
        )

        fig_dot_density.update_layout(
            geo=dict(
                landcolor='rgb(217, 217, 217)',
                countrycolor='white'
            )
        )
        st.plotly_chart(fig_dot_density, use_container_width=True)

    # Visualization 5: Alert Panel (Module 6)
    st.subheader("5. Price Alert Dashboard")

    # Calculate recent price changes
    recent_data = filtered_df[filtered_df['date'] >= (datetime.now() - timedelta(days=90)).replace(tzinfo=None)]
    price_alerts = recent_data.groupby('commodity').apply(
        lambda x: (x['price'].iloc[-1] - x['price'].iloc[0]) / x['price'].iloc[0] * 100
    ).round(2)

    alert_cols = st.columns(4)
    for idx, (commodity, change) in enumerate(price_alerts.items()):
        col_idx = idx % 4
        with alert_cols[col_idx]:
            if abs(change) > 10:
                st.error(f"🚨 {commodity}\n{change}%")
            elif abs(change) > 5:
                st.warning(f"⚠️ {commodity}\n{change}%")
            else:
                st.success(f"✅ {commodity}\n{change}%")

    # MAP VISUALIZATION 3: Distortion Map - Price Change Impact
    st.subheader("6. Price Change Impact - Distortion Map")

    if selected_commodities:
        # Create a distortion effect using bubble sizes
        state_price_changes = filtered_map_df.groupby('state').agg({
            'price_change_pct': 'mean',
            'production_volume': 'sum'
        }).reset_index()

        fig_distortion = px.scatter_geo(
            state_price_changes,
            lat=np.random.uniform(25, 49, len(state_price_changes)),
            lon=np.random.uniform(-125, -66, len(state_price_changes)),
            size=np.abs(state_price_changes['price_change_pct']) * 10,  # Distortion effect
            color='price_change_pct',
            color_continuous_scale='RdYlGn_r',
            hover_name='state',
            hover_data={'price_change_pct': ':.1f', 'production_volume': True},
            scope='usa',
            title='Price Change Impact by State (Size indicates magnitude of change)',
            size_max=50
        )

        fig_distortion.update_layout(
            geo=dict(
                landcolor='rgb(217, 217, 217)',
                countrycolor='white'
            )
        )
        st.plotly_chart(fig_distortion, use_container_width=True)

    # Visualization 7: Current Price Ranking (Module 2)
    st.subheader("7. Current Price Ranking")

    latest_prices = filtered_df.groupby('commodity').last()['price'].sort_values(ascending=False)

    fig7 = px.bar(
        x=latest_prices.values,
        y=latest_prices.index,
        orientation='h',
        title='Current Price Ranking',
        color=latest_prices.values,
        color_continuous_scale='Viridis'
    )
    fig7.update_layout(xaxis_title='Price ($)', yaxis_title='Commodity')
    st.plotly_chart(fig7, use_container_width=True)

    # User-specific visualizations
    if user_type == "Farmer":
        # Visualization 8: Farm-Price vs Retail-Price Spread
        st.subheader("8. Farm Price vs Retail Price Spread")

        # Simulate retail prices (typically higher than farm prices)
        spread_data = []
        for commodity in selected_commodities:
            farm_price = filtered_df[filtered_df['commodity'] == commodity]['price'].mean()
            retail_price = farm_price * np.random.uniform(1.5, 3.0)  # Retail markup

            spread_data.append({
                'commodity': commodity,
                'farm_price': farm_price,
                'retail_price': retail_price,
                'spread': retail_price - farm_price
            })

        spread_df = pd.DataFrame(spread_data)

        fig8 = go.Figure()
        fig8.add_trace(go.Bar(name='Farm Price', x=spread_df['commodity'], y=spread_df['farm_price']))
        fig8.add_trace(go.Bar(name='Retail Price', x=spread_df['commodity'], y=spread_df['retail_price']))
        fig8.update_layout(title='Farm Price vs Retail Price Spread', barmode='group')
        st.plotly_chart(fig8, use_container_width=True)

    else:  # Consumer view
        # Visualization 9: Cost of Food Basket Over Time
        st.subheader("8. Cost of Essential Food Basket Over Time")

        # Define a typical consumer basket
        basket_items = {
            'CORN': 0.3,  # Weight in basket
            'WHEAT': 0.25,
            'MILK': 0.2,
            'CATTLE': 0.25
        }

        basket_costs = []
        for date in filtered_df['date'].unique():
            total_cost = 0
            for item, weight in basket_items.items():
                item_data = filtered_df[(filtered_df['commodity'] == item) & (filtered_df['date'] == date)]
                if not item_data.empty:
                    total_cost += item_data['price'].iloc[0] * weight
            basket_costs.append({'date': date, 'basket_cost': total_cost})

        basket_df = pd.DataFrame(basket_costs)

        fig10 = px.line(
            basket_df,
            x='date',
            y='basket_cost',
            title='Monthly Cost of Essential Food Basket',
            labels={'basket_cost': 'Cost ($)', 'date': 'Date'}
        )
        st.plotly_chart(fig10, use_container_width=True)

    # Visualization 10: Substitution Suggestion (Module 2, 5)
    st.subheader("9. Smart Substitution Suggestions")

    # Calculate nutritional score (simulated)
    nutrition_scores = {
        'CORN': 65, 'SOYBEANS': 80, 'WHEAT': 70, 'COTTON': 40,
        'CATTLE': 75, 'HOGS': 70, 'MILK': 85
    }

    substitution_data = []
    for commodity in selected_commodities:
        price_change = price_alerts.get(commodity, 0)
        substitution_data.append({
            'commodity': commodity,
            'price_change': price_change,
            'nutrition_score': nutrition_scores.get(commodity, 50)
        })

    sub_df = pd.DataFrame(substitution_data)

    fig12 = px.scatter(
        sub_df,
        x='price_change',
        y='nutrition_score',
        text='commodity',
        size=[20] * len(sub_df),
        title='Substitution Analysis: Price Change vs Nutritional Value',
        labels={'price_change': 'Price Change (%)', 'nutrition_score': 'Nutritional Score'}
    )

    # Add quadrant lines
    fig12.add_hline(y=70, line_dash="dash", line_color="red")
    fig12.add_vline(x=0, line_dash="dash", line_color="red")

    # Add quadrant annotations
    fig12.add_annotation(x=-5, y=85, text="Best Choices", showarrow=False, font=dict(color="green"))
    fig12.add_annotation(x=5, y=85, text="Premium Healthy", showarrow=False, font=dict(color="blue"))
    fig12.add_annotation(x=-5, y=55, text="Budget Options", showarrow=False, font=dict(color="orange"))
    fig12.add_annotation(x=5, y=55, text="Avoid", showarrow=False, font=dict(color="red"))

    st.plotly_chart(fig12, use_container_width=True)

    # Additional visualizations for course requirements
    st.header("📈 Advanced Analytics (Course Module Integration)")

    col1, col2 = st.columns(2)

    with col1:
        # Visualization 11: Time Series Decomposition (Module 5)
        st.subheader("10. Time Series Analysis")

        if selected_commodities:
            ts_data = filtered_df[filtered_df['commodity'] == selected_commodities[0]]
            if not ts_data.empty:
                fig13 = make_subplots(rows=2, cols=1, subplot_titles=('Price Trend', 'Monthly Pattern'))

                # Price trend
                fig13.add_trace(
                    go.Scatter(x=ts_data['date'], y=ts_data['price'], name='Price'),
                    row=1, col=1
                )

                # Monthly aggregation
                monthly_avg = ts_data.groupby('month')['price'].mean()
                fig13.add_trace(
                    go.Bar(x=monthly_avg.index, y=monthly_avg.values, name='Monthly Avg'),
                    row=2, col=1
                )

                fig13.update_layout(height=400, title_text=f"Time Series Analysis - {selected_commodities[0]}")
                st.plotly_chart(fig13, use_container_width=True)

    with col2:
        # Visualization 12: Correlation Matrix (Module 5)
        st.subheader("11. Commodity Price Correlation")

        # Pivot data for correlation
        pivot_df = filtered_df.pivot_table(index='date', columns='commodity', values='price', aggfunc='mean')
        correlation_matrix = pivot_df.corr()

        fig14 = px.imshow(
            correlation_matrix,
            title='Commodity Price Correlation Matrix',
            color_continuous_scale='RdBu_r',
            aspect='auto'
        )
        st.plotly_chart(fig14, use_container_width=True)

    # Course syllabus alignment section
    st.header("🎓 Course Syllabus Alignment")

    alignment_data = {
        'Visualization': [
            'Multi-Commodity Price Trends', 'Regional Price Variations - Choropleth',
            'Monthly Price Change Heatmap', 'Production Distribution - Dot Density',
            'Price Alert Dashboard', 'Price Change Impact - Distortion Map',
            'Current Price Ranking', 'Farm/Retail Price Spread',
            'Food Basket Cost Analysis', 'Substitution Suggestions',
            'Time Series Analysis', 'Correlation Matrix'
        ],
        'Module': ['1,5', '4', '5', '4', '6', '4', '2', '2', '5', '2,5', '5', '5'],
        'Technique': [
            'Line Chart', 'Choropleth Map', 'Heatmap', 'Dot Density Map',
            'Alert System', 'Distortion Map', 'Bar Chart', 'Comparative Bars',
            'Trend Analysis', 'Scatter Plot', 'Time Series', 'Matrix'
        ],
        'Course Objective': [
            '2,3,4', '3,4', '4,5', '3,4', '4,6', '3,4', '1,2', '2,3', '3,4', '1,2', '4,5', '4,5'
        ]
    }

    alignment_df = pd.DataFrame(alignment_data)
    st.dataframe(alignment_df, use_container_width=True)


if __name__ == "__main__":
    main()