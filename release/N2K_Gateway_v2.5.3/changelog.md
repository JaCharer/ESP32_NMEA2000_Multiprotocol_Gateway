# Changelog v2.5.3

### Improvements

* **Local OTA Firmware Update:** Added firmware upload and update from **System Configuration -> Firmware Update (OTA)**. The update is streamed over the native HTTP server and includes progress, status, cancel, and restart controls.
* **A/B Application Partitions:** Added two OTA application slots, rollback metadata, and post-boot validation. A one-time USB migration is required for devices using older partition layouts.
* **Hardware Profile Validation:** Firmware images now contain a board-specific identifier and OTA rejects an image built for another environment.
* **Separate Release Artifacts:** Added clean application images under `OTA/firmware_<environment>_v2.5.3.bin`. Factory images remain reserved for USB flashing.
* **Classic ESP32 OTA Support:** Added OTA-compatible 4 MB layouts for Wemos, TTGO, and ESP32 generic profiles. `esp32dev-generic` has completed physical OTA tests; Wemos and TTGO remain pending physical verification.

### Bug Fixes

* Fixed OTA upload timeouts by extending HTTP receive/send limits.
* Reduced flash write blocks and added cooperative scheduling to lower watchdog pressure during OTA.
* Fixed repeated OTA status requests triggering flash/IPC access by caching the current image state.
* Added protection against concurrent uploads and uploads while a reboot is pending.
* Restored consistent `max_open_sockets=29` configuration for ESP32 and ESP32-S3 while preserving separate client-count limits.
* Fixed factory and wrong-board images being accepted far enough to require rollback; they are now rejected before OTA writes begin.


# Changelog v2.5.2

### Improvements
**New Hardware Support:** Added a native port for the esp32-s3-touch-lcd-4-can board (Waveshare 4.0" Touch LCD).

**Multiple Build Environments:** Added specific PlatformIO build configurations to generate firmware for various boards (like Wemos, TTGO, and S3 displays), rather than just a single generic build.

**Documentation Updates:** Added a Hardware_profile.md file detailing pinouts and board configs, and a new User Manual in the docs directory.


# Changelog v2.5.1

### Improvements
* **AIS Spatial Filtering & Anti-Thrashing:** Reworked target admission to prioritize the closest vessels and reduce cache thrashing, CPU use, and client-device memory pressure.
* **WebGL Cartography Engine Upgrade:** Migrated the dashboard map to GPU-accelerated MapLibre GL JS.
* **Vector Instruments:** Replaced canvas-based gauges with SVG-based navigation and engine instruments.
* **Client-Side Persistent State:** Added IndexedDB storage for yacht track, AIS targets, and static AIS vessel data.


# Changelog v2.5.0

### Improvements
* **Web Server Framework Overhaul:** Replaced AsyncTCP and ESPAsyncWebServer with the native ESP networking framework.
* **AIS AToN Support:** Added AIS Aids to Navigation decoding and WebUI rendering.
* **AIS Class B Extended Support:** Added experimental PGN 129040 decoding.
* **Signal K AIS and Electrical Support:** Added compliant AIS and electrical-data routing over Signal K.
* **Native mDNS Discovery:** Added native service discovery for the Web UI, Signal K, NMEA0183, and Actisense streams.

### Bug Fixes
* **AIS Target Starvation:** Balanced transmission so distant targets continue receiving updates.
* **AIS SignalK Timestamps:** Added compatible timestamps to AIS SignalK messages.
* **WebGUI Edge Cases:** Improved handling of missing telemetry and invalid AIS coordinates.
