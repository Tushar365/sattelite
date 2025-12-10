"""
Satellite Tracker - Streamlit Web Interface
Enhanced version with interactive maps and ground track visualization
"""
import streamlit as st
from datetime import datetime, timedelta
from skyfield.api import load, wgs84, EarthSatellite
import requests
import pandas as pd
import plotly.graph_objects as go
import numpy as np

# Your location
LATITUDE = 25.39
LONGITUDE = 88.00
ELEVATION = 25

# Page config
st.set_page_config(
    page_title="Satellite Tracker",
    page_icon="🛰️",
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
}

@st.cache_data(ttl=3600)
def download_tle(sat_name, norad_id):
    """Download TLE data for a satellite"""
    url = f'https://celestrak.org/NORAD/elements/gp.php?CATNR={norad_id}&FORMAT=tle'
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            lines = response.text.strip().split('\n')
            if len(lines) >= 3:
                return {
                    'name': lines[0].strip(),
                    'line1': lines[1].strip(),
                    'line2': lines[2].strip()
                }
    except Exception as e:
        st.error(f"Error downloading TLE: {e}")
    return None

def get_satellite_position(tle_data):
    """Get current satellite position"""
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
    
    t = ts.now()
    geocentric = satellite.at(t)
    subpoint = wgs84.subpoint(geocentric)
    
    difference = satellite - location
    topocentric = difference.at(t)
    alt, az, distance = topocentric.altaz()
    
    return {
        'time': t.utc_datetime(),
        'lat': subpoint.latitude.degrees,
        'lon': subpoint.longitude.degrees,
        'altitude_km': subpoint.elevation.km,
        'elevation': alt.degrees,
        'azimuth': az.degrees,
        'distance_km': distance.km,
        'visible': alt.degrees > 0
    }

def create_satellite_map(tle_data, sat_name):
    """Create interactive map showing satellite ground track"""
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    
    # Get satellite positions for ground track (past 30 min to future 30 min)
    t0 = ts.now()
    times = [t0.utc_datetime() + timedelta(minutes=i) for i in range(-30, 31, 2)]
    skyfield_times = [ts.utc(t.year, t.month, t.day, t.hour, t.minute, t.second) for t in times]
    
    lats, lons = [], []
    for t in skyfield_times:
        geocentric = satellite.at(t)
        subpoint = wgs84.subpoint(geocentric)
        lats.append(subpoint.latitude.degrees)
        lons.append(subpoint.longitude.degrees)
    
    # Current position
    current_pos = satellite.at(t0)
    current_subpoint = wgs84.subpoint(current_pos)
    current_lat = current_subpoint.latitude.degrees
    current_lon = current_subpoint.longitude.degrees
    
    # Create figure
    fig = go.Figure()
    
    # Add ground track
    fig.add_trace(go.Scattergeo(
        lon=lons,
        lat=lats,
        mode='lines',
        line=dict(width=3, color='cyan'),
        name='Ground Track',
        hovertemplate='Ground Track<extra></extra>'
    ))
    
    # Add current satellite position
    fig.add_trace(go.Scattergeo(
        lon=[current_lon],
        lat=[current_lat],
        mode='markers+text',
        marker=dict(size=18, color='red', symbol='circle', line=dict(width=2, color='white')),
        text=[sat_name],
        textposition='top center',
        textfont=dict(size=12, color='red', family='Arial Black'),
        name='Current Position',
        hovertemplate=f'<b>{sat_name}</b><br>Lat: {current_lat:.2f}°<br>Lon: {current_lon:.2f}°<extra></extra>'
    ))
    
    # Add your location
    fig.add_trace(go.Scattergeo(
        lon=[LONGITUDE],
        lat=[LATITUDE],
        mode='markers+text',
        marker=dict(size=15, color='green', symbol='star', line=dict(width=2, color='white')),
        text=['Chanchal'],
        textposition='bottom center',
        textfont=dict(size=11, color='green', family='Arial Black'),
        name='Your Location',
        hovertemplate=f'<b>Your Location</b><br>Chanchal, Malda<br>Lat: {LATITUDE}°<br>Lon: {LONGITUDE}°<extra></extra>'
    ))
    
    # Add visibility circle (approximate)
    circle_points = 50
    angles = np.linspace(0, 2*np.pi, circle_points)
    radius_deg = 12  # Approximate degrees for visibility circle
    circle_lats = LATITUDE + radius_deg * np.sin(angles)
    circle_lons = LONGITUDE + radius_deg * np.cos(angles) / np.cos(np.radians(LATITUDE))
    
    fig.add_trace(go.Scattergeo(
        lon=circle_lons.tolist(),
        lat=circle_lats.tolist(),
        mode='lines',
        line=dict(width=2, color='lightgreen', dash='dash'),
        name='Visibility Range',
        hovertemplate='Visibility Range (~1000 km)<extra></extra>',
        fill='toself',
        fillcolor='rgba(144, 238, 144, 0.1)'
    ))
    
    # Update layout
    fig.update_geos(
        projection_type="natural earth",
        showland=True,
        landcolor="rgb(250, 250, 250)",
        coastlinecolor="rgb(100, 100, 100)",
        showocean=True,
        oceancolor="rgb(200, 230, 255)",
        showcountries=True,
        countrycolor="rgb(150, 150, 150)",
        showlakes=True,
        lakecolor="rgb(200, 230, 255)",
        center=dict(lat=(current_lat + LATITUDE)/2, lon=(current_lon + LONGITUDE)/2),
    )
    
    fig.update_layout(
        title=dict(
            text=f'🛰️ {sat_name} Ground Track<br><sub>Past 30 min ← <b>Current Position</b> → Future 30 min</sub>',
            x=0.5,
            xanchor='center'
        ),
        height=650,
        showlegend=True,
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01,
            bgcolor="rgba(255, 255, 255, 0.9)",
            bordercolor="gray",
            borderwidth=1
        ),
        margin=dict(l=0, r=0, t=60, b=0)
    )
    
    return fig

def predict_passes(tle_data, hours=24, min_elevation=10):
    """Predict satellite passes"""
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
    
    t0 = ts.now()
    t1 = ts.utc(t0.utc_datetime() + timedelta(hours=hours))
    
    t, events = satellite.find_events(location, t0, t1, altitude_degrees=min_elevation)
    
    passes = []
    current_pass = {}
    
    for ti, event in zip(t, events):
        if event == 0:  # Rise
            current_pass = {'rise': ti}
        elif event == 1:  # Culminate
            if 'rise' in current_pass:
                current_pass['culminate'] = ti
                difference = satellite - location
                topocentric = difference.at(ti)
                alt, az, distance = topocentric.altaz()
                current_pass['max_elevation'] = alt.degrees
                current_pass['azimuth'] = az.degrees
        elif event == 2:  # Set
            if 'rise' in current_pass and 'culminate' in current_pass:
                current_pass['set'] = ti
                passes.append(current_pass)
                current_pass = {}
    
    return passes

def get_direction(azimuth):
    """Convert azimuth to compass direction"""
    directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
                  'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
    index = int((azimuth + 11.25) / 22.5) % 16
    return directions[index]

# Main UI
st.title("🛰️ Satellite Tracker")
st.markdown(f"**📍 Location:** Chanchal, Malda ({LATITUDE}°N, {LONGITUDE}°E)")

# Sidebar
st.sidebar.header("⚙️ Settings")
selected_sat = st.sidebar.selectbox(
    "Select Satellite",
    list(SATELLITES.keys()),
    index=0
)

tab1, tab2, tab3 = st.tabs(["📍 Current Position", "📅 Upcoming Passes", "ℹ️ About"])

# Tab 1: Current Position
with tab1:
    st.header(f"Current Position: {selected_sat}")
    
    if st.button("🔄 Update Position", type="primary"):
        with st.spinner("Downloading satellite data..."):
            tle_data = download_tle(selected_sat, SATELLITES[selected_sat])
            
            if tle_data:
                pos = get_satellite_position(tle_data)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("🛰️ Satellite Position")
                    st.metric("Latitude", f"{pos['lat']:.4f}°")
                    st.metric("Longitude", f"{pos['lon']:.4f}°")
                    st.metric("Altitude", f"{pos['altitude_km']:.1f} km")
                    st.caption(f"⏰ Time (UTC): {pos['time'].strftime('%Y-%m-%d %H:%M:%S')}")
                
                with col2:
                    st.subheader("👁️ View from Your Location")
                    st.metric("Elevation", f"{pos['elevation']:.2f}°")
                    st.metric("Azimuth", f"{pos['azimuth']:.2f}° ({get_direction(pos['azimuth'])})")
                    st.metric("Distance", f"{pos['distance_km']:.1f} km")
                    
                    if pos['visible']:
                        st.success(f"✅ {selected_sat} is VISIBLE from your location!")
                        st.info(f"👀 Look {get_direction(pos['azimuth'])} at {pos['elevation']:.1f}° above horizon")
                    else:
                        st.warning(f"❌ {selected_sat} is below the horizon (not visible)")
                
                # Show enhanced interactive map
                st.subheader("🗺️ Interactive Satellite Map")
                st.caption("Shows satellite ground track (cyan line), current position (red), your location (green star), and visibility range (green circle)")
                fig = create_satellite_map(tle_data, selected_sat)
                st.plotly_chart(fig, use_container_width=True)

# Tab 2: Upcoming Passes
with tab2:
    st.header(f"Upcoming Passes: {selected_sat}")
    
    col1, col2 = st.columns(2)
    with col1:
        hours = st.slider("Predict for next (hours)", 6, 72, 24)
    with col2:
        min_elev = st.slider("Minimum elevation (degrees)", 0, 30, 10)
    
    if st.button("🔮 Predict Passes", type="primary"):
        with st.spinner("Calculating passes..."):
            tle_data = download_tle(selected_sat, SATELLITES[selected_sat])
            
            if tle_data:
                passes = predict_passes(tle_data, hours=hours, min_elevation=min_elev)
                
                if passes:
                    st.success(f"Found {len(passes)} visible passes")
                    
                    # Convert to IST (UTC+5:30)
                    ist_offset = timedelta(hours=5, minutes=30)
                    
                    for i, p in enumerate(passes[:10], 1):
                        rise_utc = p['rise'].utc_datetime()
                        rise_ist = rise_utc + ist_offset
                        culminate_utc = p['culminate'].utc_datetime()
                        set_utc = p['set'].utc_datetime()
                        duration = (set_utc - rise_utc).total_seconds() / 60
                        
                        # Quality rating
                        if p['max_elevation'] > 50:
                            quality = "🌟 EXCELLENT"
                        elif p['max_elevation'] > 30:
                            quality = "✅ GOOD"
                        else:
                            quality = "⚠️ FAIR"
                        
                        with st.expander(f"Pass #{i} - {rise_ist.strftime('%b %d, %H:%M IST')} - {quality}"):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("Rise Time (IST)", rise_ist.strftime('%H:%M:%S'))
                                st.caption(f"UTC: {rise_utc.strftime('%H:%M:%S')}")
                            
                            with col2:
                                st.metric("Max Elevation", f"{p['max_elevation']:.1f}°")
                                st.caption(f"Direction: {get_direction(p['azimuth'])}")
                            
                            with col3:
                                st.metric("Duration", f"{duration:.1f} min")
                                st.caption(f"Set: {(rise_ist + timedelta(minutes=duration)).strftime('%H:%M:%S')} IST")
                else:
                    st.info("No passes found in the specified time range. Try increasing the time range or lowering minimum elevation.")

# Tab 3: About
with tab3:
    st.header("About This App")
    
    st.markdown("""
    ### 🛰️ Satellite Tracker
    
    This web interface allows you to track satellites in real-time and predict when they'll be visible from your location.
    
    **Features:**
    - 📍 Real-time satellite position tracking
    - 🗺️ Interactive map with ground track visualization
    - 📅 Pass predictions for next 72 hours
    - 🌍 Configured for Chanchal, Malda, West Bengal
    
    **Available Satellites:**
    - Space Stations: ISS
    - Weather Satellites: NOAA-15/18/19, METEOR-M2/M2-2, FENGYUN-3C/3D/3E
    - Amateur Radio: AO-7, AO-85, CO-66
    
    **How to Use:**
    1. Select a satellite from the sidebar
    2. Click "Update Position" to see current location and ground track
    3. Switch to "Upcoming Passes" tab to see when it's visible
    4. Higher elevation = better visibility!
    
    **Understanding the Map:**
    - 🔴 Red marker = Satellite current position
    - ⭐ Green star = Your location (Chanchal, Malda)
    - 🔵 Cyan line = Satellite ground track (past 30 min to future 30 min)
    - 🟢 Green circle = Approximate visibility range (~1000 km)
    
    **Understanding Passes:**
    - 🌟 **EXCELLENT** (>50°): Very bright, easy to see
    - ✅ **GOOD** (30-50°): Clearly visible
    - ⚠️ **FAIR** (10-30°): Lower in sky, harder to spot
    
    ---
    
    **Data Source:** [Celestrak](https://celestrak.org/)  
    **Location:** Chanchal, Malda, West Bengal (25.39°N, 88.00°E)
    """)
    
    st.info("💡 **Tip:** For best results, track satellites during their predicted passes. Use the ISS for easy visual sighting!")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### 📚 Quick Links")
st.sidebar.markdown("- [SatNOGS Network](https://network.satnogs.org/)")
st.sidebar.markdown("- [Celestrak](https://celestrak.org/)")
st.sidebar.markdown("- [Heavens Above](https://www.heavens-above.com/)")

st.sidebar.markdown("---")
st.sidebar.caption("🛰️ Satellite Tracker v2.0")
st.sidebar.caption("📍 Chanchal, Malda")
st.sidebar.caption("Enhanced with Interactive Maps")
