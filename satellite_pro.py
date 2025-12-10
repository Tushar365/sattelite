"""
Satellite Tracker Pro - Advanced Satellite Tracking Dashboard
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta, timezone
from utils import (
    SATELLITES, download_tle_parallel, get_satellite_position, 
    predict_passes, get_direction, get_orbital_path
)

# Page config
st.set_page_config(
    page_title="Satellite Tracker Pro",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 5px;
        color: #555;
        font-weight: 600;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background-color: #e6f3ff;
        color: #0066cc;
    }
</style>
""", unsafe_allow_html=True)

# Application State
if 'tle_data' not in st.session_state:
    st.session_state.tle_data = {}

# Sidebar Settings
st.sidebar.title("🛰️ Satellite Pro")

with st.sidebar.expander("📍 Location Settings", expanded=True):
    # Defaults: Chanchal, Malda
    lat = st.number_input("Latitude", value=25.39, format="%.4f")
    lon = st.number_input("Longitude", value=88.00, format="%.4f")
    elev = st.number_input("Elevation (m)", value=25)

st.sidebar.markdown("---")

# Data Management
if st.sidebar.button("🔄 Refresh Data", type="primary"):
    with st.spinner("Downloading latest TLE data..."):
        st.session_state.tle_data = download_tle_parallel(SATELLITES)
        st.sidebar.success(f"Updated {len(st.session_state.tle_data)} satellites")

if not st.session_state.tle_data:
    st.info("📥 Please click 'Refresh Data' to start tracking satellites.")
    # Auto-load on first run
    with st.spinner("Initializing..."):
        st.session_state.tle_data = download_tle_parallel(SATELLITES)
    st.rerun()

# Filtering
selected_sats = st.sidebar.multiselect(
    "Filter Satellites", 
    options=list(st.session_state.tle_data.keys()),
    default=['ISS', 'NOAA-15', 'NOAA-18', 'NOAA-19']
)

if not selected_sats:
    selected_sats = list(st.session_state.tle_data.keys())

# Main Content
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Dashboard", 
    "🌍 3D Live Map", 
    "📅 Pass Planner",
    "🔭 Sky View"
])

# --- DASHBOARD ---
with tab1:
    st.header("🛰️ Mission Control")
    
    # Calculate current statuses
    statuses = []
    for name in selected_sats:
        if name in st.session_state.tle_data:
            pos = get_satellite_position(st.session_state.tle_data[name], lat, lon, elev)
            statuses.append({
                'Name': name,
                'Elevation': pos['elevation'],
                'Azimuth': pos['azimuth'],
                'Distance': pos['distance_km'],
                'Visible': pos['visible']
            })
    
    # Summary Metrics
    col1, col2, col3, col4 = st.columns(4)
    visible_count = sum(1 for s in statuses if s['Visible'])
    
    with col1:
        st.metric("Tracking Active", len(selected_sats))
    with col2:
        st.metric("Visible Now", visible_count, delta_color="normal" if visible_count > 0 else "off")
    with col3:
         st.metric("Observer", f"{lat}°N, {lon}°E")
    with col4:
        st.metric("Last Update", datetime.now().strftime("%H:%M:%S"))

    st.markdown("### 📡 Live Telemetry")
    
    st.markdown("### 📡 Live Telemetry")
    
    if visible_count > 0:
        st.success(f"Target Acquired! {visible_count} satellite(s) above horizon.")
    else:
        st.caption("No satellites currently visible above horizon.")

    # Status Table
    if statuses:
        df_status = pd.DataFrame(statuses)
        df_status['Status'] = df_status['Visible'].apply(lambda x: '🟢 VISIBLE' if x else '🔴 Horizon')
        df_status['Direction'] = df_status['Azimuth'].apply(lambda x: f"{get_direction(x)} ({x:.0f}°)")
        df_status['Elevation'] = df_status['Elevation'].apply(lambda x: f"{x:.1f}°")
        df_status['Distance'] = df_status['Distance'].apply(lambda x: f"{x:.0f} km")
        
        st.dataframe(
            df_status[['Name', 'Status', 'Elevation', 'Direction', 'Distance']],
            width='stretch',
            hide_index=True
        )

# --- 3D LIVE MAP ---
with tab2:
    st.header("🌍 Global Situational Awareness")
    
    fig_3d = go.Figure()
    
    # Add Earth
    # fig_3d.add_trace(go.Scattergeo(projection_type="orthographic")) # Base map handled by layout
    
    # Plot Satellites and Orbits
    lats, lons, texts, colors, sizes = [], [], [], [], []
    
    for name in selected_sats:
        if name in st.session_state.tle_data:
            # Get Current Position
            pos = get_satellite_position(st.session_state.tle_data[name], lat, lon, elev)
            lats.append(pos['lat'])
            lons.append(pos['lon'])
            
            is_vis = pos['visible']
            color = "#00ff00" if is_vis else "#ff4b4b"
            size = 15 if is_vis else 8
            
            texts.append(f"<b>{name}</b><br>Elev: {pos['elevation']:.1f}°<br>Alt: {pos['altitude_km']:.0f} km")
            colors.append(color)
            sizes.append(size)

            # Draw Orbit Path
            path_lats, path_lons = get_orbital_path(st.session_state.tle_data[name])
            fig_3d.add_trace(go.Scattergeo(
                lon=path_lons,
                lat=path_lats,
                mode='lines',
                line=dict(width=2, color='cyan' if is_vis else 'gray', dash='solid'),
                opacity=0.5,
                showlegend=False,
                hoverinfo='skip'
            ))
    
    fig_3d.add_trace(go.Scattergeo(
        lon=lons,
        lat=lats,
        text=texts,
        mode='markers+text',
        textposition="top center",
        marker=dict(
            size=sizes,
            color=colors,
            line=dict(width=1, color='white')
        ),
        name='Satellites',
        hoverinfo='text'
    ))
    
    # Plot User Location
    fig_3d.add_trace(go.Scattergeo(
        lon=[lon],
        lat=[lat],
        text=["<b>Your Location</b>"],
        mode='markers',
        marker=dict(size=10, color='blue', symbol='diamond'),
        name='Observer'
    ))
    
    # Update Layout
    fig_3d.update_geos(
        projection_type="orthographic",
        showland=True,
        landcolor="rgb(243, 243, 243)",
        countrycolor="rgb(204, 204, 204)",
        showocean=True,
        oceancolor="rgb(230, 245, 255)",
        lakecolor="rgb(230, 245, 255)",
        lataxis_showgrid=True,
        lonaxis_showgrid=True,
    )
    
    fig_3d.update_layout(
        height=700,
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
    )
    
    st.plotly_chart(fig_3d, width='stretch')

# --- PASS PLANNER ---
with tab3:
    st.header("📅 Pass Prediction Module")
    
    col1, col2 = st.columns(2)
    with col1:
        predict_hours = st.slider("Forecast Range (Hours)", 6, 72, 24)
    with col2:
        min_el_filter = st.slider("Min Elevation (°)", 0, 45, 10)
    
    if st.button("🔮 Calculate Predictions"):
        with st.spinner("Calculating orbital mechanics..."):
            all_passes = []
            
            for name in selected_sats:
                if name in st.session_state.tle_data:
                    passes = predict_passes(
                        st.session_state.tle_data[name], 
                        lat, lon, elev, 
                        hours=predict_hours, 
                        min_elevation=min_el_filter
                    )
                    
                    for p in passes:
                        # Convert to IST/Local (assuming system time is local or handling UTC)
                        # Displaying in Local System Time (approx IST if running in India)
                        rise_local = p['rise'].utc_datetime() + timedelta(hours=5, minutes=30)
                        set_local = p['set'].utc_datetime() + timedelta(hours=5, minutes=30)
                        
                        duration = (set_local - rise_local).total_seconds() / 60
                        
                        all_passes.append({
                            'Satellite': name,
                            'Rise Time': rise_local,
                            'Set Time': set_local,
                            'Max Elev': p['max_elevation'],
                            'Duration (min)': duration,
                            'Azimuth': p['azimuth']
                        })
            
            if all_passes:
                df_passes = pd.DataFrame(all_passes)
                df_passes = df_passes.sort_values('Rise Time')
                
                # Visual Timeline
                st.subheader("Timeline View")
                # Simple Gantt-like chart using bar chart
                fig_timeline = go.Figure()
                
                for idx, row in df_passes.head(20).iterrows(): # Top 20 passes
                    fig_timeline.add_trace(go.Bar(
                        x=[row['Duration (min)']],
                        y=[f"{row['Satellite']} ({row['Rise Time'].strftime('%H:%M')})"],
                        orientation='h',
                        base=[row['Rise Time']], # This might be tricky in plotly, simplified below
                        marker=dict(color=row['Max Elev'], colorscale='Viridis', cmin=0, cmax=90),
                        name=row['Satellite'],
                        text=f"{row['Max Elev']:.0f}°",
                        textposition='auto',
                        hoverinfo='text',
                        hovertext=f"Start: {row['Rise Time']}<br>End: {row['Set Time']}<br>Max Elev: {row['Max Elev']:.1f}°"
                    ))
                
                # Ideally we use a timeline chart, but bar chart with base is complex with datetimes directly in simple plotly go
                # Let's switch to a simple table for robustness and create a scatter plot for time vs elevation
                
                fig_scatter = go.Figure()
                fig_scatter.add_trace(go.Scatter(
                    x=df_passes['Rise Time'],
                    y=df_passes['Max Elev'],
                    mode='markers',
                    marker=dict(
                        size=12,
                        color=df_passes['Max Elev'],
                        colorscale='Viridis',
                        showscale=True,
                        colorbar=dict(title="Max Elevation")
                    ),
                    text=df_passes['Satellite'],
                    hovertemplate="<b>%{text}</b><br>Time: %{x}<br>Max Elev: %{y:.1f}°<extra></extra>"
                ))
                
                fig_scatter.update_layout(
                    title=f"Upcoming Passes (Next {predict_hours}h)",
                    xaxis_title="Time",
                    yaxis_title="Max Elevation (°)",
                    height=400
                )
                st.plotly_chart(fig_scatter, width='stretch')

                st.subheader("Detailed Schedule")
                # Format for display
                df_display = df_passes.copy()
                df_display['Rise Time'] = df_display['Rise Time'].dt.strftime('%Y-%m-%d %H:%M:%S')
                df_display['Max Elev'] = df_display['Max Elev'].map('{:.1f}°'.format)
                df_display['Duration (min)'] = df_display['Duration (min)'].map('{:.1f}'.format)
                df_display['Direction'] = df_display['Azimuth'].apply(get_direction)
                
                st.dataframe(
                    df_display[['Satellite', 'Rise Time', 'Max Elev', 'Duration (min)', 'Direction']],
                    width='stretch',
                    hide_index=True
                )
            else:
                st.warning("No passes found matching criteria.")

# --- SKY VIEW ---
with tab4:
    st.header("🔭 Polar Sky Plot")
    st.caption("Select a satellite to see its current position in the sky (if visible).")
    
    target_sat = st.selectbox("Select Target", options=selected_sats)
    
    if target_sat and target_sat in st.session_state.tle_data:
        pos = get_satellite_position(st.session_state.tle_data[target_sat], lat, lon, elev)
        
        fig_polar = go.Figure()
        
        # Horizon
        fig_polar.add_trace(go.Scatterpolar(
            r=[0, 360],
            theta=[0, 360],
            mode='lines',
            line=dict(color='grey', width=1),
            showlegend=False
        ))
        
        # Satellite Position
        if pos['visible']:
            fig_polar.add_trace(go.Scatterpolar(
                r=[90 - pos['elevation']], # Radius is usually 90 - elevation (zenith at center)
                theta=[pos['azimuth']],
                mode='markers+text',
                marker=dict(size=20, color='red', symbol='cross'),
                text=[target_sat],
                textposition="top center",
                name='Current Position'
            ))
            st.success(f"{target_sat} is currently VISIBLE! (Elev: {pos['elevation']:.1f}°)")
        else:
             st.info(f"{target_sat} is currently below the horizon.")
        
        fig_polar.update_layout(
            polar=dict(
                radialaxis=dict(range=[0, 90], visible=False), # Center is 90 deg elevation (0 radius distance from zenith)
                angularaxis=dict(direction="clockwise", rotation=90) # N at top
            ),
            showlegend=False,
            height=500
        )
        # Note: In standard polar plots for sky view:
        # Center = 90 deg elevation (Zenith)
        # Edge = 0 deg elevation (Horizon)
        # So r should be 90 - elevation
        
        st.plotly_chart(fig_polar, width='stretch')

# Footer
st.sidebar.markdown("---")
st.sidebar.caption("Satellite Tracker Pro v1.0")
st.sidebar.caption("Built with Streamlit & Plotly")
