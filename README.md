# 🛰️ Satellite Tracking & Reception Toolkit

A complete toolkit for satellite tracking, prediction, and reception using Python and SDR hardware. Works with or without hardware!

**Location**: Chanchal, Malda, West Bengal, India (25.39°N, 88.00°E)

---

## 🚀 Quick Start (No Hardware Required!)

### 1. Setup Virtual Environment

```powershell
# Activate virtual environment
.\venv_sat\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Track Satellites Right Now!

```powershell
# Track ISS and see when it passes over your location
python iss_tracker.py

# Predict all satellite passes in next 24 hours
python predict_passes.py

# Track any satellite in real-time
python track_realtime.py
```

---

## 📁 What's Included

### 🐍 Python Scripts

| Script              | Description                           | Hardware Needed? |
| ------------------- | ------------------------------------- | ---------------- |
| `iss_tracker.py`    | Track ISS position and predict passes | ❌ No            |
| `predict_passes.py` | Predict 586+ satellite passes         | ❌ No            |
| `track_realtime.py` | Real-time tracking of 18 satellites   | ❌ No            |
| `run_satnogs.py`    | Run SatNOGS client for reception      | ✅ Yes (SDR)     |

### 📚 Documentation

| File                           | Purpose                         |
| ------------------------------ | ------------------------------- |
| `README.md`                    | This file - Overview            |
| `SATELLITE_TRACKING_README.md` | How to use tracking scripts     |
| `HARDWARE_SETUP_GUIDE.md`      | Complete guide for SDR hardware |
| `QUICKSTART.md`                | SatNOGS client quick start      |
| `SATNOGS_SETUP_GUIDE.md`       | Detailed SatNOGS setup          |
| `NO_HARDWARE_OPTIONS.md`       | Things to do without hardware   |

### ⚙️ Configuration

| File               | Purpose                      |
| ------------------ | ---------------------------- |
| `.env`             | SatNOGS client configuration |
| `requirements.txt` | Python dependencies          |

---

## 🎯 Current Status

### ✅ Working Now (No Hardware)

- [x] **Satellite tracking** - Track 18 satellites in real-time
- [x] **Pass predictions** - Know when satellites are visible
- [x] **ISS tracking** - Dedicated ISS tracker with pass times
- [x] **Location configured** - Set to Chanchal, Malda
- [x] **SatNOGS client installed** - Ready for hardware
- [x] **Windows compatibility fixed** - Path issues resolved

### ⏳ Ready When You Get Hardware

- [ ] **SDR reception** - Receive actual satellite signals
- [ ] **Weather images** - Decode NOAA/METEOR images
- [ ] **Automated observations** - SatNOGS client automation
- [ ] **Data upload** - Contribute to SatNOGS Network

---

## 🛰️ Available Satellites

### Space Stations

- ISS (International Space Station)

### Weather Satellites

- **NOAA**: NOAA-15, NOAA-18, NOAA-19
- **METEOR**: METEOR-M2, METEOR-M2-2
- **FENGYUN**: FENGYUN-3C, FENGYUN-3D, FENGYUN-3E

### Amateur Radio Satellites

- AO-7 (OSCAR 7)
- AO-85 (FOX-1A)
- CO-66 (SEEDS II)

### Other Satellites

- RS-30, RS61S, RS92S2
- UNISAT-6, SONATE-2, DRAGONFLY

**Total: 18+ satellites available for tracking!**

---

## 📊 What You Can Do Right Now

### 1. See Current Satellite Positions

```powershell
python track_realtime.py
# Choose any satellite from the menu
```

### 2. Find Best Viewing Times

```powershell
python iss_tracker.py
# Shows when ISS is visible from your location
```

### 3. Plan Your Week

```powershell
python predict_passes.py
# See all 586 satellite passes in next 24 hours
```

### 4. Learn Satellite Patterns

- Understand elevation angles
- Learn about orbital mechanics
- See when satellites are overhead
- Plan for when you get hardware

---

## 🔧 When You Get SDR Hardware

### Recommended First Purchase

**RTL-SDR V3 Kit** (~$25-30 USD)

- RTL-SDR dongle
- Dipole antenna
- USB cable

### Setup Steps

1. Install drivers (Zadig on Windows)
2. Test with SDR# on FM radio
3. Use prediction scripts to find satellite passes
4. Receive your first NOAA weather satellite
5. Decode to get weather images!
6. Configure SatNOGS client for automation

**See [HARDWARE_SETUP_GUIDE.md](HARDWARE_SETUP_GUIDE.md) for complete instructions**

---

## 📡 SatNOGS Network Integration

### Current Setup

- ✅ SatNOGS client installed
- ✅ Configuration file ready (`.env`)
- ⏳ Needs API token and Station ID

### To Complete Setup

1. Go to [network.satnogs.org](https://network.satnogs.org/)
2. Create account
3. Create a ground station
4. Get API token from [your profile](https://network.satnogs.org/users/me/)
5. Edit `.env` with your credentials
6. Run `python run_satnogs.py`

---

## 🎓 Learning Resources

### Included Guides

- **Tracking Scripts** - Learn satellite orbits and passes
- **Hardware Setup** - Complete SDR workflow
- **SatNOGS Integration** - Automated reception
- **No Hardware Options** - Learn without equipment

### External Resources

- [RTL-SDR Blog](https://www.rtl-sdr.com/)
- [SatNOGS Documentation](https://docs.satnogs.org/)
- [SatNOGS Community](https://community.libre.space/)
- [Celestrak](https://celestrak.org/) - TLE data source

---

## 📂 Project Structure

```
d:/projects/sattelite/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── .env                              # Configuration
│
├── Python Scripts (No Hardware)
│   ├── iss_tracker.py                # ISS tracking
│   ├── predict_passes.py             # All satellite predictions
│   └── track_realtime.py             # Real-time tracking (18 satellites)
│
├── SatNOGS Client (Requires Hardware)
│   └── run_satnogs.py                # SatNOGS client runner
│
├── Documentation
│   ├── SATELLITE_TRACKING_README.md  # Tracking scripts guide
│   ├── HARDWARE_SETUP_GUIDE.md       # Complete hardware guide
│   ├── QUICKSTART.md                 # Quick start guide
│   ├── SATNOGS_SETUP_GUIDE.md        # Detailed SatNOGS setup
│   └── NO_HARDWARE_OPTIONS.md        # No hardware activities
│
├── Virtual Environment
│   └── venv_sat/                     # Python 3.11 environment
│
└── Data (Created when receiving)
    └── satnogs_data/
        ├── output/                   # Completed observations
        └── incomplete/               # Failed observations
```

---

## 🌟 Next Steps

### Today (No Hardware)

1. ✅ Run `python iss_tracker.py` to see when ISS passes
2. ✅ Run `python predict_passes.py` to see all satellites
3. ✅ Track satellites in real-time with `python track_realtime.py`
4. ✅ Learn about satellite orbits and passes

### This Week (Optional)

- 📝 Create SatNOGS Network account
- 📝 Set up ground station profile
- 📝 Get API token
- 📝 Update `.env` with credentials

### When You Get Hardware

- 🛒 Order RTL-SDR V3 (~$25-30)
- 📡 Install drivers and test
- 🛰️ Receive first NOAA weather satellite
- 🖼️ Decode your first satellite image!
- 🤖 Automate with SatNOGS client

---

## ❓ FAQ

**Q: Can I use this without hardware?**  
A: Yes! All tracking scripts work without any hardware.

**Q: What's the cheapest way to start receiving satellites?**  
A: RTL-SDR V3 kit (~$30) is perfect for beginners.

**Q: Which satellite is easiest to receive?**  
A: NOAA-15/18/19 weather satellites - strong signal, easy to decode.

**Q: Do I need Linux?**  
A: No, everything works on Windows. Linux is optional.

**Q: How do I update satellite data?**  
A: Scripts automatically download latest TLE data from Celestrak.

**Q: Can I see satellites with my eyes?**  
A: Yes! ISS is very bright. Use `iss_tracker.py` to find when to look.

---

## 🤝 Contributing

This is a personal learning project, but feel free to:

- Improve the scripts
- Add more satellites
- Create better documentation
- Share your satellite images!

---

## 📜 License

Free to use for learning and personal projects.

---

## 🎉 Achievements Unlocked

- ✅ Installed Python 3.11
- ✅ Created virtual environment
- ✅ Installed SatNOGS client
- ✅ Fixed Windows compatibility
- ✅ Created tracking scripts
- ✅ Configured for Chanchal, Malda
- ✅ Ready for hardware!

---

## 📞 Support

- **SatNOGS Community**: [community.libre.space](https://community.libre.space/)
- **RTL-SDR Forums**: [rtl-sdr.com](https://www.rtl-sdr.com/)
- **Reddit**: r/RTLSDR, r/amateursatellites

---

**Happy Satellite Tracking! 🛰️📡**

_Last Updated: December 10, 2025_  
_Location: Chanchal, Malda, West Bengal, India_
