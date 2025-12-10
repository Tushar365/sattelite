# Satellite Tracking Scripts (No Hardware Required!)

Since you don't have an antenna/SDR yet, I've created Python scripts to track satellites and learn about satellite passes. These work **without any hardware** - just internet connection!

## 🚀 Available Scripts

### 1. ISS Tracker (Recommended to start!)

**File:** `iss_tracker.py`

Shows where the International Space Station is RIGHT NOW and when it will pass over your location.

```powershell
python iss_tracker.py
```

**What it shows:**

- Current ISS position (latitude, longitude, altitude)
- Distance from you
- Whether it's visible from your location
- Next 48 hours of visible passes with times (in IST!)
- Pass quality ratings (Excellent/Good/Fair)

---

### 2. Satellite Pass Predictor

**File:** `predict_passes.py`

Predicts when ANY satellite will pass over your location in the next 24 hours.

```powershell
python predict_passes.py
```

**What it does:**

- Downloads latest satellite data (TLE) for weather satellites, amateur radio satellites, and space stations
- Calculates when they'll be visible from your location
- Shows rise time, peak elevation, set time, duration
- Sorts by time so you know what's coming next

---

### 3. Real-Time Satellite Tracker

**File:** `track_realtime.py`

Track a satellite in REAL-TIME! Updates every 2 seconds showing current position.

```powershell
python track_realtime.py
```

**Features:**

- Choose from ISS, NOAA-15, NOAA-18, NOAA-19
- Live updates every 2 seconds
- Shows if satellite is currently visible
- Displays elevation, azimuth, distance
- Tells you which direction to look!

---

## 📍 Important: Set Your Location!

**Before running the scripts, edit your location at the top of each file:**

```python
LATITUDE = 28.6139   # Your latitude
LONGITUDE = 77.2090  # Your longitude
ELEVATION = 216      # Your elevation in meters
```

Currently set to New Delhi, India. Change to your actual location!

### How to find your coordinates:

1. Go to [Google Maps](https://maps.google.com)
2. Right-click your location
3. Click the coordinates to copy them
4. Edit the Python files with your coordinates

---

## 🎯 Quick Start

### Try the ISS Tracker first:

```powershell
# Make sure you're in the virtual environment
.\venv_sat\Scripts\Activate.ps1

# Run the ISS tracker
python iss_tracker.py
```

This will show you:

- Where ISS is right now
- When you can see it pass overhead
- Best viewing times

---

## 📚 What You'll Learn

### Understanding Satellite Passes:

- **Elevation**: Angle above horizon (0° = horizon, 90° = directly overhead)
- **Azimuth**: Compass direction (0° = North, 90° = East, 180° = South, 270° = West)
- **Duration**: How long the satellite is visible
- **TLE (Two-Line Elements)**: Orbital data format for satellites

### Best Passes:

- **Excellent**: >50° elevation - Very bright, easy to see
- **Good**: 30-50° elevation - Clearly visible
- **Fair**: 10-30° elevation - Lower in sky, harder to spot

---

## 🛰️ What These Scripts Do

1. **Download TLE Data**: Gets latest orbital information from Celestrak
2. **Calculate Orbits**: Uses SGP4 algorithm to predict satellite positions
3. **Predict Visibility**: Calculates when satellites are above your horizon
4. **Show Results**: Displays in easy-to-read format with times in IST

---

## 🔧 Troubleshooting

**"Failed to download satellite data"**

- Check your internet connection
- Celestrak.org might be temporarily down

**"Module not found"**

- Make sure you ran: `pip install skyfield ephem requests matplotlib`
- Activate virtual environment first

**Wrong times showing**

- Edit LATITUDE, LONGITUDE in the script
- Times are shown in UTC and IST (UTC+5:30)

---

## 💡 Next Steps

After using these scripts, you'll understand:

- When satellites pass over your location
- What elevation angles are good for reception
- Which satellites are interesting to track
- When to schedule observations (for when you get hardware!)

### When you get SDR hardware:

- You'll know exactly when to listen for satellites
- You'll understand what "good pass" means
- You can use the SatNOGS client to actually receive signals
- These predictions help you plan observations

---

## 🌟 Fun Things to Try

1. **Track ISS and wave at it!** When it passes overhead, you can see it with naked eye (looks like a bright moving star)

2. **Compare predictions with reality**: Use the ISS tracker, then go outside and actually watch it pass!

3. **Learn satellite schedules**: See how often different satellites pass over your location

4. **Plan for hardware**: Identify which satellites you want to receive when you get an SDR

---

## 📖 Additional Resources

- [Heavens Above](https://www.heavens-above.com/) - Visual satellite predictions
- [N2YO](https://www.n2yo.com/) - Real-time satellite tracking website
- [Celestrak](https://celestrak.org/) - TLE data source
- [SatNOGS Network](https://network.satnogs.org/) - See observations from other stations

---

## ❓ Questions About Your Linux Issues?

You mentioned the SatNOGS client wasn't working well on Linux. Common issues:

- Path permissions
- Missing dependencies (Hamlib, GPSD)
- SDR driver issues
- Configuration problems

If you want help debugging the Linux setup, let me know what errors you're seeing!
