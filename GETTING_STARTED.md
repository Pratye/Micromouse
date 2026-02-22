# Getting Started with MicroMouse Development

## Understanding the Error: `ModuleNotFoundError: No module named 'machine'`

This error occurs because you're trying to run **MicroPython code** on your Mac/PC with **regular Python**. They are different!

### The Difference:

| Regular Python (CPython) | MicroPython |
|-------------------------|-------------|
| Runs on PC/Mac/Linux | Runs on microcontrollers (Pico) |
| Full Python standard library | Minimal library for embedded systems |
| No `machine` module | Has `machine` module for hardware |
| Use `time` module | Use `utime` module |

**Your micromouse code MUST run on the Raspberry Pi Pico, not your computer!**

---

## Option 1: Run Code on Raspberry Pi Pico (Recommended)

This is the correct way to run your micromouse code.

### Step 1: Install MicroPython on Pico

1. **Download MicroPython firmware**:
   - Go to: https://micropython.org/download/rp2-pico/
   - Download the latest `.uf2` file (v1.22 or higher)

2. **Flash the firmware**:
   - Hold the **BOOTSEL** button on your Pico
   - While holding, connect Pico to your Mac via USB
   - Release BOOTSEL button
   - Pico appears as a USB drive called "RPI-RP2"
   - Drag the `.uf2` file to the RPI-RP2 drive
   - Pico will reboot automatically with MicroPython installed

### Step 2: Install Thonny IDE

1. **Download Thonny**:
   - Go to: https://thonny.org/
   - Download and install for macOS

2. **Configure Thonny for Pico**:
   - Open Thonny
   - Click bottom-right corner (shows Python version)
   - Select **"MicroPython (Raspberry Pi Pico)"**
   - Connect your Pico via USB
   - Thonny should connect automatically

### Step 3: Upload Project to Pico

1. **In Thonny**:
   - Open your project folder
   - Select all `.py` files and folders
   - Right-click → **"Upload to /"**

2. **Create main.py**:
   - In Thonny, open `_main.py` on the Pico
   - Save As → `main.py`
   - This file runs automatically on boot

### Step 4: Run Your Code

1. **To run once**:
   - Open `main.py` in Thonny
   - Click the green **Play** button
   - Code runs on Pico, output shows in Shell

2. **To run on boot**:
   - Disconnect USB
   - Connect power supply to Pico
   - Code runs automatically

---

## Option 2: Development Tools on Mac/PC

If you want to develop on your Mac with autocomplete and syntax checking:

### Install Development Requirements

```bash
# Navigate to project directory
cd /Users/pratyeaggarwal/MicroMouse-NRC-iSTEM

# Install development tools
pip3 install -r requirements-dev.txt
```

This installs:
- **MicroPython stubs** - For IDE autocomplete (not for running code!)
- **ampy** - For uploading files via command line
- **rshell** - For file management and REPL access

### Using VS Code with MicroPython Stubs

1. **Install Python extension in VS Code**
2. **Create `.vscode/settings.json`**:
   ```json
   {
     "python.linting.enabled": true,
     "python.languageServer": "Pylance",
     "python.analysis.extraPaths": [
       "${env:HOME}/.local/lib/python3.11/site-packages/micropython_rp2_pico_stubs"
     ]
   }
   ```

3. **You'll get autocomplete**, but code still must run on Pico!

---

## Option 3: Upload Files via Command Line

If you prefer command line over Thonny:

### Using ampy

```bash
# List files on Pico
ampy --port /dev/tty.usbmodem* ls

# Upload a file
ampy --port /dev/tty.usbmodem* put _main.py

# Upload entire directory
ampy --port /dev/tty.usbmodem* put drivers/

# Run a file
ampy --port /dev/tty.usbmodem* run _main.py
```

### Using rshell

```bash
# Connect to Pico
rshell --port /dev/tty.usbmodem*

# Copy files
cp _main.py /pyboard/
cp -r drivers /pyboard/
cp -r config /pyboard/

# Enter REPL
repl
```

---

## Troubleshooting

### Problem: Can't find Pico USB port

**Mac**:
```bash
ls /dev/tty.usbmodem*
```

**If not found**:
1. Reconnect Pico
2. Check USB cable (must be data cable, not charge-only)
3. Re-flash MicroPython firmware

### Problem: Permission denied on Mac

```bash
# Add your user to dialout group (may not apply on Mac)
# or use sudo:
sudo ampy --port /dev/tty.usbmodem* ls
```

### Problem: Thonny can't connect

1. **Close other serial connections**
2. **Disconnect and reconnect Pico**
3. **Restart Thonny**
4. **Try different USB port**

### Problem: Code runs but motors don't move

This is a hardware issue, not Python. See [HARDWARE_SETUP.md](HARDWARE_SETUP.md)

---

## Quick Reference: Workflow

### Development Cycle:

1. **Edit code** on your Mac (VS Code, Thonny, etc.)
2. **Upload to Pico** via Thonny or ampy
3. **Run on Pico** via Thonny or by pressing Pico reset button
4. **Debug** using print statements in Thonny Shell
5. **Repeat**

### For Competition:

1. **Test thoroughly** with Thonny connected
2. **Rename `_main.py` to `main.py`** on Pico
3. **Disconnect USB**, connect battery
4. **Press start button** to begin
5. **Robot runs autonomously**

---

## File Structure on Pico

After uploading, your Pico should have:

```
/ (root directory on Pico)
├── main.py              # Auto-runs on boot
├── config/
│   ├── __init__.py
│   ├── pins.py
│   ├── maze.py
│   └── songs.py
├── drivers/
│   ├── __init__.py
│   ├── motor.py
│   ├── mpu6050.py
│   ├── ir_sensor.py
│   ├── button.py
│   └── ping.py
├── maze/
│   └── __init__.py
├── robot/
│   └── __init__.py
└── lib/
    └── (optional libraries)
```

---

## Testing Individual Components

Before running the full maze solver, test components individually:

### Test 1: Blink LED
```python
# test_led.py
from machine import Pin
from utime import sleep_ms

led = Pin(19, Pin.OUT)

for i in range(10):
    led.toggle()
    sleep_ms(500)
    print(f"Blink {i}")
```

### Test 2: Button Input
```python
# test_button.py
from machine import Pin
from utime import sleep_ms

button = Pin(21, Pin.IN, Pin.PULL_UP)

while True:
    if button.value() == 0:  # Pressed (active low)
        print("Button pressed!")
        sleep_ms(500)
```

### Test 3: MPU6050
```python
# test_mpu.py
from drivers.mpu6050 import MPU6050
from utime import sleep_ms

mpu = MPU6050(sda_pin=16, scl_pin=17)
mpu.calibrate()

for i in range(20):
    mpu.update_heading(0.1)
    print(f"Heading: {mpu.get_heading():.1f}°")
    sleep_ms(100)
```

---

## Next Steps

1. ✅ Flash MicroPython to Pico
2. ✅ Install Thonny IDE
3. ✅ Upload project files
4. ✅ Test individual components
5. ✅ Configure pins in `config/pins.py`
6. ✅ Run calibration procedures
7. ✅ Test full maze solving

See [HARDWARE_SETUP.md](HARDWARE_SETUP.md) for hardware wiring and calibration.

---

## Resources

- **MicroPython Docs**: https://docs.micropython.org/
- **Pico MicroPython**: https://micropython.org/download/rp2-pico/
- **Thonny IDE**: https://thonny.org/
- **Pico Getting Started**: https://projects.raspberrypi.org/en/projects/getting-started-with-the-pico

---

**Remember: Your code runs ON the Pico, not on your Mac!** 🤖
