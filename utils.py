"""
Shared utilities for Satellite Tracker Pro
"""
import requests
import concurrent.futures
from skyfield.api import load, wgs84, EarthSatellite, utc
from datetime import datetime, timedelta
import numpy as np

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

def download_tle_parallel(satellite_dict):
    """Download TLE data for all satellites in parallel"""
    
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
    
    # Use ThreadPoolExecutor for parallel downloads
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_sat = {executor.submit(download_single_tle, item): item[0] 
                        for item in satellite_dict.items()}
        
        for future in concurrent.futures.as_completed(future_to_sat):
            sat_name, data = future.result()
            if data:
                tle_data[sat_name] = data
    
    return tle_data

def get_satellite_position(tle_data, lat, lon, elev):
    """Get current satellite position and visibility"""
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    location = wgs84.latlon(lat, lon, elev)
    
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

def get_orbital_path(tle_data, duration_minutes=90, resolution_minutes=2):
    """Calculate the ground track for the satellite"""
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    
    t0 = ts.now()
    # Path from -45 mins to +45 mins to show full orbit context
    start_time = t0.utc_datetime() - timedelta(minutes=duration_minutes/2)
    
    lats = []
    lons = []
    
    for i in range(0, duration_minutes + 1, resolution_minutes):
        time_point = start_time + timedelta(minutes=i)
        # Ensure timezone-aware datetime with UTC
        time_point_utc = time_point.replace(tzinfo=utc)
        t = ts.from_datetime(time_point_utc)
        
        geocentric = satellite.at(t)
        subpoint = wgs84.subpoint(geocentric)
        
        lats.append(subpoint.latitude.degrees)
        lons.append(subpoint.longitude.degrees)
    
    return lats, lons

def predict_passes(tle_data, lat, lon, elev, hours=24, min_elevation=10):
    """Predict satellite passes"""
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    location = wgs84.latlon(lat, lon, elev)
    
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
