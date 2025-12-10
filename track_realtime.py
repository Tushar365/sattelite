"""
Real-Time Satellite Tracker
Shows current position of satellites in real-time
No hardware required!
"""
from datetime import datetime
from skyfield.api import load, wgs84, EarthSatellite
import requests
import time
import os

# Your location - Chanchal, Malda, West Bengal
LATITUDE = 25.39     # Chanchal, Malda
LONGITUDE = 88.00
ELEVATION = 25       # meters (approximate)

def clear_screen():
    """Clear the console screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def download_tle(satellite_name='ISS'):
    """Download TLE for a specific satellite"""
    # Common satellites with their NORAD catalog numbers
    satellites = {
        # Space Stations
        'ISS': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=tle',
        
        # Weather Satellites (NOAA)
        'NOAA-15': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=25338&FORMAT=tle',
        'NOAA-18': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=28654&FORMAT=tle',
        'NOAA-19': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=33591&FORMAT=tle',
        
        # Weather Satellites (METEOR)
        'METEOR-M2': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=40069&FORMAT=tle',
        'METEOR-M2-2': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=44387&FORMAT=tle',
        
        # Weather Satellites (FENGYUN - Chinese)
        'FENGYUN-3C': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=39260&FORMAT=tle',
        'FENGYUN-3D': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=43010&FORMAT=tle',
        'FENGYUN-3E': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=49008&FORMAT=tle',
        
        # Amateur Radio Satellites
        'AO-7': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=7530&FORMAT=tle',
        'AO-85': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=40967&FORMAT=tle',
        'CO-66': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=32791&FORMAT=tle',
        
        # Russian Satellites
        'RS-30': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=32953&FORMAT=tle',
        'RS61S': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=57173&FORMAT=tle',
        'RS92S2': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=53385&FORMAT=tle',
        
        # Other Satellites
        'UNISAT-6': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=39412&FORMAT=tle',
        'SONATE-2': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=46494&FORMAT=tle',
        'DRAGONFLY': 'https://celestrak.org/NORAD/elements/gp.php?CATNR=57236&FORMAT=tle',
    }
    
    url = satellites.get(satellite_name.upper())
    if not url:
        print(f"Unknown satellite: {satellite_name}")
        print("Try one of the satellites from the menu.")
        return None
    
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
        print(f"Error downloading TLE: {e}")
    
    return None

def track_satellite(satellite_name='ISS', duration_seconds=60):
    """Track a satellite in real-time"""
    print(f"Downloading TLE data for {satellite_name}...")
    tle_data = download_tle(satellite_name)
    
    if not tle_data:
        print("Failed to download satellite data.")
        return
    
    ts = load.timescale()
    satellite = EarthSatellite(tle_data['line1'], tle_data['line2'], tle_data['name'], ts)
    location = wgs84.latlon(LATITUDE, LONGITUDE, ELEVATION)
    
    print(f"\nTracking {tle_data['name']} for {duration_seconds} seconds...")
    print(f"Your location: {LATITUDE}°N, {LONGITUDE}°E\n")
    print("Press Ctrl+C to stop\n")
    
    start_time = time.time()
    
    try:
        while time.time() - start_time < duration_seconds:
            # Get current time
            t = ts.now()
            
            # Calculate satellite position
            geocentric = satellite.at(t)
            subpoint = wgs84.subpoint(geocentric)
            
            # Calculate position relative to observer
            difference = satellite - location
            topocentric = difference.at(t)
            alt, az, distance = topocentric.altaz()
            
            # Check if satellite is above horizon
            is_visible = alt.degrees > 0
            
            # Display info
            clear_screen()
            print("="*80)
            print(f"REAL-TIME SATELLITE TRACKER - {tle_data['name']}")
            print("="*80)
            print(f"Time (UTC):        {t.utc_datetime().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Your Location:     {LATITUDE}°N, {LONGITUDE}°E")
            print()
            print(f"Satellite Position:")
            print(f"  Latitude:        {subpoint.latitude.degrees:>8.4f}°")
            print(f"  Longitude:       {subpoint.longitude.degrees:>8.4f}°")
            print(f"  Altitude:        {subpoint.elevation.km:>8.1f} km")
            print()
            print(f"View from Your Location:")
            print(f"  Elevation:       {alt.degrees:>8.2f}° {'[VISIBLE]' if is_visible else '[BELOW HORIZON]'}")
            print(f"  Azimuth:         {az.degrees:>8.2f}°")
            print(f"  Distance:        {distance.km:>8.1f} km")
            print()
            
            if is_visible:
                print(f"[OK] {tle_data['name']} is currently visible from your location!")
                print(f"     Look {get_direction(az.degrees)} at {alt.degrees:.1f}° above horizon")
            else:
                print(f"[X] {tle_data['name']} is below the horizon (not visible)")
            
            print("="*80)
            print(f"Tracking... ({int(time.time() - start_time)}s / {duration_seconds}s)")
            print("Press Ctrl+C to stop")
            
            time.sleep(2)  # Update every 2 seconds
    
    except KeyboardInterrupt:
        print("\n\nTracking stopped by user.")

def get_direction(azimuth):
    """Convert azimuth to compass direction"""
    directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
                  'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
    index = int((azimuth + 11.25) / 22.5) % 16
    return directions[index]

def main():
    print("="*80)
    print("REAL-TIME SATELLITE TRACKER")
    print("="*80)
    print("\nAvailable satellites:")
    print("\n  SPACE STATIONS:")
    print("    1. ISS - International Space Station")
    
    print("\n  WEATHER SATELLITES (NOAA):")
    print("    2. NOAA-15")
    print("    3. NOAA-18")
    print("    4. NOAA-19")
    
    print("\n  WEATHER SATELLITES (METEOR - Russian):")
    print("    5. METEOR-M2")
    print("    6. METEOR-M2-2")
    
    print("\n  WEATHER SATELLITES (FENGYUN - Chinese):")
    print("    7. FENGYUN-3C")
    print("    8. FENGYUN-3D")
    print("    9. FENGYUN-3E")
    
    print("\n  AMATEUR RADIO SATELLITES:")
    print("   10. AO-7 (OSCAR 7)")
    print("   11. AO-85 (FOX-1A)")
    print("   12. CO-66 (SEEDS II)")
    
    print("\n  OTHER SATELLITES:")
    print("   13. RS-30 (YUBILEINY)")
    print("   14. RS61S (239ALFEROV)")
    print("   15. RS92S2 (GEOSCAN 2)")
    print("   16. UNISAT-6")
    print("   17. SONATE-2")
    print("   18. DRAGONFLY")
    
    print("\n  Or type satellite name directly (e.g., 'FENGYUN-3C')")
    print()
    
    choice = input("Enter satellite number (1-18) or name [default: ISS]: ").strip()
    
    satellite_map = {
        '1': 'ISS',
        '2': 'NOAA-15',
        '3': 'NOAA-18',
        '4': 'NOAA-19',
        '5': 'METEOR-M2',
        '6': 'METEOR-M2-2',
        '7': 'FENGYUN-3C',
        '8': 'FENGYUN-3D',
        '9': 'FENGYUN-3E',
        '10': 'AO-7',
        '11': 'AO-85',
        '12': 'CO-66',
        '13': 'RS-30',
        '14': 'RS61S',
        '15': 'RS92S2',
        '16': 'UNISAT-6',
        '17': 'SONATE-2',
        '18': 'DRAGONFLY',
    }
    
    satellite_name = satellite_map.get(choice, choice if choice else 'ISS')
    
    duration = input("Track for how many seconds? [default: 60]: ").strip()
    duration = int(duration) if duration.isdigit() else 60
    
    print()
    track_satellite(satellite_name, duration)

if __name__ == "__main__":
    main()
