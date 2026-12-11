# **NMEA 2000 Gateway: Firmware Installation & Setup Guide**

### **⚠️ IMPORTANT LEGAL NOTICE & DISCLAIMER**

Please keep in mind that this is a community-driven, open-source endeavor and **NOT** a certified marine instrument. This gateway is **NOT** meant for critical safety or primary navigation tasks. All software and hardware details are shared "AS IS," with no warranties provided. Use of this firmware is done strictly at your own discretion and risk; the authors and developers are not responsible for any vessel incidents, equipment damage, or data loss that may occur.

Don't worry if you're not a programmer – installing the firmware is very easy and works directly from your web browser\! Just follow these simple steps to flash the device and configure it for your boat's network.

## **Part 1: Flashing the Firmware**

Choose **one** of the two methods below. Both use a browser on a computer
and a USB data cable. Chrome or Edge is recommended.

**Before flashing:** Choose the exact board profile using
[Hardware profiles](Hardware_profiles.md). Flashing can erase the device
configuration, so save your settings before proceeding.

### **Option A: Browser installer (recommended)**

1. Open the [NMEA 2000 Gateway browser installer](https://jacharer.github.io/ESP32_NMEA2000_Multiprotocol_Gateway/flash.html).
2. Connect the board to your computer using a USB data cable.
3. Select a firmware version (the latest is selected by default), then find your exact board profile; select **More boards** for additional profiles.
4. Click **Connect** for that profile, select the USB serial port, and follow the installation prompts.
5. Wait for installation to finish without disconnecting the cable.

The installer selects the matching firmware automatically. If your profile is
not available in the chosen version, select another version or use the manual
method below. Downgrading may erase or change your device configuration.

### **Option B: Espressif Web Flasher (manual)**

1. Download the `factory_*.bin` file for your exact board profile from [release/](../release/).
   Do not use the files in the `OTA` directory for USB flashing.
2. Open the [Espressif Web Flasher](https://espressif.github.io/esptool-js/).
3. Connect the board using a USB data cable. Click **Connect** and select its USB serial port.
4. Enter `0x0` in **Flash Address**, click **Choose File**, and select the downloaded factory file.
5. Click **Program** and wait for the progress bar to reach 100% without disconnecting the cable.

### **After flashing**

If the gateway does not start, press **RST / EN** or unplug and reconnect
the USB cable. If a connection fails or gets stuck, hold the board's **BOOT**
button while connecting, then release it.

## **Part 2: Initial Setup & Configuration**

### **Connecting to Wi-Fi**

After a successful boot, the device will act as an Access Point and broadcast its own Wi-Fi network. The network name (SSID) depends on your hardware:

| Board Type | Wi-Fi Network Name (SSID) | Default Password   |
| :---- | :---- | :---- |
| ESP32-S3 | n2k-gateway-s3 | baltyk2026 |
| Standard ESP32 | n2k-gateway-generic | baltyk2026 |

Connect to this network using your phone or computer. Once connected, open your web browser and go to the default IP address to access the configuration dashboard:  http://192.168.4.1.   
Here you can connect the gateway to your existing boat Wi-Fi network by navigating to the **Config \> WIFI network** tab.  
Once the gateway successfully connects to your existing network, it will stop broadcasting its own signal. You can then access it from any device on your boat's network using its mDNS address:

* For ESP32-S3: http://n2k-gateway-s3.local  
* For Standard ESP32: http://n2k-gateway-generic.local

### **CAN Bus Hardware Configuration**

To ensure proper communication with your NMEA 2000 network, you need to define which GPIO pins are connected to your CAN transceiver. This can be configured dynamically:

1. Go to the **Config \> CAN hardware configuration** tab in the web interface.  
2. Enter the correct pin numbers for your RX (Receive) and TX (Transmit) lines.
   FORMATTING RULE: Type ONLY the pure digit (e.g., 4, 5, or 16). Do NOT type letters like D4, GPIO5, or TX. Check your board documentation for free available pins.

*CRITICAL WIRING NOTE FOR BEGINNERS:* Unlike standard serial connections (UART) where you cross the TX and RX wires, CAN bus transceivers are wired straight through (1:1).
- Use GPIO numbers, not board labels: The gateway needs the actual ESP32 GPIO number. Be careful with boards like Wemos/NodeMCU where a pin labeled D4 on the physical board might actually be GPIO 2. Always check the pinout diagram for your specific board!
- The GPIO you enter for TX PIN must connect to the TX (or TXD) pin on your CAN transceiver., The GPIO you enter for RX PIN must connect to the RX (or RXD) pin on your CAN transceiver.
Do not cross them!
- Connecting to the bus: The CAN_H pin on your transceiver connects to the NET-H (White) wire on the NMEA 2000 backbone, and CAN_L connects to the NET-L (Blue) wire.

*Important Hardware Note (Termination Resistor & Voltage):* ESP32 works on 3.3V logic. Ensure you are using a 3.3V CAN module (e.g., SN65HVD230). Additionally, most cheap generic CAN modules come with a 120-Ohm termination resistor pre-installed (often labeled as R120, R2, or R3 on the PCB). You **must physically remove (desolder or cut)** this resistor unless your gateway is positioned at the very end of the physical NMEA 2000 backbone. A proper NMEA 2000 network should only have two terminators, one at each end of the main trunk.  
*Safety Note:* It is highly recommended to use a galvanically isolated CAN transceiver (or an isolated DC-DC converter for the ESP32) to prevent dangerous ground loops between the vessel's 12V system and the gateway's USB power supply.
*Note: Changing Wi-Fi settings or CAN pins requires a restart of the gateway to take effect.*

### **Factory Reset**

If you ever lose access to the device or configure the wrong Wi-Fi settings, you can easily restore the gateway to its original state.

* Press and hold the physical button connected to **PIN 0 (BOOT button)** for **6 to 8 seconds**.  
* The device will wipe its configuration, reboot, and broadcast its original Access Point network again.

### **Demo Mode (N2K Generator)**

The gateway features a built-in Demo Mode that allows you to test the interface without being connected to a physical vessel network. You can enable it by navigating to the **Config \> N2K GENERATOR MODE (DEMO)** tab. Once activated, an internal generator will simulate NMEA 2000 network traffic.

*Important Note on GPS Sources & Data Selection:* The generator intentionally simulates two different devices broadcasting GPS positions at the same time (a GPSMAP 8412xsv and an AIS700 Transceiver). This is designed specifically to let you test the gateway's source selection feature.

Because there are two active GPS sources, the position on your screen might fluctuate or "jump". To fix this and see how data prioritization works:

1. Click the **N2K** icon at the top of the web interface.  
2. Select your preferred GPS data source from the list.

*Note: The internal generator simulates standard navigation data and can be used to validate routing and prioritization logic; it is not a substitute for a live AIS source on a real vessel network.*

### **Supported Protocols & Services**

The gateway utilizes various communication methods to transmit boat data to popular navigation software like OpenCPN, Navionics, or Aqua Map. These options can be toggled and adjusted within the **Config \> SERVICES & PORTS** menu.

The following services are available:

* **Signal K WebSockets:** A contemporary marine data format based on JSON.  
* **NMEA 0183 (TCP/UDP Stream):** Support for the industry-standard legacy protocol. Users can select TCP, UDP, or dual-stream transmission, with a default port of 10110\.  
* **Actisense Binary (PC Gateway):** Designed for sending raw network packets to computer software. The default port is 10120\.

*Current Limitations / Known Issues:* As an evolving open-source project, please be aware of the following developmental constraints:

* **Signal K Security:** Authentication tokens are pending. The stream is currently unsecured for all local network users.  
* **Signal K AIS/AtoN:** AIS vessel targets and AIS Aids to Navigation are supported through the Signal K publishing path when the AIS mask is enabled and the Signal K stream is active. Use the appropriate vessel/aton context in clients that support those objects.  
* **Output-specific behavior:** The exact set of generated values depends on the connected NMEA 2000 data and on which output masks are enabled in the web UI.

## 

## **Acknowledgments & Open-Source Libraries**

This project wouldn't be possible without the incredible work of the open-source community. A massive thank you to the creators of these fantastic libraries for handling NMEA 2000 and NMEA 0183 protocols seamlessly:

* Timo Lappalainen \- [NMEA2000 Library](https://github.com/ttlappalainen/NMEA2000)  
* Timo Lappalainen \- [NMEA2000 ESP32 Driver](https://github.com/ttlappalainen/NMEA2000_esp32)  
* Jiauka \- [NMEA2000 ESP32xx Driver](https://github.com/jiauka/NMEA2000_esp32xx)  
* Timo Lappalainen \- [NMEA0183 Library](https://github.com/ttlappalainen/NMEA0183)  
* Wellenvogel \- [NMEA2000-Gateway with ESP32](https://github.com/wellenvogel/esp32-nmea2000)

