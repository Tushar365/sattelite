"""
ISS Tracker - Simple tracker for International Space Station
Shows where ISS is right now and when it will pass over your location
"""
from datetime import datetime, timedelta
from skyfield.api import load, wgs84, EarthSatellite
import requests

# Your location - Chanchal, Malda, West Bengal (PIN: 732123)
LATITUDE = 25.39     # Chanchal, Malda
LONGITUDE = 88.00
ELEVATION = 25       # meters (approximate)

def get_iss_tle():
    """Download latest ISS TLE data"""
    url = 'https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=tle'
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            lines = response.text.strip().split('\n')
            return lines[0].strip(), lines[1].strip(), lines[2].strip()
    except Exception as e:
        print(f"Error: {e}")
    return None, None, None

def show_current_position():
    """Show where ISS is right now"""
    print("\n" + "="*60)
    print("ISS CURRENT POSITION")
    print("="*60)
    
    name, line1, line2 = get_iss_tle()
    if not line1:
        print("Failed to download ISS data")
        return
    
    ts = load.timescale()
    satellite = EarthSatellite(line1, line2, name, ts)
    location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
    
    t = ts.now()
    geocentric = satellite.at(t)
    subpoint = wgs84.subpoint(geocentric)
    
    # Position relative to you
    difference = satellite - location
    topocentric = difference.at(t)
    alt, az, distance = topocentric.altaz()
    
    print(f"Time: {t.utc_datetime().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print(f"\nISS is currently over:")
    print(f"  Latitude:  {subpoint.latitude.degrees:>8.4f}°")
    print(f"  Longitude: {subpoint.longitude.degrees:>8.4f}°")
    print(f"  Altitude:  {subpoint.elevation.km:>8.1f} km")
    print(f"\nFrom your location ({LATITUDE}°N, {LONGITUDE}°E):")
    print(f"  Distance:  {distance.km:>8.1f} km")
    print(f"  Elevation: {alt.degrees:>8.2f}°")
    print(f"  Azimuth:   {az.degrees:>8.2f}°")
    
    if alt.degrees > 0:
        print(f"\n[OK] ISS IS VISIBLE! Look up at {alt.degrees:.1f}° elevation!")
    else:
        print(f"\n[X] ISS is below the horizon (not visible)")
    
    print("="*60)

def predict_next_passes(hours=48, min_elevation=10):
    """Predict when ISS will pass over your location"""
    print("\n" + "="*60)
    print(f"ISS PASS PREDICTIONS - Next {hours} hours")
    print("="*60)
    
    name, line1, line2 = get_iss_tle()
    if not line1:
        print("Failed to download ISS data")
        return
    
    ts = load.timescale()
    satellite = EarthSatellite(line1, line2, name, ts)
    location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
    
    t0 = ts.now()
    t1 = ts.utc(t0.utc_datetime() + timedelta(hours=hours))
    
    print(f"Location: {LATITUDE}°N, {LONGITUDE}°E")
    print(f"Minimum elevation: {min_elevation}°\n")
    
    # Find passes
    t, events = satellite.find_events(location, t0, t1, altitude_degrees=min_elevation)
    
    if len(events) == 0:
        print("No passes found in the specified time range.")
        return
    
    # Group into passes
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
        elif event == 2:  # Set
            if 'rise' in current_pass and 'culminate' in current_pass:
                current_pass['set'] = ti
                passes.append(current_pass)
                current_pass = {}
    
    print(f"Found {len(passes)} visible passes:\n")
    
    for i, p in enumerate(passes, 1):
        rise_time = p['rise'].utc_datetime()
        culminate_time = p['culminate'].utc_datetime()
        set_time = p['set'].utc_datetime()
        duration = (set_time - rise_time).total_seconds() / 60
        
        # Convert to local time (IST = UTC+5:30)
        ist_offset = timedelta(hours=5, minutes=30)
        rise_ist = rise_time + ist_offset
        
        print(f"Pass #{i}:")
        print(f"  Date:      {rise_ist.strftime('%Y-%m-%d')}")
        print(f"  Rise:      {rise_ist.strftime('%H:%M:%S')} IST ({rise_time.strftime('%H:%M:%S')} UTC)")
        print(f"  Peak:      {p['max_elevation']:.1f}° elevation")
        print(f"  Duration:  {duration:.1f} minutes")
        
        if p['max_elevation'] > 50:
            print(f"  Quality:   [EXCELLENT] - Very bright and easy to see!")
        elif p['max_elevation'] > 30:
            print(f"  Quality:   [GOOD] - Should be clearly visible")
        else:
            print(f"  Quality:   [FAIR] - Lower in sky, harder to spot")
        print()
    
    print("="*60)
    print("TIP: Higher elevation = brighter and easier to see!")
    print("     Best passes are above 50° elevation")
    print("="*60)

def main():
    print("\n" + "="*60)
    print("INTERNATIONAL SPACE STATION (ISS) TRACKER")
    print("="*60)
    print(f"Your location: {LATITUDE}°N, {LONGITUDE}°E")
    print("(Edit LATITUDE, LONGITUDE at top of script to change)")
    
    # Show current position
    show_current_position()
    
    # Predict next passes
    predict_next_passes(hours=48, min_elevation=10)

if __name__ == "__main__":
    main()
