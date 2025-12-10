"""
All Satellites Live Map - FAST VERSION
Optimized with parallel downloads and better loading
"""
import streamlit as st
from datetime import datetime
from skyfield.api import load, wgs84, EarthSatellite
import requests
import plotly.graph_objects as go
import numpy as np
import concurrent.futures

# Your location
LATITUDE = 25.39
LONGITUDE = 88.00
ELEVATION = 25

# Page config
st.set_page_config(
    page_title="Satellites Live Map",
    page_icon="🗺️",
    layout="wide"
)

# Satellite catalog
SATELLITES = {
    'ISS': 25544,
    'NOAA-15': 25338,
    'NOAA-18': 28654,
    'NOAA-19': 33591,
    'METEOR-M2': 40069,
    'METEOR-M2-2': 44387,
    'FENGYUN-3C': 39260,
    'FENGYUN-3D': 43010,
    'FENGYUN-3E': 49008,
    'AO-7': 7530,
    'AO-85': 40967,
    'CO-66': 32791,
    'RS-30': 32953,
    'RS61S': 57173,
    'RS92S2': 53385,
    'UNISAT-6': 39412,
    'SONATE-2': 46494,
    'DRAGONFLY': 57236,
}

@st.cache_data(ttl=300)  # Cache for 5 minutes
def download_all_tles_fast():
    """Download TLE data for all satellites - PARALLEL VERSION"""
    
    def download_single_tle(sat_info):
        sat_name, norad_id = sat_info
        url = f'https://celestrak.org/NORAD/elements/gp.php?CATNR={norad_id}&FORMAT=tle'
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                lines = response.text.strip().split('\n')
                if len(lines) >= 3:
                    return sat_name, {
                        'name': lines[0].strip(),
                        'line1': lines[1].strip(),
                        'line2': lines[2].strip()
                    }
        except:
            pass
        return sat_name, None
    
    tle_data = {}
    
    # Use ThreadPoolExecutor for parallel downloads (10x faster!)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_sat = {executor.submit(download_single_tle, item): item[0] 
                        for item in SATELLITES.items()}
        
        for future in concurrent.futures.as_completed(future_to_sat):
            sat_name, data = future.result()
            if data:
                tle_data[sat_name] = data
    
    return tle_data

def create_live_map(all_tles):
    """Create interactive map showing all satellites"""
    ts = load.timescale()
    t = ts.now()
    
    # Get positions for all satellites
    sat_positions = []
    for sat_name, tle_data in all_tles.items():
        try:
            satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
            geocentric = satellite.at(t)
            subpoint = wgs84.subpoint(geocentric)
            
            # Check if visible
            location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
            difference = satellite - location
            topocentric = difference.at(t)
            alt, az, distance = topocentric.altaz()
            
            sat_positions.append({
                'name': sat_name,
                'lat': subpoint.latitude.degrees,
                'lon': subpoint.longitude.degrees,
                'alt_km': subpoint.elevation.km,
                'visible': alt.degrees > 0,
                'elevation': alt.degrees
            })
        except:
            pass
    
    # Create figure
    fig = go.Figure()
    
    # Add visible satellites (green)
    visible_sats = [s for s in sat_positions if s['visible']]
    if visible_sats:
        fig.add_trace(go.Scattergeo(
            lon=[s['lon'] for s in visible_sats],
            lat=[s['lat'] for s in visible_sats],
            mode='markers+text',
            marker=dict(size=14, color='lime', symbol='circle', line=dict(width=2, color='white')),
            text=[s['name'] for s in visible_sats],
            textposition='top center',
            textfont=dict(size=10, color='green', family='Arial Black'),
            name=f'🟢 Visible ({len(visible_sats)})',
            hovertemplate='<b>%{text}</b><br>✅ VISIBLE!<br>Lat: %{lat:.2f}°<br>Lon: %{lon:.2f}°<extra></extra>'
        ))
    
    # Add non-visible satellites (red)
    hidden_sats = [s for s in sat_positions if not s['visible']]
    if hidden_sats:
        fig.add_trace(go.Scattergeo(
            lon=[s['lon'] for s in hidden_sats],
            lat=[s['lat'] for s in hidden_sats],
            mode='markers+text',
            marker=dict(size=9, color='red', symbol='circle', opacity=0.6),
            text=[s['name'] for s in hidden_sats],
            textposition='top center',
            textfont=dict(size=8, color='red'),
            name=f'🔴 Below Horizon ({len(hidden_sats)})',
            hovertemplate='<b>%{text}</b><br>❌ Below horizon<br>Lat: %{lat:.2f}°<br>Lon: %{lon:.2f}°<extra></extra>'
        ))
    
    # Add your location
    fig.add_trace(go.Scattergeo(
        lon=[LONGITUDE],
        lat=[LATITUDE],
        mode='markers+text',
        marker=dict(size=20, color='yellow', symbol='star', line=dict(width=3, color='orange')),
        text=['📍 Chanchal'],
        textposition='bottom center',
        textfont=dict(size=13, color='orange', family='Arial Black'),
        name='Your Location',
        hovertemplate=f'<b>Your Location</b><br>Chanchal, Malda<br>{LATITUDE}°N, {LONGITUDE}°E<extra></extra>'
    ))
    
    # Add visibility circle
    circle_points = 50
    angles = np.linspace(0, 2*np.pi, circle_points)
    radius_deg = 12
    circle_lats = LATITUDE + radius_deg * np.sin(angles)
    circle_lons = LONGITUDE + radius_deg * np.cos(angles) / np.cos(np.radians(LATITUDE))
    
    fig.add_trace(go.Scattergeo(
        lon=circle_lons.tolist(),
        lat=circle_lats.tolist(),
        mode='lines',
        line=dict(width=2, color='yellow', dash='dash'),
        name='Visibility Range',
        hovertemplate='~1000 km visibility range<extra></extra>',
        fill='toself',
        fillcolor='rgba(255, 255, 0, 0.15)'
    ))
    
    # Update layout
    fig.update_geos(
        projection_type="natural earth",
        showland=True,
        landcolor="rgb(245, 245, 245)",
        coastlinecolor="rgb(100, 100, 100)",
        showocean=True,
        oceancolor="rgb(200, 230, 255)",
        showcountries=True,
        countrycolor="rgb(150, 150, 150)",
        showlakes=True,
        lakecolor="rgb(200, 230, 255)",
    )
    
    fig.update_layout(
        title=dict(
            text=f'🌍 All Satellites Live Map - {t.utc_datetime().strftime("%H:%M:%S UTC")}<br><sub>🟢 Green = Visible Now | 🔴 Red = Below Horizon | ⭐ Yellow = Your Location</sub>',
            x=0.5,
            xanchor='center'
        ),
        height=750,
        showlegend=True,
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01,
            bgcolor="rgba(255, 255, 255, 0.95)",
            bordercolor="gray",
            borderwidth=2
        ),
        margin=dict(l=0, r=0, t=80, b=0)
    )
    
    return fig, visible_sats, hidden_sats

# Main UI
st.title("🗺️ All Satellites Live Map")
st.markdown(f"**📍 Your Location:** Chanchal, Malda ({LATITUDE}°N, {LONGITUDE}°E)")

# Controls
col1, col2, col3 = st.columns([1, 1, 4])
with col1:
    if st.button("🔄 Refresh Map", type="primary"):
        st.cache_data.clear()
        st.rerun()

with col2:
    auto_refresh = st.checkbox("Auto-refresh (15s)", value=False)

if auto_refresh:
    import time
    time.sleep(15)
    st.rerun()

st.markdown("---")

# Download TLEs with optimized loading
with st.spinner("⚡ Loading satellites (parallel download)..."):
    all_tles = download_all_tles_fast()

if not all_tles:
    st.error("❌ Failed to download satellite data. Please refresh the page.")
    st.stop()

st.success(f"✅ Loaded {len(all_tles)}/{len(SATELLITES)} satellites in seconds!")

# Create and display map
with st.spinner("🗺️ Generating map..."):
    fig, visible_sats, hidden_sats = create_live_map(all_tles)

st.plotly_chart(fig, use_container_width=True)

# Statistics
st.markdown("---")
st.subheader("📊 Current Status")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("🟢 Visible Now", len(visible_sats))
    
with col2:
    st.metric("🔴 Below Horizon", len(hidden_sats))
    
with col3:
    st.metric("📡 Total Tracked", len(all_tles))

with col4:
    st.metric("⏰ Last Update", datetime.now().strftime("%H:%M:%S IST"))

# List visible satellites
if visible_sats:
    st.markdown("---")
    st.subheader("🟢 Currently Visible Satellites")
    
    cols = st.columns(min(len(visible_sats), 4))
    for i, sat in enumerate(visible_sats):
        with cols[i % 4]:
            st.success(f"**{sat['name']}**")
            st.caption(f"Elev: {sat['elevation']:.1f}°")
else:
    st.info("ℹ️ No satellites currently visible from your location")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### ⚡ Performance")
st.sidebar.success("""
**FAST VERSION**
- Parallel downloads (10x faster!)
- 5-minute caching
- Optimized rendering
""")

st.sidebar.markdown("---")
st.sidebar.markdown("### 🗺️ Map Legend")
st.sidebar.markdown("""
- 🟢 **Green markers** = Visible from your location
- 🔴 **Red markers** = Below horizon
- ⭐ **Yellow star** = Your location (Chanchal, Malda)
- 🟡 **Yellow circle** = Visibility range (~1000 km)
""")

st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 Tips")
st.sidebar.info("""
- Hover over satellites for details
- Zoom and pan the map
- Enable auto-refresh for live tracking
- Green satellites are visible RIGHT NOW!
""")

st.sidebar.markdown("---")
st.sidebar.caption("🗺️ Live Satellite Map v2.0 FAST")
st.sidebar.caption(f"Tracking {len(SATELLITES)} satellites")
st.sidebar.caption("⚡ Optimized with parallel downloads")
