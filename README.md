# Energy Monitoring System using Selec EM2M & Raspberry Pi

##  Project Overview
This project implements an industrial energy monitoring system using a **Selec EM2M
Modbus Energy Meter** and a **Raspberry Pi**. The Raspberry Pi communicates with the
energy meter over **RS485 (Modbus RTU)**, processes the data using a Python script,
and forwards the data to **Node-RED** for real-time visualization on a web dashboard.

---

##  System Architecture

Selec EM2M Energy Meter (RS485 / Modbus RTU)
                ↓
TTL to RS485 Isolated Converter
                ↓
Raspberry Pi (UART)
                ↓
Python Data Acquisition Script
                ↓
Node-RED
                ↓
Web Dashboard (Browser)

---

##  Hardware Used
- Raspberry Pi Model B  
- Selec EM2M Modbus Energy Meter  
- TTL to RS485 Isolated Converter  
- 32 GB micro-SD Card  
- Jumper Wires  
- Internet Connectivity (Ethernet / Wi-Fi)  

---

##  Software Used
- Raspberry Pi OS (64-bit)
- Python 3
- Node-RED
- Modbus RTU (RS485)
- systemd (auto-start service)

---

##  Communication Details

### Modbus RTU Configuration
- Interface: RS485
- Baud Rate: 9600
- Data Bits: 8
- Stop Bits: 1
- Parity: None

---

##  Python Script Functionality
- Initializes UART and RS485 direction control
- Reads Modbus RTU responses from Selec EM2M
- Parses voltage, current, power, and energy values
- Sends parsed data to Node-RED using HTTP POST
- Handles communication and Modbus errors

Script file:
```
meter_read_post.py
```

---

##  Auto-Start Using systemd
The Python script is configured to start automatically after boot when network
connectivity is available.

Service file:
```
/etc/systemd/system/meter_reader.service
```

---

##  Node-RED Integration
- HTTP endpoint configured to receive meter data
- JSON parsing and data validation
- Dashboard nodes for real-time visualization
- Status indicators for machine ON/OFF and Modbus failures

Dashboard URL:
```
http://<Raspberry-Pi-IP>:1880/ui
```

---

##  Dashboard Features
- Live voltage, current, power, and energy display
- Real-time charts and gauges
- Machine ON / OFF status indication
- Modbus communication failure alerts

---

##  Project Structure

```
rs422-energy-meter-rpi/
├── README.md
├── meter_read_post.py
├── node-red-flows/
│   └── energy_dashboard.json
├── serial-logs/
│   └── meter_read_logs.txt
└── images/
    ├── wiring_diagram.png
    ├── node_red_dashboard.png
    └── raspberry_pi_setup.png
```

---

##  Results
- Stable Modbus RTU communication over RS485
- Automatic data acquisition on boot
- Real-time monitoring via Node-RED dashboard
- Suitable for industrial energy monitoring applications

---

##  What I Learned
- Modbus RTU communication over RS485
- UART configuration on Raspberry Pi
- Python-based industrial data acquisition
- Node-RED dashboard creation
- Linux systemd service configuration

---

##  Future Improvements
- MQTT cloud integration
- Data logging to database
- Multi-meter scalability
- Alert notifications (SMS / Email)

---

##  Author
**Chandan K C**  
Embedded Systems & IoT Engineer
