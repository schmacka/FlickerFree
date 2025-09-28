# ESPHome Integration

This directory contains the ESPHome configuration for camera integration with the 3D printer timelapse system.

## Files

- `esphome.yaml` - ESPHome configuration for camera module

## Setup

1. Flash your ESP32/ESP8266 device with the provided configuration
2. Update the configuration with your WiFi credentials
3. Modify camera settings to match your hardware
4. Integration with Home Assistant will happen automatically via ESPHome integration

## Hardware Requirements

- ESP32 or ESP8266 development board
- Compatible camera module (OV2640 recommended)
- Stable power supply
- Reliable WiFi connection

## Configuration Notes

- Adjust image resolution and quality based on your needs
- Consider frame rate vs. storage space trade-offs
- Ensure proper mounting for stable timelapse footage
