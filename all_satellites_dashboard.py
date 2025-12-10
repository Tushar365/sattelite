"""
All Satellites Dashboard - Real-time Pass Tracker
Shows current and upcoming passes for ALL satellites
"""
import streamlit as st
from datetime import datetime, timedelta, timezone
from skyfield.api import load, wgs84, EarthSatellite
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# Your location
LATITUDE = 25.39
LONGITUDE = 88.00
ELEVATION = 25

# Page config
st.set_page_config(
    page_title="All Satellites Dashboard",
    page_icon="🌍",
    layout="wide"
)

# Extended satellite catalog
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

@st.cache_data(ttl=600)  # Cache for 10 minutes
def download_all_tles():
    """Download TLE data for all satellites"""
    tle_data = {}
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    total = len(SATELLITES)
    for i, (sat_name, norad_id) in enumerate(SATELLITES.items()):
        status_text.text(f"Downloading {sat_name}... ({i+1}/{total})")
        url = f'https://celestrak.org/NORAD/elements/gp.php?CATNR={norad_id}&FORMAT=tle'
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                lines = response.text.strip().split('\n')
                if len(lines) >= 3:
                    tle_data[sat_name] = {
                        'name': lines[0].strip(),
                        'line1': lines[1].strip(),
                        'line2': lines[2].strip()
                    }
        except:
            pass
        progress_bar.progress((i + 1) / total)
    
    status_text.empty()
    progress_bar.empty()
    return tle_data

def get_current_status(tle_data, sat_name):
    """Get current satellite status"""
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
    
    t = ts.now()
    difference = satellite - location
    topocentric = difference.at(t)
    alt, az, distance = topocentric.altaz()
    
    return {
        'elevation': alt.degrees,
        'azimuth': az.degrees,
        'distance_km': distance.km,
        'visible': alt.degrees > 0
    }

def get_next_pass(tle_data, sat_name, hours=24):
    """Get next pass for a satellite"""
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
    
    t0 = ts.now()
    t1 = ts.utc(t0.utc_datetime() + timedelta(hours=hours))
    
    t, events = satellite.find_events(location, t0, t1, altitude_degrees=10)
    
    if len(events) == 0:
        return None
    
    # Find first complete pass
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
        elif event == 2:  # Set
            if 'rise' in current_pass and 'culminate' in current_pass:
                current_pass['set'] = ti
                return current_pass
    
    return None

def get_direction(azimuth):
    """Convert azimuth to compass direction"""
    directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
                  'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
    index = int((azimuth + 11.25) / 22.5) % 16
    return directions[index]

# Main UI
st.title("🌍 All Satellites Dashboard")
st.markdown(f"**📍 Location:** Chanchal, Malda ({LATITUDE}°N, {LONGITUDE}°E)")
st.markdown("**⏰ Real-time tracking of all satellites**")

# Refresh button
col1, col2, col3 = st.columns([1, 1, 4])
with col1:
    if st.button("🔄 Refresh All", type="primary"):
        st.cache_data.clear()
        st.rerun()

with col2:
    auto_refresh = st.checkbox("Auto-refresh (30s)", value=False)

if auto_refresh:
    import time
    time.sleep(30)
    st.rerun()

st.markdown("---")

# Download all TLEs
with st.spinner("Downloading satellite data..."):
    all_tles = download_all_tles()

if not all_tles:
    st.error("Failed to download satellite data. Please check your internet connection.")
    st.stop()

st.success(f"✅ Loaded {len(all_tles)} satellites")

# Create tabs
tab1, tab2, tab3 = st.tabs(["🔴 Currently Visible", "📅 All Upcoming Passes", "📊 Status Overview"])

# Tab 1: Currently Visible
with tab1:
    st.header("🔴 Satellites Currently Visible")
    
    visible_sats = []
    for sat_name, tle_data in all_tles.items():
        status = get_current_status(tle_data, sat_name)
        if status['visible']:
            visible_sats.append({
                'Satellite': sat_name,
                'Elevation': f"{status['elevation']:.1f}°",
                'Direction': f"{get_direction(status['azimuth'])} ({status['azimuth']:.0f}°)",
                'Distance': f"{status['distance_km']:.0f} km",
                'Elevation_val': status['elevation']
            })
    
    if visible_sats:
        st.success(f"🎉 {len(visible_sats)} satellite(s) currently visible!")
        
        # Sort by elevation (highest first)
        visible_sats.sort(key=lambda x: x['Elevation_val'], reverse=True)
        
        for sat in visible_sats:
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 1, 2, 1])
                with col1:
                    st.markdown(f"### 🛰️ **{sat['Satellite']}**")
                with col2:
                    st.metric("Elevation", sat['Elevation'])
                with col3:
                    st.metric("Direction", sat['Direction'])
                with col4:
                    st.metric("Distance", sat['Distance'])
                
                st.info(f"👀 **Look {sat['Direction'].split('(')[0].strip()} at {sat['Elevation']} above the horizon!**")
                st.markdown("---")
    else:
        st.warning("❌ No satellites currently visible from your location")
        st.info("Check the 'All Upcoming Passes' tab to see when satellites will be visible")

# Tab 2: All Upcoming Passes
with tab2:
    st.header("📅 All Upcoming Passes (Next 24 Hours)")
    
    hours_ahead = st.slider("Look ahead (hours)", 6, 48, 24, key="hours_slider")
    
    all_passes = []
    ist_offset = timedelta(hours=5, minutes=30)
    
    with st.spinner("Calculating all passes..."):
        for sat_name, tle_data in all_tles.items():
            next_pass = get_next_pass(tle_data, sat_name, hours=hours_ahead)
            if next_pass:
                rise_utc = next_pass['rise'].utc_datetime()
                rise_ist = rise_utc + ist_offset
                time_until = rise_utc.replace(tzinfo=timezone.utc) - datetime.now(timezone.utc)
                minutes_until = time_until.total_seconds() / 60
                
                # Quality
                if next_pass['max_elevation'] > 50:
                    quality = "🌟 EXCELLENT"
                    quality_score = 3
                elif next_pass['max_elevation'] > 30:
                    quality = "✅ GOOD"
                    quality_score = 2
                else:
                    quality = "⚠️ FAIR"
                    quality_score = 1
                
                all_passes.append({
                    'Satellite': sat_name,
                    'Rise Time (IST)': rise_ist.strftime('%b %d, %H:%M:%S'),
                    'Max Elevation': f"{next_pass['max_elevation']:.1f}°",
                    'Quality': quality,
                    'Minutes Until': int(minutes_until),
                    'Quality_Score': quality_score,
                    'Rise_Time': rise_utc
                })
    
    if all_passes:
        # Sort by time
        all_passes.sort(key=lambda x: x['Rise_Time'])
        
        st.success(f"Found {len(all_passes)} upcoming passes")
        
        # Filter options
        col1, col2 = st.columns(2)
        with col1:
            quality_filter = st.multiselect(
                "Filter by Quality",
                ["🌟 EXCELLENT", "✅ GOOD", "⚠️ FAIR"],
                default=["🌟 EXCELLENT", "✅ GOOD", "⚠️ FAIR"]
            )
        
        with col2:
            show_next = st.number_input("Show next N passes", 1, len(all_passes), min(20, len(all_passes)))
        
        # Filter and display
        filtered_passes = [p for p in all_passes if p['Quality'] in quality_filter][:show_next]
        
        for i, p in enumerate(filtered_passes, 1):
            minutes = p['Minutes Until']
            
            # Highlight imminent passes
            if minutes < 10:
                st.error(f"🚨 **HAPPENING NOW!** Pass #{i}")
            elif minutes < 30:
                st.warning(f"⚡ **SOON!** Pass #{i}")
            else:
                st.info(f"Pass #{i}")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown(f"**🛰️ {p['Satellite']}**")
            with col2:
                st.markdown(f"**⏰ {p['Rise Time (IST)']}**")
            with col3:
                st.markdown(f"**📐 {p['Max Elevation']}**")
            with col4:
                st.markdown(f"**{p['Quality']}**")
            
            if minutes < 60:
                st.caption(f"⏱️ In {minutes} minutes")
            else:
                hours = minutes // 60
                mins = minutes % 60
                st.caption(f"⏱️ In {int(hours)}h {int(mins)}m")
            
            st.markdown("---")
    else:
        st.info("No passes found in the specified time range")

# Tab 3: Status Overview
with tab3:
    st.header("📊 Satellite Status Overview")
    
    # Create status table
    status_data = []
    for sat_name, tle_data in all_tles.items():
        status = get_current_status(tle_data, sat_name)
        next_pass = get_next_pass(tle_data, sat_name, hours=48)
        
        if next_pass:
            rise_utc = next_pass['rise'].utc_datetime()
            time_until = rise_utc.replace(tzinfo=timezone.utc) - datetime.now(timezone.utc)
            minutes_until = int(time_until.total_seconds() / 60)
            next_pass_str = f"In {minutes_until}m" if minutes_until < 60 else f"In {minutes_until//60}h {minutes_until%60}m"
            max_elev = f"{next_pass['max_elevation']:.1f}°"
        else:
            next_pass_str = "None (48h)"
            max_elev = "N/A"
        
        status_data.append({
            'Satellite': sat_name,
            'Status': '🟢 VISIBLE' if status['visible'] else '🔴 Below Horizon',
            'Current Elevation': f"{status['elevation']:.1f}°",
            'Next Pass': next_pass_str,
            'Next Pass Max Elev': max_elev
        })
    
    df = pd.DataFrame(status_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Statistics
    st.subheader("📈 Statistics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        visible_count = len([s for s in status_data if 'VISIBLE' in s['Status']])
        st.metric("Currently Visible", visible_count)
    
    with col2:
        passes_24h = len([p for p in all_passes if p['Minutes Until'] < 1440])
        st.metric("Passes (Next 24h)", passes_24h)
    
    with col3:
        excellent_passes = len([p for p in all_passes if p['Quality'] == "🌟 EXCELLENT"])
        st.metric("Excellent Passes", excellent_passes)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Settings")
st.sidebar.markdown(f"**Location:** {LATITUDE}°N, {LONGITUDE}°E")
st.sidebar.markdown(f"**Total Satellites:** {len(SATELLITES)}")
st.sidebar.markdown(f"**Last Update:** {datetime.now().strftime('%H:%M:%S')}")

st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 Tips")
st.sidebar.info("""
- 🔴 Red = Currently visible - GO OUTSIDE!
- ⚡ Yellow = Passing soon (< 30 min)
- 🌟 Excellent passes are best for viewing/reception
- Enable auto-refresh for live updates
""")

st.sidebar.markdown("---")
st.sidebar.caption("🌍 All Satellites Dashboard v1.0")
