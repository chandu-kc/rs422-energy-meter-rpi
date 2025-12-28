#  GNU nano 7.2                                       meter_read_post.py       
 #!/usr/bin/env python3
"""
Selec EM2M – Read 17 float parameters (30000…30032) via RS‑485 Modbus‑RTU
and push them to Node‑RED over HTTP.

Raspberry Pi GPIO18 controls the RS‑485 DE/RE pin.
"""

import struct, time, serial, requests, RPi.GPIO as GPIO       #  added requests

# ─── USER CONFIG ──────────────────────────────────────────────────────────
SERIAL_PORT    = "/dev/serial0"        # ttyAMA0 symlink
BAUDRATE       = 9600
TX_EN_PIN      = 18                    # DE+RE
UNIT_ID        = 1
START_ADDRESS  = 0x00                  # 30000
REGISTER_COUNT = 34                    # 17 floats × 2 regs
POLL_INTERVAL  = 3                     # seconds
TIMEOUT_SEC    = 3.0

#  Node‑RED HTTP endpoint 
# If the script runs *on the same Pi* as Node‑RED, leave "localhost".
# Otherwise change to the Pi’s IP, e.g.  "http://192.168.87.161:1880/input"
NODE_RED_URL   = "http://localhost:1880/input"
# ───────────────────────────────────────────────────────────────────────────

PARAMS = [
    "total_active_energy_kwh",
    "import_active_energy",
    "export_active_energy",
    "total_reactive_energy",
    "import_reactive_energy",
    "export_reactive_energy",
    "apparent_energy",
    "active_power",
    "reactive_power",
    "apparent_power",
    "voltage_ln",
    "current",
    "power_factor",
    "frequency",
    "max_demand_active_power",
    "max_demand_reactive_power",
    "max_demand_apparent_power",
]

# ─── GPIO INIT ─────────────────────────────────────────────────────────────
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(TX_EN_PIN, GPIO.OUT, initial=GPIO.LOW)     # start RX

# ─── CRC‑16 (Modbus) ───────────────────────────────────────────────────────
def crc16(buf: bytes) -> int:
    crc = 0xFFFF
    for b in buf:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if (crc & 1) else crc >> 1
    return crc & 0xFFFF

# ─── Build request ─────────────────────────────────────────────────────────
def build_request() -> bytes:
    fr = bytearray([
        UNIT_ID, 0x04,                        # 0x04 = Read Input Registers
        (START_ADDRESS >> 8) & 0xFF, START_ADDRESS & 0xFF,
        (REGISTER_COUNT >> 8) & 0xFF, REGISTER_COUNT & 0xFF
    ])
    crc = crc16(fr)
    fr += bytes([crc & 0xFF, crc >> 8])       # little‑endian CRC
    return bytes(fr)

REQUEST      = build_request()
EXPECTED_LEN = 3 + 2*REGISTER_COUNT + 2       # 3 hdr + 68 data + 2 CRC = 73

# ─── Helpers ───────────────────────────────────────────────────────────────
def words_to_float_swapped(high_reg: int, low_reg: int) -> float:
   be_bytes = low_reg.to_bytes(2, 'big') + high_reg.to_bytes(2, 'big')
    return struct.unpack('>f', be_bytes)[0]

def send_to_node_red(values: dict):
    """HTTP‑POST the dictionary to Node‑RED; just log result code."""
    try:
        r = requests.post(NODE_RED_URL, json=values, timeout=2)
        print(f" Pushed to Node‑RED  (HTTP {r.status_code})")
    except Exception as e:
        print(f" Could not push to Node‑RED: {e}")

# ─── Poll once ─────────────────────────────────────────────────────────────
def poll_once(serial_port: serial.Serial):
    serial_port.reset_input_buffer()          # flush

    # ----- TX -----
    GPIO.output(TX_EN_PIN, GPIO.HIGH)
    time.sleep(0.01)
    serial_port.write(REQUEST)
    serial_port.flush()

    # ----- RX -----
    GPIO.output(TX_EN_PIN, GPIO.LOW)
    time.sleep(0.05)

    resp = b''
  t0 = time.time()
    while len(resp) < EXPECTED_LEN:
        if serial_port.in_waiting:
            resp += serial_port.read(serial_port.in_waiting)
        elif time.time() - t0 > TIMEOUT_SEC:
            break
        else:
            time.sleep(0.01)

    if len(resp) != EXPECTED_LEN:
        print(f" Frame incomplete ({len(resp)} bytes)")
        return

    if resp[0] != UNIT_ID or resp[1] != 0x04 or resp[2] != 2*REGISTER_COUNT:
        print(" Header mismatch")
        return
    if crc16(resp[:-2]) != int.from_bytes(resp[-2:], "little"):
        print(" CRC error")
        return

    data = resp[3:-2]                              # 68 data bytes
    regs = [int.from_bytes(data[i:i+2], 'big')
            for i in range(0, len(data), 2)]

    floats = [words_to_float_swapped(regs[i], regs[i+1])
              for i in range(0, len(regs), 2)]

    # Build dict: {param_name: value}
    readings = dict(zip(PARAMS, floats))

    # Local console print
    print("─── Selec EM2M ───")
    for k, v in readings.items():
        print(f"{k:<30}: {v:>10.3f}")
    print("──────────────────")

    # Push to Node‑RED
    send_to_node_red(readings)

# ─── Main loop ─────────────────────────────────────────────────────────────
def main():
    print(f"Polling every {POLL_INTERVAL}s  (Unit ID {UNIT_ID})")
    with serial.Serial(SERIAL_PORT, BAUDRATE, timeout=0.1,
                       bytesize=serial.EIGHTBITS,
                       parity=serial.PARITY_NONE,
                       stopbits=serial.STOPBITS_ONE) as ser:
        try:
            while True:
                poll_once(ser)
                time.sleep(POLL_INTERVAL)
        except KeyboardInterrupt:
            print("\nStopped by user")
        finally:
            GPIO.cleanup()

if __name__ == "__main__":
    main()