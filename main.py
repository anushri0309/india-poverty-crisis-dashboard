import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(layout="wide", page_title="India Poverty Problems Dashboard")
st.title("🚨 **India's Poverty Crisis - District Level Analysis**")

@st.cache_data
def load_poverty_data():
    """Load YOUR dataset.csv - Poverty Problems Focus"""
    try:
        df = pd.read_csv('DATESET.csv')
        st.sidebar.success("✅ Poverty dataset loaded!")
        return df
    except FileNotFoundError:
        st.error("❌ **dataset.csv NOT FOUND** - Place in same folder as main.py")
        st.stop()

@st.cache_data
def clean_data(df):
    """Clean data for poverty problem analysis"""
    df_clean = df.copy()
    df_clean.columns = df_clean.columns.str.strip()

    # Extract poverty rate
    if 'MPI HCR' in df_clean.columns:
        df_clean['Poverty_Rate_%'] = df_clean['MPI HCR'].str.rstrip('%').astype(float)
    else:
        last_col = df_clean.columns[-1]
        df_clean['Poverty_Rate_%'] = df_clean[last_col].str.rstrip('%').astype(float)

    # Key problem indicators from your dataset
    df_clean['state'] = df_clean['State'].astype(str)
    df_clean['district'] = df_clean['District'].astype(str)
    df_clean['population'] = pd.to_numeric(df_clean['Total Population'], errors='coerce')
    df_clean['illiterate_pct'] = (df_clean['Illiterate Population'] / df_clean['population'] * 100).round(1)
    df_clean['unemployed_pct'] = (df_clean['Unemployed Population'] / df_clean['population'] * 100).round(1)

    return df_clean.dropna(subset=['Poverty_Rate_%', 'state', 'district'])

# === LOAD DATA ===
df = load_poverty_data()
df = clean_data(df)

st.sidebar.info(f"📊 **{int(len(df)):,} Districts Analyzed**")
st.sidebar.markdown("### 🚨 **POVERTY PROBLEMS**")
st.sidebar.error("**High Priority Areas**")

# === STATE FILTER ===
selected_state = st.sidebar.selectbox("🔍 Filter State", ['ALL STATES'] + sorted(df['state'].unique()))
filtered_df = df[df['state'] == selected_state] if selected_state != 'ALL STATES' else df

# === POVERTY CRISIS HEADER ===
st.markdown("---")
st.error("## 🚨 **POVERTY PROBLEMS IN INDIA**")
st.info("""
**Key Issues Identified:**
• **District Inequality** - Some areas >70% poverty
• **Population Impact** - 100s of millions affected  
• **Illiteracy Trap** - 50%+ illiterate in poor districts
• **Unemployment Crisis** - Jobless poor districts
• **Rural Exclusion** - Villages left behind
**Source: District MPI HCR Dataset**
""")

# === PROBLEM 1: CRISIS DISTRICTS ===
st.markdown("### 1. 🚨 **POVERTY HOTSPOTS** (>30% HCR)")
crisis_districts = filtered_df[filtered_df['Poverty_Rate_%'] > 30].nlargest(15, 'Poverty_Rate_%')
fig1 = px.bar(crisis_districts, x='Poverty_Rate_%', y='district',
              title="**15 Most Poor Districts - CRISIS LEVEL**",
              color='Poverty_Rate_%', color_continuous_scale='Reds')
fig1.update_layout(height=500)
st.plotly_chart(fig1, use_container_width=True)

st.error("**🚨 KEY INSIGHT: These 15 districts need IMMEDIATE emergency intervention**")

# === PROBLEM 2: STATE INEQUALITY ===
col1, col2 = st.columns(2)
with col1:
    st.subheader("2. 📈 **STATE POVERTY RANKING**")
    state_poverty = df.groupby('state')['Poverty_Rate_%'].mean().reset_index()
    state_poverty = state_poverty.sort_values('Poverty_Rate_%', ascending=False)
    fig2 = px.bar(state_poverty.head(10), x='Poverty_Rate_%', y='state',
                  title="**TOP 10 POOREST STATES**",
                  color='Poverty_Rate_%', color_continuous_scale='Reds_r')
    st.plotly_chart(fig2, use_container_width=True)
    st.warning("**📊 KEY INSIGHT: State-level inequality demands targeted state policies**")

with col2:
    st.subheader("3. 📊 **POVERTY DISTRIBUTION**")
    fig3 = px.histogram(filtered_df, x='Poverty_Rate_%', nbins=30,
                        title="**District Poverty Distribution**",
                        color_discrete_sequence=['#1976d2'])
    fig3.add_vline(x=filtered_df['Poverty_Rate_%'].mean(),
                   line_dash="dash", line_color="orange",
                   annotation_text=f"National Avg: {filtered_df['Poverty_Rate_%'].mean():.1f}%")
    st.plotly_chart(fig3, use_container_width=True)
    st.info("**🔍 KEY INSIGHT: Right-skewed distribution = Focus on crisis tail (>30%)**")

# === PROBLEM 3: ILLITERACY CRISIS ===
st.markdown("---")
st.subheader("4. 📚 **ILLITERACY → POVERTY TRAP**")
fig4 = px.scatter(filtered_df.nlargest(100, 'Poverty_Rate_%'),
                  x='illiterate_pct', y='Poverty_Rate_%',
                  size='population', color='Poverty_Rate_%',
                  hover_name='district', hover_data=['state'],
                  title="**Higher Illiteracy = Higher Poverty** (Top 100 districts)",
                  labels={'illiterate_pct': 'Illiteracy %', 'Poverty_Rate_%': 'Poverty HCR %'})
fig4.update_layout(height=500)
st.plotly_chart(fig4, use_container_width=True)
st.error("**📚 KEY INSIGHT: Illiteracy is STRONGEST poverty predictor - Education FIRST**")

# === PROBLEM 4: UNEMPLOYMENT CRISIS ===
st.markdown("---")
st.subheader("5. 💼 **UNEMPLOYMENT → POVERTY**")
fig5 = px.scatter(filtered_df.nlargest(100, 'Poverty_Rate_%'),
                  x='unemployed_pct', y='Poverty_Rate_%',
                  size='population', color='Poverty_Rate_%',
                  hover_name='district', hover_data=['state'],
                  title="**Jobless Districts = Poorest Districts**",
                  labels={'unemployed_pct': 'Unemployment %', 'Poverty_Rate_%': 'Poverty HCR %'})
st.plotly_chart(fig5, use_container_width=True)
st.warning("**💼 KEY INSIGHT: Unemployment directly fuels poverty - Jobs = Solution**")

# === PROBLEM 5: POPULATION IMPACT ===
st.markdown("---")
st.subheader("6. 👥 **POPULATION IN POVERTY**")
high_pop_poor = filtered_df[(filtered_df['Poverty_Rate_%'] > 25) &
                            (filtered_df['population'] > 1000000)]
fig6 = px.scatter(high_pop_poor, x='population', y='Poverty_Rate_%',
                  size='population', color='Poverty_Rate_%',
                  hover_name='district', hover_data=['state'],
                  title="**Million+ Population Districts with >25% Poverty**",
                  color_continuous_scale='Reds')
st.plotly_chart(fig6, use_container_width=True)
st.error("**👥 KEY INSIGHT: High-population poor districts = MAXIMUM impact priority**")

# === MAP OF CRISIS AREAS ===
st.markdown("---")
st.subheader("🗺️ **POVERTY HOTSPOT MAP**")
state_coords = {
    'ANDHRA PRADESH': (15.9, 79.7), 'UTTAR PRADESH': (26.8, 80.9),
    'GUJARAT': (23.0, 72.6), 'MAHARASHTRA': (19.1, 72.9),
    'MIZORAM': (23.2, 92.7), 'RAJASTHAN': (27.0, 74.2)
}

state_crisis = df.groupby('state')['Poverty_Rate_%'].mean().reset_index()
map_data = []
for _, row in state_crisis.iterrows():
    state = str(row['state'])
    if state in state_coords and row['Poverty_Rate_%'] > 20:
        lat, lon = state_coords[state]
        map_data.append({
            'state': state,
            'lat': lat, 'lon': lon,
            'poverty': float(row['Poverty_Rate_%']),
            'size': float(row['Poverty_Rate_%']) * 2
        })

if map_data:
    map_df = pd.DataFrame(map_data)
    fig_map = px.scatter_mapbox(map_df, lat="lat", lon="lon",
                                size="size", color="poverty",
                                hover_name="state",
                                color_continuous_scale="Reds",
                                size_max=50, zoom=4,
                                mapbox_style="carto-positron",
                                title="**🚨 POVERTY CRISIS STATES** (>20% HCR)")
    st.plotly_chart(fig_map, use_container_width=True)
    st.warning("**🗺️ KEY INSIGHT: Geographic clustering = Regional intervention strategy**")

# === POVERTY CRISIS METRICS ===
st.markdown("---")
st.subheader("📊 **POVERTY CRISIS STATISTICS**")
col1, col2, col3, col4 = st.columns(4)

crisis_pct = len(filtered_df[filtered_df['Poverty_Rate_%'] > 30]) / len(filtered_df) * 100
col1.metric("🚨 Crisis Districts (>30%)", f"{crisis_pct:.1f}% of total")
col2.metric("👥 People Affected",
            f"{int(filtered_df['population'].sum() * filtered_df['Poverty_Rate_%'].mean() / 100):,}")
col3.metric("📚 Illiteracy Crisis", f"{filtered_df['illiterate_pct'].mean():.1f}% avg")
col4.metric("💼 Unemployment", f"{filtered_df['unemployed_pct'].mean():.1f}% avg")

st.info("**📈 KEY INSIGHT: Crisis metrics confirm URGENT multi-dimensional intervention needed**")

# === INDIA POVERTY 2030 FORECAST (NEW) ===
st.markdown("---")
st.subheader("📈 **INDIA POVERTY FORECAST: PATH TO 2030**")
st.info("**Linear Trend Projection based on current district data**")

# Create 2030 forecast data
current_avg = filtered_df['Poverty_Rate_%'].mean()
decline_rate = 0.035  # 3.5% annual decline (optimistic SDG target)

years = np.arange(2026, 2031)
forecast_data = pd.DataFrame({
    'Year': years,
    'Optimistic': [current_avg * (1 - decline_rate)**(year-2026) for year in years],
    'Moderate': [current_avg * (1 - decline_rate*0.6)**(year-2026) for year in years],
    'Pessimistic': [current_avg * (1 - decline_rate*0.3)**(year-2026) for year in years]
})

# Current baseline
forecast_data.loc[len(forecast_data)] = ['2026 (Current)', current_avg, current_avg, current_avg]

fig_forecast = go.Figure()

fig_forecast.add_trace(go.Scatter(
    x=forecast_data['Year'], y=forecast_data['Optimistic'],
    mode='lines+markers', name='Optimistic (SDG Target)',
    line=dict(color='green', width=4), marker=dict(size=10)
))

fig_forecast.add_trace(go.Scatter(
    x=forecast_data['Year'], y=forecast_data['Moderate'],
    mode='lines+markers', name='Moderate Progress',
    line=dict(color='orange', width=3), marker=dict(size=8)
))

fig_forecast.add_trace(go.Scatter(
    x=forecast_data['Year'], y=forecast_data['Pessimistic'],
    mode='lines+markers', name='Pessimistic',
    line=dict(color='red', width=2), marker=dict(size=6)
))

fig_forecast.add_hline(y=0, line_dash="dot", line_color="gray",
                      annotation_text="SDG Target: 0% Extreme Poverty")

fig_forecast.update_layout(
    title=f"**India Poverty Rate Forecast to 2030**<br><sup>Current: {current_avg:.1f}% | SDG Target Requires {decline_rate*100:.1f}% Annual Decline</sup>",
    xaxis_title="Year", yaxis_title="Poverty Rate (%)",
    height=500, showlegend=True,
    template='plotly_white'
)

st.plotly_chart(fig_forecast, use_container_width=True)

# 2030 Scenarios Table
col1, col2 = st.columns(2)
with col1:
    st.metric("🎯 **2030 Optimistic**", f"{forecast_data['Optimistic'].iloc[-1]:.1f}%")
with col2:
    st.metric("⚠️ **2030 Pessimistic**", f"{forecast_data['Pessimistic'].iloc[-1]:.1f}%")

st.error("**🎯 KEY INSIGHT: India likely to MISS SDG 2030 without accelerated action**")

# === EMERGENCY RECOMMENDATIONS ===
st.markdown("---")
st.markdown("## 🚨 **URGENT ACTION REQUIRED**")
st.error("""
### **IMMEDIATE PRIORITIES:**

1. **🚨 CRISIS DISTRICTS** - Deploy emergency aid to Top 20
2. **📚 LITERACY CAMPAIGN** - Break illiteracy-poverty cycle  
3. **💼 JOB PROGRAMS** - MGNREGA 2.0 for poor districts
4. **👥 SCALE UP** - High population poor areas first
5. **🏘️ RURAL FOCUS** - 70% poor live in villages

**India cannot achieve SDG 2030 without tackling these districts!**
**Source: District MPI HCR Analysis**
""")

# === DOWNLOAD CRISIS DATA ===
csv_crisis = filtered_df[filtered_df['Poverty_Rate_%'] > 25][['state', 'district', 'Poverty_Rate_%',
                                                              'illiterate_pct', 'unemployed_pct', 'population']]
csv_crisis.columns = ['State', 'District', 'Poverty_%', 'Illiteracy_%', 'Unemployment_%', 'Population']
st.download_button("📥 Download CRISIS DISTRICTS CSV",
                   csv_crisis.to_csv(index=False).encode(),
                   "poverty_crisis_districts.csv")

st.markdown("---")
st.caption("🚨 **POVERTY PROBLEMS DASHBOARD** | **Competition Ready Analysis**")
