"""
Satellite Pass Predictor
Predicts when satellites will pass over your location
No SDR or antenna hardware required!
"""
import os
from datetime import datetime, timedelta
from skyfield.api import load, wgs84, EarthSatellite
from skyfield.toposlib import GeographicPosition
import requests

# Your location - Chanchal, Malda, West Bengal
LATITUDE = 25.39     # Chanchal, Malda
LONGITUDE = 88.00
ELEVATION = 25       # meters (approximate)

# Minimum elevation angle for a "good" pass (degrees)
MIN_ELEVATION = 10

def download_tle_data():
    """Download latest TLE data for satellites"""
    print("Downloading latest satellite data (TLE)...")
    
    # Popular satellite TLE sources
    urls = {
        'weather': 'https://celestrak.org/NORAD/elements/gp.php?GROUP=weather&FORMAT=tle',
        'amateur': 'https://celestrak.org/NORAD/elements/gp.php?GROUP=amateur&FORMAT=tle',
        'stations': 'https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=tle',
    }
    
    tle_data = {}
    for category, url in urls.items():
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                tle_data[category] = response.text
                print(f"  [OK] Downloaded {category} satellites")
            else:
                print(f"  [X] Failed to download {category} satellites")
        except Exception as e:
            print(f"  [ERROR] {category}: {e}")
    
    return tle_data

def parse_tle(tle_text):
    """Parse TLE data into satellite objects"""
    lines = tle_text.strip().split('\n')
    satellites = []
    
    for i in range(0, len(lines), 3):
        if i + 2 < len(lines):
            name = lines[i].strip()
            line1 = lines[i + 1].strip()
            line2 = lines[i + 2].strip()
            satellites.append({
                'name': name,
                'line1': line1,
                'line2': line2
            })
    
    return satellites

def predict_passes(satellite_data, hours_ahead=24):
    """Predict satellite passes over your location"""
    ts = load.timescale()
    location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
    
    # Time range
    t0 = ts.now()
    t1 = ts.utc(t0.utc_datetime() + timedelta(hours=hours_ahead))
    
    print(f"\n{'='*80}")
    print(f"Satellite Pass Predictions")
    print(f"Location: {LATITUDE}°N, {LONGITUDE}°E, {ELEVATION}m")
    print(f"Time Range: {t0.utc_datetime().strftime('%Y-%m-%d %H:%M')} to {t1.utc_datetime().strftime('%Y-%m-%d %H:%M')} UTC")
    print(f"Minimum Elevation: {MIN_ELEVATION}°")
    print(f"{'='*80}\n")
    
    all_passes = []
    
    for sat_info in satellite_data:
        try:
            satellite = EarthSatellite(sat_info['line1'], sat_info['line2'], sat_info['name'], ts)
            
            # Find events (rise, culminate, set)
            t, events = satellite.find_events(location, t0, t1, altitude_degrees=MIN_ELEVATION)
            
            if len(events) > 0:
                # Group events into passes
                passes = []
                current_pass = {}
                
                for ti, event in zip(t, events):
                    if event == 0:  # Rise
                        current_pass = {'rise': ti}
                    elif event == 1:  # Culminate (highest point)
                        if 'rise' in current_pass:
                            current_pass['culminate'] = ti
                            # Calculate max elevation
                            difference = satellite - location
                            topocentric = difference.at(ti)
                            alt, az, distance = topocentric.altaz()
                            current_pass['max_elevation'] = alt.degrees
                            current_pass['azimuth'] = az.degrees
                    elif event == 2:  # Set
                        if 'rise' in current_pass and 'culminate' in current_pass:
                            current_pass['set'] = ti
                            current_pass['satellite'] = sat_info['name']
                            passes.append(current_pass)
                            current_pass = {}
                
                all_passes.extend(passes)
        
        except Exception as e:
            print(f"[ERROR] Failed to process {sat_info['name']}: {e}")
    
    # Sort passes by rise time
    all_passes.sort(key=lambda x: x['rise'].utc_datetime())
    
    return all_passes

def display_passes(passes, limit=20):
    """Display predicted passes in a nice format"""
    if not passes:
        print("No passes found in the specified time range.")
        return
    
    print(f"Found {len(passes)} passes. Showing top {min(limit, len(passes))}:\n")
    
    for i, p in enumerate(passes[:limit], 1):
        rise_time = p['rise'].utc_datetime()
        culminate_time = p['culminate'].utc_datetime()
        set_time = p['set'].utc_datetime()
        duration = (set_time - rise_time).total_seconds() / 60
        
        print(f"{i}. {p['satellite']}")
        print(f"   Rise:      {rise_time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
        print(f"   Peak:      {culminate_time.strftime('%H:%M:%S')} UTC at {p['max_elevation']:.1f}° elevation")
        print(f"   Set:       {set_time.strftime('%H:%M:%S')} UTC")
        print(f"   Duration:  {duration:.1f} minutes")
        print(f"   Azimuth:   {p['azimuth']:.1f}°")
        print()

def main():
    print("="*80)
    print("SATELLITE PASS PREDICTOR")
    print("="*80)
    print(f"\nYour Location: {LATITUDE}°N, {LONGITUDE}°E, {ELEVATION}m elevation")
    print("(Edit LATITUDE, LONGITUDE, ELEVATION at the top of this script)\n")
    
    # Download TLE data
    tle_data = download_tle_data()
    
    if not tle_data:
        print("\n[ERROR] Failed to download satellite data. Check your internet connection.")
        return
    
    # Parse satellites
    all_satellites = []
    for category, tle_text in tle_data.items():
        sats = parse_tle(tle_text)
        all_satellites.extend(sats)
        print(f"  Loaded {len(sats)} {category} satellites")
    
    print(f"\nTotal satellites loaded: {len(all_satellites)}")
    
    # Predict passes for next 24 hours
    print("\nCalculating satellite passes...")
    passes = predict_passes(all_satellites, hours_ahead=24)
    
    # Display results
    display_passes(passes, limit=20)
    
    print("="*80)
    print("TIP: Passes with higher elevation angles are better!")
    print("     90° = directly overhead, 0° = horizon")
    print("="*80)

if __name__ == "__main__":
    main()
