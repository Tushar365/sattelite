# Getting Started with SDR Hardware - Complete Guide

## 📡 What You Need

### Minimum Hardware Setup (~$30-50 USD):

1. **RTL-SDR Dongle** (~$25-30)

   - RTL-SDR V3 (recommended for beginners)
   - NooElec NESDR SMArt
   - Any RTL2832U-based dongle

2. **Antenna** (~$5-20 or DIY)

   - V-Dipole antenna (simple, works for many satellites)
   - QFH (Quadrifilar Helix) for weather satellites
   - Or build your own!

3. **USB Cable** (usually included)

### Optional but Recommended:

- **LNA (Low Noise Amplifier)** - Improves weak signals (~$20-40)
- **Antenna Rotator** - For tracking satellites (expensive, $100+)
- **Better Antenna** - Yagi, turnstile, etc.

---

## 🔧 Step 1: Install SDR Drivers (Windows)

### Install Zadig (Driver Tool):

1. Download Zadig from [zadig.akeo.ie](https://zadig.akeo.ie/)
2. Plug in your RTL-SDR dongle
3. Run Zadig as Administrator
4. Select your RTL-SDR device from the dropdown
5. Choose **WinUSB** driver
6. Click "Replace Driver"
7. Wait for installation to complete

---

## 🎯 Step 2: Test Your SDR

### Install SDR# (SDRSharp) for Testing:

1. Download from [airspy.com/download](https://airspy.com/download/)
2. Extract and run `install-rtlsdr.bat`
3. Run `SDRSharp.exe`
4. Select "RTL-SDR USB" from the Source dropdown
5. Click the Play button ▶️
6. Tune to FM radio (88-108 MHz) to test

**If you hear FM radio stations, your SDR is working!** ✅

---

## 🛰️ Step 3: Receive Your First Satellite

### Option A: Use SatNOGS Client (Automated)

The SatNOGS client you already have installed will:

1. **Connect to SatNOGS Network** using your API key
2. **Fetch scheduled observations** automatically
3. **Control your SDR** to receive signals
4. **Upload data** back to the network

#### Configure and Run:

1. **Edit your `.env` file** with your actual API key and station ID:

```env
SATNOGS_API_TOKEN=your_actual_api_token_here
SATNOGS_STATION_ID=your_actual_station_id
SATNOGS_STATION_LAT=25.39
SATNOGS_STATION_LON=88.00
SATNOGS_STATION_ELEV=25
SATNOGS_DEV_ARGS=driver=rtlsdr
```

2. **Run the client**:

```powershell
python run_satnogs.py
```

The client will:

- ✅ Check for scheduled observations
- ✅ Automatically tune to the satellite frequency
- ✅ Record the signal
- ✅ Generate waterfall images
- ✅ Upload to SatNOGS Network

---

### Option B: Manual Reception with SDR# (Learn First!)

**Recommended for learning!** This helps you understand what's happening.

#### For NOAA Weather Satellites (APT Images):

1. **Use your prediction scripts** to find when NOAA-15/18/19 passes:

```powershell
python iss_tracker.py  # Or predict_passes.py
```

2. **Set up SDR# before the pass**:

   - Frequency: 137.620 MHz (NOAA-15), 137.9125 MHz (NOAA-18), 137.100 MHz (NOAA-19)
   - Mode: WFM (Wide FM)
   - Bandwidth: ~40 kHz
   - Start recording when satellite rises

3. **Decode the audio** with WXtoImg or SatDump:
   - Install [WXtoImg](https://wxtoimgrestored.xyz/) or [SatDump](https://github.com/SatDump/SatDump)
   - Load your recorded audio file
   - Decode to get weather images!

#### For ISS Voice (Easy!):

1. **Tune to 145.800 MHz** (ISS voice downlink)
2. **Mode: NFM** (Narrow FM)
3. **Listen during ISS passes** - You might hear astronauts or SSTV images!

---

## 📊 Step 4: Understanding the Data Flow

### What Happens When You Receive a Satellite:

```
1. Satellite passes overhead
   ↓
2. SDR receives radio signal
   ↓
3. Software demodulates signal
   ↓
4. Data is decoded (images, telemetry, packets)
   ↓
5. Results saved locally
   ↓
6. (Optional) Upload to SatNOGS Network
```

### Types of Data You Can Get:

1. **APT Images** (NOAA satellites)

   - Weather images
   - Visible and infrared
   - Real-time Earth photos!

2. **LRPT Images** (METEOR satellites)

   - Higher resolution than NOAA
   - Color images
   - Requires more processing

3. **Telemetry** (Amateur satellites)

   - Satellite health data
   - Temperature, voltage, etc.
   - Decoded packets

4. **Voice** (ISS, Amateur satellites)
   - Live voice communications
   - SSTV images from ISS

---

## 🔍 Step 5: Using SatNOGS Network

### Schedule Observations:

1. Go to [network.satnogs.org](https://network.satnogs.org/)
2. Log in with your account
3. Go to "Observations" → "New"
4. Select your ground station
5. Choose satellite and time
6. Click "Schedule"

Your SatNOGS client will automatically:

- Wake up at the scheduled time
- Tune to the correct frequency
- Record the pass
- Upload results

### View Your Observations:

1. Go to your station page
2. Click "Observations"
3. See waterfall diagrams
4. Listen to recorded audio
5. View decoded data

---

## 📁 Where Data is Stored

### SatNOGS Client Output:

```
D:/projects/sattelite/satnogs_data/
├── output/           # Completed observations
│   ├── waterfall_*.png
│   ├── audio_*.ogg
│   └── data_*.dat
└── incomplete/       # Failed observations
```

### What Files You Get:

- **Waterfall images** (.png) - Visual representation of signal
- **Audio files** (.ogg) - Raw recorded audio
- **Data files** (.dat) - Decoded telemetry/packets
- **Metadata** (.json) - Observation details

---

## 🎓 Learning Path

### Week 1: Get Hardware Working

- ✅ Install drivers
- ✅ Test with SDR# and FM radio
- ✅ Listen to local signals

### Week 2: First Satellite Reception

- ✅ Receive NOAA APT weather satellite
- ✅ Decode to get weather image
- ✅ Celebrate your first satellite image! 🎉

### Week 3: Automate with SatNOGS

- ✅ Configure SatNOGS client
- ✅ Schedule observations
- ✅ Upload to network

### Week 4: Advanced Reception

- ✅ Try METEOR LRPT
- ✅ Receive ISS signals
- ✅ Decode telemetry from amateur satellites

---

## 🛠️ Recommended Software

### For Windows:

1. **SDR# (SDRSharp)** - General SDR software
2. **WXtoImg** - Decode NOAA APT images
3. **SatDump** - Decode METEOR, NOAA, and more
4. **Gpredict** - Satellite tracking (you already have Python scripts!)
5. **Orbitron** - Alternative tracker

### For Decoding:

- **WXtoImg** - NOAA APT (easiest)
- **SatDump** - Everything (NOAA, METEOR, GOES, etc.)
- **Direwolf** - APRS/Packet radio
- **FoxTelem** - FOX satellite telemetry

---

## 💰 Budget Recommendations

### Starter Kit (~$30):

- RTL-SDR V3 dongle
- Included dipole antenna
- **Good for**: FM radio, NOAA satellites, ISS voice

### Intermediate Kit (~$60):

- RTL-SDR V3 dongle
- V-Dipole or QFH antenna (DIY or buy)
- **Good for**: Better NOAA images, METEOR satellites

### Advanced Kit (~$150+):

- Better SDR (Airspy Mini)
- QFH antenna
- LNA (Low Noise Amplifier)
- **Good for**: High-quality images, weak signals

---

## 🎯 Quick Start Checklist

When you get your RTL-SDR:

- [ ] Install Zadig drivers
- [ ] Test with SDR# on FM radio
- [ ] Run `python predict_passes.py` to find next NOAA pass
- [ ] Record NOAA satellite with SDR#
- [ ] Decode with WXtoImg to get your first weather image!
- [ ] Configure SatNOGS client with your API key
- [ ] Schedule your first automated observation
- [ ] Join the SatNOGS community!

---

## 🔗 Useful Links

- **Buy RTL-SDR**: [rtl-sdr.com/buy-rtl-sdr-dvb-t-dongles](https://www.rtl-sdr.com/buy-rtl-sdr-dvb-t-dongles/)
- **RTL-SDR Blog**: [rtl-sdr.com](https://www.rtl-sdr.com/)
- **SatDump**: [github.com/SatDump/SatDump](https://github.com/SatDump/SatDump)
- **SatNOGS Network**: [network.satnogs.org](https://network.satnogs.org/)
- **SatNOGS Forum**: [community.libre.space](https://community.libre.space/)

---

## ❓ FAQ

**Q: Can I receive satellites with just the included antenna?**
A: Yes! The dipole antenna works for NOAA satellites and ISS. A better antenna improves quality.

**Q: Do I need an antenna rotator?**
A: No, not for most satellites. Omnidirectional antennas work fine for LEO satellites.

**Q: What's the easiest satellite to start with?**
A: NOAA-15/18/19 APT weather satellites. They're strong, frequent, and easy to decode.

**Q: Can I use this on Linux?**
A: Yes! SatNOGS client works better on Linux. Most tools are Linux-first.

**Q: How much data will I get?**
A: Each observation is ~5-50 MB depending on duration and sample rate.

---

## 🎉 Your First Satellite Image

When you successfully decode your first NOAA weather satellite image, you'll see:

- Clouds over your region
- Coastlines and land features
- Day/night boundary
- Infrared thermal data

**It's an amazing feeling!** You've literally received data from space! 🛰️📡

---

Ready to get started? Order an RTL-SDR and you'll be receiving satellites within a week! 🚀
