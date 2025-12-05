# Raspberry Pi Pico Projects

A collection of MicroPython projects, libraries, and examples for Raspberry Pi Pico.

## 📁 Project Structure

```
pico/
├── src/
│   ├── projects/          # Production applications
│   │   ├── main.py                      # MQTT-based plant watering system
│   │   ├── spotify_car.py               # Spotify Now Playing LCD display
│   │   └── water-plant-automatically.py # Simple automatic plant watering
│   │
│   ├── libs/              # Reusable libraries
│   │   ├── blib_chars.py        # Custom LCD characters
│   │   ├── blib_dht.py          # DHT sensor wrapper
│   │   ├── blib_lcd.py          # LCD utilities (scrolling text, etc.)
│   │   ├── blib_moisture.py     # Moisture sensor class
│   │   ├── lib_lcd_api.py       # LCD API
│   │   ├── lib_pico_i2c_lcd.py  # I2C LCD driver
│   │   └── lib_pico_i2c_lcd_test.py
│   │
│   ├── examples/          # Demo & proof-of-concept scripts
│   │   ├── blink-lcd.py
│   │   ├── blink-onboard-led.py
│   │   ├── control-led-brightness.py
│   │   ├── display-temp-humidity-on-lcd.py
│   │   ├── display-text-lcd.py
│   │   ├── lcd-animations.py
│   │   ├── push_button.py
│   │   ├── read-dht-temp-humidity.py
│   │   ├── scan-i2c.py
│   │   └── toggle-gpio.py
│   │
│   ├── utils/             # Utility/helper scripts
│   │   └── calibrate-moisture-sensor.py
│   │
│   └── config/            # Configuration & secrets
│       ├── boot.py
│       ├── mqtt_secrets.py
│       ├── secrets.py
│       └── spotify_secrets.py
│
└── README.md
```

## 🚀 Projects

### main.py - MQTT Plant Watering System
A sophisticated plant care system with:
- Automatic watering based on soil moisture
- Temperature and humidity monitoring (DHT22)
- MQTT integration for remote control and monitoring
- Async task scheduling

**Dependencies:** `blib_moisture`, `blib_dht`, `mqtt_secrets`

### spotify_car.py - Spotify Now Playing Display
LCD display showing currently playing Spotify track with:
- Scrolling text for long song/artist names
- WiFi connectivity
- OAuth token management
- Custom LCD characters

**Dependencies:** `blib_lcd`, `blib_chars`, `secrets`, `spotify_secrets`

### water-plant-automatically.py
Simple proof-of-concept for automatic plant watering using moisture sensor and water pump.

## 📚 Libraries

### blib_* (Bernardo's Libraries)
Personal collection of MicroPython utilities:

- **blib_chars**: Custom character definitions for LCD displays
- **blib_dht**: Simplified DHT sensor reading
- **blib_lcd**: Advanced LCD utilities including:
  - `get_lcd()` - Easy LCD initialization
  - `TextScroller` - Single-line text scrolling
  - `DoubleTextScroller` - Async dual-line scrolling with pause
- **blib_moisture**: Calibrated moisture sensor class with percentage readings

### lib_* (External Libraries)
Third-party libraries adapted for this project:
- **lib_pico_i2c_lcd**: I2C LCD driver for HD44780-based displays

## 🛠️ Deployment

Since MicroPython doesn't support subdirectories, use **[picoDeploy](https://github.com/bekas/picoDeploy)** to bundle and deploy projects:

```bash
# Install picoDeploy (separate repo)
git clone https://github.com/bekas/picoDeploy
cd picoDeploy
make install

# Deploy a project
picoDeploy -file src/projects/main.py -v

# Deploy directly to mounted Pico
picoDeploy -file src/projects/spotify_car.py -pico /media/pico
```

picoDeploy automatically:
- Analyzes imports recursively
- Finds all local dependencies
- Copies everything (flattened) to the output directory
- Skips standard MicroPython modules

## 📝 Configuration

Create your own secrets files in `src/config/`:

**secrets.py:**
```python
SSID = "your-wifi-ssid"
PASSWORD = "your-wifi-password"
```

**mqtt_secrets.py:**
```python
MQTT_SERVER = "mqtt.example.com"
MQTT_PORT = 1883
MQTT_USERNAME = "username"
MQTT_PASSWORD = "password"
```

**spotify_secrets.py:**
```python
SPOTIFY_CAR_BASE_URL = "https://your-server.com"
SPOTIFY_CAR_ID = "unique-device-id"
```

## 🔧 Hardware Setup

### Plant Watering System (main.py)
- DHT22 sensor on GPIO 18
- Moisture sensor on GPIO 26 (ADC0)
- Relay for water pump on GPIO 2

### Spotify Display (spotify_car.py)
- I2C LCD: SCL=GPIO 1, SDA=GPIO 0
- Push button on GPIO 16 (with pull-up)

## 📖 Examples

The `src/examples/` directory contains simple scripts demonstrating:
- LED control (PWM brightness, blinking)
- LCD operations (text display, backlight control)
- Sensor reading (DHT, moisture)
- I2C scanning
- GPIO basics

Perfect for learning or testing hardware setups!

## 🧪 Utilities

### calibrate-moisture-sensor.py
Interactive script to calibrate your moisture sensor:
1. Measures sensor values in air
2. Measures sensor values in water
3. Outputs calibration constants for your main project

## 🏗️ Development Workflow

1. **Develop locally** with organized structure in `src/`
2. **Test** with MicroPython emulator or on Pico directly
3. **Deploy** using picoDeploy when ready
4. **Iterate** - edit source files, redeploy as needed

## 📦 Dependencies

### MicroPython Libraries (built-in)
- `machine`, `time`, `dht`
- `uasyncio`, `urequests`, `ujson`
- `umqtt.simple`, `network`

### External (manual installation)
- I2C LCD drivers (included in `src/libs/`)

## 🎯 Tips

- **Test examples first** before building complex projects
- **Calibrate sensors** using utility scripts
- **Use verbose mode** in picoDeploy to debug import issues
- **Keep secrets separate** - never commit `*_secrets.py` files!

## 📄 License

MIT (or your preferred license)

---

**Note:** This project structure maintains clean organization during development while remaining compatible with MicroPython's flat file system requirement through the picoDeploy tool.

