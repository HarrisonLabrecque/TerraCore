# TerraCore — Original Prototype (v0.1.0)

TerraCore (originally AutoPi Racer) is a Raspberry Pi-based robotics project focused on learning embedded systems, electrical interfacing, GPIO motor control, and autonomous vehicle development using Python.

This branch preserves the original four-wheel-drive RC car prototype, which is manually controlled using a Nintendo Wii Remote over Bluetooth. It serves as the foundation for later versions of TerraCore.

## Features

- Manual wireless control using a Wii Remote (Wiimote).
- Independent control of four DC motors through a motor driver shield.
- Forward, backward, left, right, and stop commands.
- GPIO-based motor control using GPIO Zero.
- Motor polarity compensation for the original chassis wiring.
- Movement commands issued when the selected direction changes.

## Hardware

| Component | Quantity |
| --- | ---: |
| Raspberry Pi 3 Model B+ | 1 |
| LK Cokiono 4WD motor driver shield | 1 |
| Four-wheel-drive RC car chassis | 1 |
| DC motors | 4 |
| Nintendo Wii Remote | 1 |
| Suitable Raspberry Pi and motor power supplies | As required |
| Jumper wires and mounting accessories | As required |

The original prototype does not use ultrasonic sensors for navigation. Obstacle detection is intended for later development.

## Software

- Raspberry Pi OS or a compatible Linux distribution
- Python 3
- GPIO Zero (`gpiozero`)
- CWiid (`cwiid` Python module)
- Bluetooth support

## Project Structure

```text
TerraCore/
├── src/
│   ├── directions.py
│   └── remote_control.py
└── README.md
```

- `directions.py` defines the motor GPIO assignments and movement functions.
- `remote_control.py` connects to the Wii Remote, reads button states, and dispatches movement commands.

## GPIO Assignments

The Python source uses BCM GPIO numbering. Physical pin numbers refer to the Raspberry Pi's 40-pin header.

| Motor | Forward GPIO | Physical pin | Backward GPIO | Physical pin |
| --- | ---: | ---: | ---: | ---: |
| Front left | 17 | 11 | 27 | 13 |
| Rear left | 6 | 31 | 5 | 29 |
| Front right | 23 | 16 | 22 | 15 |
| Rear right | 12 | 32 | 13 | 33 |

The forward and backward GPIO columns correspond to the arguments passed to `gpiozero.Motor`. The higher-level movement methods intentionally reverse motor commands to compensate for the original wiring polarity.

Connect the motors through the motor driver. Verify the shield's terminal assignments, voltage requirements, logic compatibility, enable configuration, and grounding before applying power. Never connect a DC motor directly to a Raspberry Pi GPIO pin.

## Installation

Clone the prototype branch on your Raspberry Pi:

```bash
git clone --branch prototype https://github.com/HarrisonLabrecque/TerraCore.git
cd TerraCore
```

Install the required packages on a compatible Debian-based Raspberry Pi OS:

```bash
sudo apt update
sudo apt install python3-gpiozero python3-cwiid bluez
```

Package availability and Bluetooth compatibility depend on the operating system release. The CWiid library is a legacy dependency, and this prototype may require a compatible older software environment.

Check that the required Python modules are available:

```bash
python3 -c "import gpiozero, cwiid"
```

## Usage

1. Confirm the motor connections and place the vehicle on a stable stand with its wheels clear of the ground.
2. Ensure Bluetooth is enabled on the Raspberry Pi.
3. Start the remote control program from the repository root:

   ```bash
   python3 src/remote_control.py
   ```

4. When prompted, press and hold buttons **1** and **2** on the Wii Remote.
5. Wait for the connection confirmation.
6. Verify each directional command before operating the vehicle on the ground.

### Controls

| Wii Remote input | Vehicle action |
| --- | --- |
| D-pad Up | Move forward |
| D-pad Down | Move backward |
| D-pad Left | Turn left |
| D-pad Right | Turn right |
| Release directional buttons | Stop |
| Ctrl+C in the terminal | Interrupt the control program |

The control loop polls button states approximately every 200 milliseconds, plus processing time. The original implementation does not include an explicit disconnect watchdog or guaranteed emergency-stop procedure. Keep the motor power cutoff accessible and disconnect motor power if the connection or program fails. Do not rely on Ctrl+C as an emergency stop.

## Development Status

The v0.1.0 prototype preserves the original manual-control implementation. This branch is intended as a historical baseline for future development.

Known limitations include:

- Manual operation only.
- No automatic obstacle detection.
- No dedicated speed-control interface or closed-loop motor feedback.
- No explicit Bluetooth disconnect failsafe.
- Dependence on the legacy CWiid library.

Future development takes place separately from this prototype and is expected to introduce ultrasonic sensing, improved motor control, finite-state-machine behavior, and data logging.

## Learning Objectives

- Raspberry Pi GPIO programming and motor interfacing.
- Bluetooth-based remote control.
- Hardware and software integration in robotics.
- Motor polarity, direction control, and debugging.
- Preparation for autonomous navigation.

## Author

Harrison Labrecque

[GitHub repository](https://github.com/HarrisonLabrecque/TerraCore)
