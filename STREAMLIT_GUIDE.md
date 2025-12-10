# Run Streamlit Web Interface

## 🌐 Launch the Web App

```powershell
# Make sure virtual environment is activated
.\venv_sat\Scripts\Activate.ps1

# Run the Streamlit app
python -m streamlit run streamlit_app.py
```

The app will open in your default web browser at `http://localhost:8501`

---

## ✨ Features

### 📍 Current Position Tab

- Real-time satellite position tracking
- Shows latitude, longitude, altitude
- Displays elevation and azimuth from your location
- Indicates if satellite is currently visible
- Interactive map showing satellite and your location

### 📅 Upcoming Passes Tab

- Predict satellite passes for next 6-72 hours
- Adjustable minimum elevation filter
- Shows pass times in IST (Indian Standard Time)
- Quality ratings: EXCELLENT, GOOD, FAIR
- Detailed information for each pass:
  - Rise time
  - Maximum elevation
  - Duration
  - Direction to look

### ℹ️ About Tab

- Information about the app
- How to use guide
- Understanding pass quality
- Quick links to resources

---

## 🛰️ Available Satellites

The web interface includes 12 satellites:

**Space Stations:**

- ISS (International Space Station)

**Weather Satellites:**

- NOAA-15, NOAA-18, NOAA-19
- METEOR-M2, METEOR-M2-2
- FENGYUN-3C, FENGYUN-3D, FENGYUN-3E

**Amateur Radio:**

- AO-7, AO-85, CO-66

---

## 🎯 How to Use

1. **Select a satellite** from the dropdown in the sidebar
2. **Current Position tab:**

   - Click "Update Position" to see where the satellite is right now
   - Check if it's visible from your location
   - View on the interactive map

3. **Upcoming Passes tab:**

   - Adjust time range (6-72 hours)
   - Set minimum elevation (0-30°)
   - Click "Predict Passes"
   - See all upcoming visible passes with times in IST

4. **Plan your observations:**
   - Look for EXCELLENT passes (>50° elevation)
   - Note the rise time in IST
   - Check the direction to look

---

## 💡 Tips

- **Higher elevation = better visibility**

  - 90° = directly overhead (best!)
  - 50°+ = excellent, very bright
  - 30-50° = good, clearly visible
  - 10-30° = fair, lower in sky

- **Best satellites for visual sighting:**

  - ISS - Very bright, easy to see with naked eye
  - Use passes >30° elevation

- **Best satellites for SDR reception:**

  - NOAA satellites - Weather images
  - METEOR satellites - High-res weather images
  - Use passes >10° elevation

- **Times are shown in IST** (Indian Standard Time, UTC+5:30)

---

## 🔧 Troubleshooting

**"streamlit: command not found"**

- Use: `python -m streamlit run streamlit_app.py`

**"No module named streamlit"**

- Install: `pip install streamlit pandas`

**"Failed to download TLE"**

- Check internet connection
- Celestrak.org might be temporarily down
- Try again in a few minutes

**Map not showing**

- This is normal, Streamlit's map is simple
- Satellite and your location are marked

---

## 🚀 Next Steps

1. Try tracking ISS - it's the brightest satellite
2. Find a good pass (>50° elevation)
3. Go outside at the predicted time
4. Look in the direction shown
5. See the ISS with your own eyes! 🌟

When you get SDR hardware, use these predictions to know exactly when to receive satellites!

---

## 📸 Screenshot Guide

**Current Position Tab:**

- Shows real-time satellite location
- Indicates visibility status
- Map view of satellite position

**Upcoming Passes Tab:**

- List of all visible passes
- Times in IST
- Quality ratings
- Expandable details for each pass

---

Enjoy tracking satellites! 🛰️
