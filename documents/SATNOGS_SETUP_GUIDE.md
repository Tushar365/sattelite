# SatNOGS Client Setup Guide

## ⚠️ Important Note

The `satnogsclient` package has a **Windows compatibility issue** - it tries to create a `/tmp/.satnogs` directory which doesn't exist on Windows. This is primarily designed for Linux systems (especially Raspberry Pi).

## What is SatNOGS Client?

SatNOGS Client is software that automates satellite signal reception for the SatNOGS network. It:

- Pulls observation jobs from the SatNOGS Network
- Executes satellite observations using your SDR (Software Defined Radio)
- Uploads collected data/artifacts back to the network
- Can control Hamlib-compatible rotators for satellite tracking

## Requirements

### Hardware

- **SDR Device** (e.g., RTL-SDR, HackRF, LimeSDR)
- **Antenna** suitable for satellite frequencies
- Optional: **Rotator** for tracking satellites

### Software

- Python 3.11+ ✅ (You have this installed)
- Hamlib 4.0+ (for radio control)
- GPSD 3.22+ (optional, for GPS positioning)

## Configuration

SatNOGS Client is configured using **environment variables**. You can set these in a `.env` file or as system environment variables.

### Required Configuration Variables

Create a `.env` file in your project directory with:

```env
# Your SatNOGS Network credentials
SATNOGS_API_TOKEN=your_api_token_here
SATNOGS_STATION_ID=your_station_id

# Your station location (for accurate Doppler correction)
SATNOGS_STATION_LAT=28.6139    # Example: New Delhi latitude
SATNOGS_STATION_LON=77.2090    # Example: New Delhi longitude
SATNOGS_STATION_ELEV=216       # Elevation in meters

# SDR Configuration
SATNOGS_DEV_ARGS=driver=rtlsdr  # For RTL-SDR devices

# Output paths (Windows-compatible)
SATNOGS_OUTPUT_PATH=D:/projects/sattelite/output
SATNOGS_ARTIFACTS_OUTPUT_PATH=D:/projects/sattelite/artifacts
```

### Optional Configuration Variables

```env
# Keep artifact files after upload
SATNOGS_KEEP_ARTIFACTS=True

# Don't remove raw files
SATNOGS_REMOVE_RAW_FILES=False

# Pre/Post observation scripts
SATNOGS_PRE_OBSERVATION_SCRIPT=D:/projects/sattelite/scripts/pre_obs.bat
SATNOGS_POST_OBSERVATION_SCRIPT=D:/projects/sattelite/scripts/post_obs.bat

# Enable GPS daemon (if you have GPS hardware)
SATNOGS_GPSD_CLIENT_ENABLED=False
```

## Getting Your API Token

1. Go to [SatNOGS Network](https://network.satnogs.org/)
2. Create an account or log in
3. Go to your user dashboard
4. Find your **API Token** (keep this secret!)
5. Create a **Ground Station** to get your **Station ID**

## Windows Workaround

Since the client has Windows path issues, you have a few options:

### Option 1: Use WSL (Windows Subsystem for Linux)

The recommended approach is to run SatNOGS Client in WSL:

1. Install WSL2 with Ubuntu
2. Install the client in WSL
3. Connect your SDR device to WSL

### Option 2: Use Docker

Run SatNOGS Client in a Docker container (Linux-based).

### Option 3: Manual Python Usage

Use the Python library components directly in your own scripts instead of the CLI tool.

## Basic Usage (Linux/WSL)

Once configured, you can run:

```bash
# Start the client
satnogs-client

# The client will:
# 1. Connect to SatNOGS Network
# 2. Fetch scheduled observations
# 3. Execute observations automatically
# 4. Upload results
```

## Next Steps

1. **Get SDR Hardware** - If you don't have an RTL-SDR or similar device
2. **Register on SatNOGS Network** - Get your API token and create a station
3. **Set up WSL** - For Windows compatibility
4. **Configure your station** - Set location, SDR parameters
5. **Schedule observations** - Through the SatNOGS Network web interface
6. **Run the client** - Let it automatically receive satellite signals

## Useful Links

- [SatNOGS Network](https://network.satnogs.org/)
- [SatNOGS Documentation](https://docs.satnogs.org/)
- [Client Setup Guide](https://docs.satnogs.org/projects/satnogs-client/en/stable/)
- [SatNOGS Community Forum](https://community.libre.space/)

## Troubleshooting

### "FileNotFoundError: /tmp/.satnogs"

This is the Windows compatibility issue. Use WSL or Docker instead.

### "No suitable Python runtime found"

Make sure you're in your virtual environment: `.\venv_sat\Scripts\Activate.ps1`

### SDR not detected

- Install SDR drivers (e.g., Zadig for RTL-SDR on Windows)
- Check `SATNOGS_DEV_ARGS` configuration
- Test SDR with other software first (e.g., SDR#, GQRX)
