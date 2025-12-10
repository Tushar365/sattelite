# Quick Start Guide for SatNOGS Client

## 🚀 Quick Setup (3 Steps)

### Step 1: Edit the `.env` file

Open `.env` and replace these values:

```env
SATNOGS_API_TOKEN=your_actual_api_token_from_satnogs_network
SATNOGS_STATION_ID=your_station_id_number
SATNOGS_STATION_LAT=your_latitude
SATNOGS_STATION_LON=your_longitude
SATNOGS_STATION_ELEV=your_elevation_in_meters
```

### Step 2: Get Your Credentials

1. Go to [SatNOGS Network](https://network.satnogs.org/)
2. Create account / Login
3. Create a Ground Station
4. Get API Token from [your profile](https://network.satnogs.org/users/me/)

### Step 3: Run the Client

```powershell
# Make sure virtual environment is activated
.\venv_sat\Scripts\Activate.ps1

# Run the client
python run_satnogs.py
```

## ✅ What I Fixed

The SatNOGS client had a Windows compatibility issue where it tried to create `/tmp/.satnogs` directories (Linux path). I fixed this by:

1. ✅ Patched `settings.py` to use `os.makedirs()` instead of `os.mkdir()`
2. ✅ Created `.env` file with Windows-compatible paths
3. ✅ Created `run_satnogs.py` helper script to load environment variables

## 📋 Before You Run

**You need:**

- ✅ Python 3.11 virtual environment (done)
- ✅ satnogsclient installed (done)
- ✅ Windows path fix applied (done)
- ⚠️ **API Token** - Get from SatNOGS Network
- ⚠️ **Station ID** - Create a ground station first
- ⚠️ **SDR Hardware** - RTL-SDR or similar device
- ⚠️ **Antenna** - For satellite frequencies

## 🎯 What the Client Does

Once running, the SatNOGS client will:

1. Connect to SatNOGS Network using your API token
2. Fetch scheduled observations for your station
3. Automatically receive satellite signals using your SDR
4. Upload collected data back to the network

## 📡 Hardware Setup

If you don't have SDR hardware yet:

- **RTL-SDR** (~$25-30) - Most popular, good for beginners
- **Antenna** - Depends on frequencies you want to receive
- **Computer** - Can run 24/7 for automated observations

## 🔧 Testing Without Hardware

You can test the configuration without SDR hardware:

```powershell
python run_satnogs.py
```

It will connect to the network but won't be able to receive signals without an SDR.

## 📚 Next Steps

1. Edit `.env` with your actual credentials
2. If you have SDR hardware, connect it
3. Run `python run_satnogs.py`
4. Schedule observations on SatNOGS Network
5. Let the client run to automatically receive satellite data!

## 🆘 Troubleshooting

**"Missing required configuration"**

- Edit `.env` file with your actual API token and station ID

**"SDR not found"**

- Install SDR drivers (Zadig for RTL-SDR on Windows)
- Check `SATNOGS_DEV_ARGS` in `.env`

**"Connection refused"**

- Check your API token is correct
- Verify internet connection
- Check SatNOGS Network is accessible
