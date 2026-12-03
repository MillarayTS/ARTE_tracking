import serial
import time
import astropy.coordinates as coord
from astropy.time import Time
import numpy as np
from astropy.coordinates import (SkyCoord, Distance, Galactic,
                                 EarthLocation, AltAz, ICRS)
from astropy import units as u


# Configuration of the serial port
# mount = serial.Serial('/dev/serial/by-id/usb-FTDI_FT231X_USB_UART_D30B0FM5-if00-port0', 9600, timeout=1)
mount = serial.Serial('COM6', 9600, timeout=1)  # 9600 bps, no parity, 1 stop bit (NexStar spec)


def send_command(command, response_bytes=None):
    mount.reset_input_buffer()
    mount.write(command.encode('latin-1'))
    time.sleep(0.1)

    if response_bytes is not None:
        response = mount.read(response_bytes + 1)  # +1 for the '#' terminator
    else:
        response = mount.read_until(b'#')

    if response.endswith(b'#'):
        response = response[:-1]
    return response


# --- Coordinate <-> NexStar hex helpers -------------------------------
# NexStar encodes RA/DEC/AZM/ALT as a 16-bit hex value representing the
# fraction of a full revolution (0000-FFFF => 0-360 degrees).

def hour_to_hex(ra_hours):
    """RA in decimal hours -> 4-digit hex string."""
    fraction = (ra_hours / 24.0) % 1.0
    value = int(round(fraction * 65536)) % 65536
    return format(value, '04X')


def deg_to_hex(deg):
    """DEC/ALT/AZM in decimal degrees -> 4-digit hex string.
    Negative values wrap around, matching the mount's convention."""
    fraction = (deg / 360.0) % 1.0
    value = int(round(fraction * 65536)) % 65536
    return format(value, '04X')


def hex_to_hour(hex_str):
    value = int(hex_str, 16)
    return (value / 65536.0) * 24.0


def hex_to_deg(hex_str, signed=False):
    value = int(hex_str, 16)
    deg = (value / 65536.0) * 360.0
    if signed and deg > 180:
        deg -= 360
    return deg


# We get parameters from the mount
get_radec_response = send_command("E").decode('ascii')
RA = hex_to_hour(get_radec_response.split(',')[0])
DEC = hex_to_deg(get_radec_response.split(',')[1], signed=True)


print('RA/DEC (deg)', RA, DEC)

get_azmalt_response = send_command("Z").decode('ascii')
AZ = hex_to_deg(get_azmalt_response.split(',')[0])
ALT = hex_to_deg(get_azmalt_response.split(',')[1])

print('AZM/ALT (deg)', AZ, ALT)

get_tracking_response = send_command("t", response_bytes=1)
print('Tracking Mode', get_tracking_response[0] if get_tracking_response else 'no response')

get_aligned_response = send_command("J", response_bytes=1)
print('Is Aligned', get_aligned_response[0] if get_aligned_response else 'no response')

get_location_response = send_command("w", response_bytes=8)
print('Location (raw bytes)', list(get_location_response))

get_time_response = send_command("h", response_bytes=8)
print('Time (raw bytes)', list(get_time_response))

# Set correct location/time/tracking mode in case it is necessary
'''
# Set Location: lat/lon in deg, min, sec + hemisphere flag (0=N/E, 1=S/W)
location_cmd = "W" + bytes([33, 23, 0, 1, 70, 32, 0, 1]).decode('latin-1')
send_command(location_cmd, response_bytes=0)

# Set Tracking Mode: 0=Off, 1=Alt/Az, 2=EQ North, 3=EQ South
tracking_cmd = "T" + chr(3)  # EQ South, for southern hemisphere sites like Calan
send_command(tracking_cmd, response_bytes=0)
'''


def get_altz_coords(ra, dec):
    radec = SkyCoord(ra=ra*u.hour, dec=dec*u.deg, frame='icrs')
    # Calan GEOGRAPHIC_COORD
    calan_obs = EarthLocation(lat=-33.3961*u.deg, lon=-70.537*u.deg, height=867*u.m)
    now = Time.now()
    altaz_frame = AltAz(obstime=now, location=calan_obs)
    altaz = radec.transform_to(altaz_frame)
    alt = altaz.alt.deg
    az = altaz.az.deg
    return alt, az


def give_alt_az_coords_in_equatorial(alt, az):
    calan_obs = EarthLocation(lat=-33.3961*u.deg, lon=-70.537*u.deg, height=867*u.m)
    now = Time.now()
    altaz = AltAz(alt=alt, az=az, obstime=now, location=calan_obs)
    coord = SkyCoord(altaz)
    icrs = coord.transform_to('icrs')
    ra = icrs.ra.hour
    dec = icrs.dec.deg
    return ra, dec


def find_azimuth_at_altitude(desired_altitude):
    """Find the azimuth where the altitude is 30 degrees and galactic latitude b = 0."""
    galactic_latitude = 0 * u.deg  # Galactic latitude b = 0 (galactic equator)
    Azimuths = []
    for l in np.linspace(0, 360, 360):  # Sweep galactic longitude from 0 to 360 degrees
        galactic_coord = SkyCoord(l=l*u.deg, b=galactic_latitude, frame='galactic')
        observation_time = Time.now()
        calan_obs = EarthLocation(lat=-33.3961*u.deg, lon=-70.537*u.deg, height=867*u.m)
        altaz_frame = AltAz(obstime=observation_time, location=calan_obs)
        altaz_coord = galactic_coord.transform_to(altaz_frame)
        if abs(altaz_coord.alt.deg - desired_altitude) < 0.5:
            Azimuths.append(altaz_coord.az.deg)
    return Azimuths


def choose_azimuths(Azimuths, az_milky):
    dif_with_milky = []
    for i in range(len(Azimuths)):
        delta = abs(Azimuths[i]) - abs(az_milky)
        dif_az = min(abs(delta), 360 - abs(delta))
        dif_with_milky.append(dif_az)
    index_min = np.argmin(dif_with_milky)
    return Azimuths[index_min]


def movemount(target_ra_hex, target_dec_hex):
    """Sends a GOTO RA/DEC command and waits until the slew finishes.
    """
    response = send_command(f"R{target_ra_hex},{target_dec_hex}")

    if response == b"":
        print("Coordinates accepted, the mount is moving to the target ...")
        while True:
            time.sleep(1)
            in_progress = send_command("L").decode('ascii')
            if in_progress == "0":
                print("Target reached.")
                break
    else:
        print("Error sending GOTO command:", response)
    time.sleep(30)


def lowerelevationthanmilky(limit_angle, az_milky):
    print("Entro a lowerthanmilky")
    limit_altitude = limit_angle * u.deg
    alt = limit_altitude
    Azimuths = find_azimuth_at_altitude(limit_angle)
    print(Azimuths)
    if Azimuths == []:
        print("Azimuth vacio")
        alt_zenith = 90 * u.deg
        az_zenith = az_milky * u.deg
        ra_zenith, dec_zenith = give_alt_az_coords_in_equatorial(alt_zenith, az_zenith)
        target_ra_zenith = hour_to_hex(ra_zenith)
        target_dec_zenith = deg_to_hex(dec_zenith)
        print(target_ra_zenith, target_dec_zenith)
        movemount(target_ra_zenith, target_dec_zenith)
    elif len(Azimuths) == 1:
        print("Solo un azimuth")
        az = Azimuths[0]
        ra2, dec2 = give_alt_az_coords_in_equatorial(alt, az*u.deg)
        target_ra_plane = hour_to_hex(ra2)
        target_dec_plane = deg_to_hex(dec2)
        print(target_ra_plane, target_dec_plane)
        movemount(target_ra_plane, target_dec_plane)
    else:
        print("Dos azimuths")
        print("Azimuths disponibles:", Azimuths)
        az = choose_azimuths(Azimuths, az_milky)
        print(f"Azimuth choosed:", az)
        ra2, dec2 = give_alt_az_coords_in_equatorial(alt, az*u.deg)
        target_ra_plane = hour_to_hex(ra2)
        target_dec_plane = deg_to_hex(dec2)
        print(target_ra_plane, target_dec_plane)
        movemount(target_ra_plane, target_dec_plane)


# Set coordinates of the target (center of the galaxy)
GC = SkyCoord.from_name('Galactic Center')
A = GC.galactic.l.value  # lon 0 360
D = GC.galactic.b.value  # lat -90 90
ra_hr = GC.ra.hour
dec_deg = GC.dec.deg


target_ra_milky = hour_to_hex(ra_hr)
target_dec_milky = deg_to_hex(dec_deg)

print("Target_ra", ra_hr)
print("Target_dec", dec_deg)


alt_milky, az_milky = get_altz_coords(ra_hr, dec_deg)
limit_angle = 30

if alt_milky > limit_angle:
    movemount(target_ra_milky, target_dec_milky)
    print("Azimuth:", az_milky)
    print("Elevation:", alt_milky)
    time.sleep(60)
else:
    lowerelevationthanmilky(limit_angle, az_milky)
    time.sleep(60)

"""
print("Sale del primer if")
while(True):
    alt_milky, az_milky = get_altz_coords(ra_hr, dec_deg)
    if alt_milky >= limit_angle:
        get_selected_response = send_command("E").decode('ascii')
        selected_ra_hex, selected_dec_hex = get_selected_response.split(',')
        print("Selected ra/dec (hex)", selected_ra_hex, selected_dec_hex)
        if selected_ra_hex == target_ra_milky:
            time.sleep(300)
        else:
            movemount(target_ra_milky, target_dec_milky)
            time.sleep(300)
    else:
        lowerelevationthanmilky(limit_angle, az_milky)
        time.sleep(300)
"""
# Close connection
mount.close()
print("Connection closed.")


'''
Useful NexStar commands (see NexStar Communication Protocol manual)

GET RA/DEC (standard precision)
send_command("E") -> "34AB,12CE" (hex fraction of revolution, comma separated)

GET AZM-ALT
send_command("Z") -> "12AB,4000"

GOTO RA/DEC
send_command(f"R{ra_hex},{dec_hex}") -> "" (ack, "#" stripped). Requires alignment.

GOTO AZM-ALT
send_command(f"B{az_hex},{alt_hex}") -> ""

SYNC RA/DEC (tell the mount "this known object is here")
send_command(f"S{ra_hex},{dec_hex}") -> ""

GET/SET TRACKING MODE (0=Off, 1=Alt/Az, 2=EQ North, 3=EQ South)
send_command("t", response_bytes=1) -> chr(mode)
send_command("T" + chr(mode), response_bytes=0) -> ""

IS GOTO IN PROGRESS? (ASCII "0"/"1")
send_command("L") -> "0" or "1"

CANCEL GOTO
send_command("M") -> ""

IS ALIGNMENT COMPLETE? (0/1)
send_command("J", response_bytes=1) -> chr(align)

GET MODEL (6 = Advanced GT / similar family for AVX hand controls)
send_command("m", response_bytes=1) -> chr(model)

GET VERSION
send_command("V", response_bytes=2) -> chr(major) + chr(minor)
'''