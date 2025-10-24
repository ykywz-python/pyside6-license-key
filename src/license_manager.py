import hashlib
import os
import uuid
from datetime import datetime, timedelta
import platform # Added for system information
import zlib     # Added for CRC32
from dateutil.relativedelta import relativedelta # Added for flexible date calculations
import ntplib   # Added for NTP time synchronization
import socket   # Added for hostname

SECRET_KEY = 'your-super-secret-key-that-no-one-should-know'
LICENSE_FILE = "license.key"
TIMESTAMP_FILE = "app.ts" # File to store the last seen timestamp


def _get_license_path():
    """Gets the path to the license file."""
    # Store license file in the user's home directory for persistence
    return os.path.join(os.path.expanduser("~"), f".{LICENSE_FILE}")


def _get_timestamp_path():
    """Gets the path to the timestamp file."""
    return os.path.join(os.path.expanduser("~"), f".{TIMESTAMP_FILE}")


def get_machine_id() -> str:
    """
    Generates a unique machine ID by combining multiple system identifiers.
    This provides a stronger binding than just the MAC address alone,
    using only standard Python libraries.
    """
    identifiers = []

    # 1. MAC Address (most common hardware identifier)
    mac_int = uuid.getnode()
    if mac_int != 0: # 0 means MAC address could not be determined
        identifiers.append(str(uuid.UUID(int=mac_int)))
    else:
        # Fallback if MAC address is not available (e.g., some VMs, or issues).
        # This makes the ID less hardware-bound but ensures a unique ID is always generated.
        # For a truly hardware-bound fallback, platform-specific calls or external libraries would be needed.
        identifiers.append(str(uuid.uuid4())) # A random UUID as a fallback

    # 2. Hostname
    try:
        identifiers.append(socket.gethostname())
    except Exception:
        pass

    # 3. System Name (e.g., 'Windows', 'Linux', 'Darwin')
    identifiers.append(platform.system())

    # 4. Machine Architecture (e.g., 'x86_64', 'AMD64')
    identifiers.append(platform.machine())

    # 5. Processor Information (e.g., 'Intel64 Family 6 Model 158 Stepping 10, GenuineIntel')
    # This can be quite detailed and unique.
    processor_info = platform.processor()
    if processor_info:
        identifiers.append(processor_info)

    # Combine all identifiers into a single string for hashing
    # Using sorted(set(...)) ensures consistent order and removes duplicates,
    # making the hash deterministic regardless of identifier collection order.
    combined_id_string = "-".join(sorted(set(identifiers)))

    # Use CRC32 to generate a short, 8-character checksum as the machine ID.
    # It's not cryptographically secure, but it's sufficient for a unique ID.
    crc = zlib.crc32(combined_id_string.encode())
    return f"{crc:08x}"


def generate_key(
    machine_id: str,
    license_type: str = "standard",
    years: int = 0,
    months: int = 0,
    days: int = 0,
    hours: int = 0
) -> str:
    """
    Generates a license key.
    A key is composed of a random part, license type, an expiry date (or "LIFETIME"),
    and a checksum that includes the machine_id.
    """
    key_uuid_part = uuid.uuid4().hex[:8].upper() # Generate an 8-character random hex string
    license_type_code = license_type.upper()

    if license_type_code == "LIFETIME":
        expiry_str = "LIFETIME"
    else:
        # Use relativedelta for accurate duration calculation
        duration = relativedelta(years=years, months=months, days=days, hours=hours)
        expiry_date = datetime.now() + duration
        expiry_str = expiry_date.strftime("%Y%m%d%H%M%S")

    # The checksum now includes the machine_id, license_type_code, and expiry_str for hardware binding
    hash_input = f"{key_uuid_part}{license_type_code}{expiry_str}{machine_id}{SECRET_KEY}"
    checksum = hashlib.sha256(hash_input.encode()).hexdigest()[:8].upper()

    return f"{key_uuid_part}-{expiry_str}-{checksum}"


def validate_key(license_key: str, current_machine_id: str) -> bool:
    """Validates a given license key."""
    try:
        parts = license_key.strip().split('-')
        if len(parts) != 3: # Now 3 parts: Random Part, Expiry, Checksum
            return False

        key_uuid_part = parts[0]
        expiry_str = parts[1]
        provided_checksum = parts[2]

        # Infer license type from the expiry string format for validation
        license_type_code = "LIFETIME" if expiry_str == "LIFETIME" else "STANDARD"

        # Recalculate checksum using the current machine ID, license type, and expiry string
        hash_input = f"{key_uuid_part}{license_type_code}{expiry_str}{current_machine_id}{SECRET_KEY}"
        calculated_checksum = hashlib.sha256(hash_input.encode()).hexdigest()[:8].upper()

        if calculated_checksum != provided_checksum:
            return False

        # Check expiry only if it's not a LIFETIME license
        if expiry_str != "LIFETIME":
            expiry_date = datetime.strptime(expiry_str, "%Y%m%d%H%M%S")
            if datetime.now() > expiry_date:
                return False # Key has expired

        return True
    except Exception:
        return False


def get_key_expiry(license_key: str) -> datetime | str | None:
    """
    Parses the expiry date from a license key.
    Returns datetime object for dated licenses, "LIFETIME" for lifetime licenses, or None on error.
    """
    try:
        parts = license_key.strip().split('-')
        if len(parts) != 3:
            return None
        expiry_str = parts[1]
        if expiry_str == "LIFETIME":
            return "LIFETIME"
        return datetime.strptime(expiry_str, "%Y%m%d%H%M%S")
    except (IndexError, ValueError):
        return None

def get_license_type(license_key: str) -> str | None:
    """Parses the license type from a license key."""
    try:
        parts = license_key.strip().split('-')
        if len(parts) != 3:
            return None
        # Infer type from the expiry part
        return "lifetime" if parts[1] == "LIFETIME" else "standard"
    except (IndexError, ValueError):
        return None


def save_license(license_key: str):
    """Saves a valid license key to a file."""
    with open(_get_license_path(), "w") as f:
        f.write(license_key)


def load_license() -> str | None:
    """Loads a license key from a file if it exists."""
    license_path = _get_license_path()
    if os.path.exists(license_path):
        with open(license_path, "r") as f:
            return f.read().strip()
    return None


def delete_license():
    """Deletes the license key file if it exists."""
    license_path = _get_license_path()
    if os.path.exists(license_path):
        os.remove(license_path)


NTP_SERVERS = ['pool.ntp.org', 'time.google.com', 'time.nist.gov']
NTP_TIMEOUT = 5 # seconds

def _get_ntp_time() -> datetime | None:
    """
    Attempts to get the current time from an NTP server.
    Returns datetime object if successful, None otherwise.
    """
    client = ntplib.NTPClient()
    for server in NTP_SERVERS:
        try:
            response = client.request(server, version=3, timeout=NTP_TIMEOUT)
            return datetime.fromtimestamp(response.tx_time)
        except (ntplib.NTPException, socket.gaierror, socket.timeout, OSError):
            # Try next server if current one fails
            continue
    return None


def get_trusted_time() -> datetime:
    """
    Returns the current time, prioritizing NTP.
    If NTP fails, it falls back to local system time with a clock tampering check.
    Raises a ValueError if the current system time is before the last recorded time.
    """
    # 1. Try to get time from NTP
    ntp_time = _get_ntp_time()
    if ntp_time:
        # If NTP time is available, use it as the authoritative current time
        current_time = ntp_time
    else:
        # Fallback to local system time if NTP is unavailable
        current_time = datetime.now()

    last_time = _load_last_time()
    if last_time and current_time < last_time:
        raise ValueError("System clock tampering detected.")

    _save_last_time(current_time)
    return current_time


def _save_last_time(timestamp: datetime):
    """Saves the last seen timestamp to a file."""
    with open(_get_timestamp_path(), "w") as f:
        f.write(timestamp.isoformat())


def _load_last_time() -> datetime | None:
    """Loads the last seen timestamp from a file."""
    ts_path = _get_timestamp_path()
    if os.path.exists(ts_path):
        with open(ts_path, "r") as f:
            try:
                return datetime.fromisoformat(f.read().strip())
            except (ValueError, TypeError):
                return None
    return None