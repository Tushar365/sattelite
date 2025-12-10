"""
SatNOGS Client Runner
This script loads environment variables from .env and runs the SatNOGS client
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)

print("=" * 60)
print("SatNOGS Client - Environment Configuration")
print("=" * 60)

# Check required variables
required_vars = [
    'SATNOGS_API_TOKEN',
    'SATNOGS_STATION_ID',
    'SATNOGS_STATION_LAT',
    'SATNOGS_STATION_LON',
]

missing_vars = []
for var in required_vars:
    value = os.environ.get(var)
    if not value or value == 'your_api_token_here' or value == '0':
        missing_vars.append(var)
        print(f"[X] {var}: NOT SET")
    else:
        # Mask API token for security
        if var == 'SATNOGS_API_TOKEN':
            print(f"[OK] {var}: {value[:8]}..." if len(value) > 8 else f"[OK] {var}: SET")
        else:
            print(f"[OK] {var}: {value}")

# Show optional but important variables
print("\nOptional Settings:")
for var in ['SATNOGS_DEV_ARGS', 'SATNOGS_APP_PATH', 'SATNOGS_OUTPUT_PATH']:
    value = os.environ.get(var)
    if value:
        print(f"  {var}: {value}")

print("=" * 60)

if missing_vars:
    print("\n[WARNING] Missing required configuration!")
    print(f"Please edit the .env file and set: {', '.join(missing_vars)}")
    print("\nTo get your API token and Station ID:")
    print("1. Go to https://network.satnogs.org/")
    print("2. Create an account or log in")
    print("3. Create a ground station")
    print("4. Get your API token from https://network.satnogs.org/users/me/")
    print("=" * 60)
    sys.exit(1)

print("\n[OK] Configuration looks good!")
print("\nStarting SatNOGS Client...")
print("=" * 60)

# Import and run the client
try:
    from satnogsclient.__main__ import main
    main()
except Exception as e:
    print(f"\n[ERROR] Error running SatNOGS client: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
