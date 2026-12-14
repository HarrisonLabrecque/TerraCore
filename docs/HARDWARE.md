# Hardware checkout

**Keep motor power disconnected during setup.** Confirm the exact driver accepts active-high PWM on both enable lines, supports 3.3 V inputs and has the correct motor supply. Share signal ground. Use voltage dividers or suitable level shifters on both 5 V HC-SR04 ECHO outputs. Never feed 5 V into Pi GPIO. Confirm the wiring on your Pi 4B even if reusing the Pi 3 drawing.

| Function | BCM GPIO in the listed order |
| --- | --- |
| Front left forward / reverse | 17 / 18 |
| Rear left forward / reverse | 24 / 25 |
| Front right forward / reverse | 22 / 23 |
| Rear right forward / reverse | 26 / 16 |
| Left / right PWM, requested 1 kHz | 12 / 13 |
| Left trigger / echo | 20 / 21 |
| Right trigger / echo | 5 / 6 |

The GPIO backend uses the Python pigpio client directly. The Ubuntu client package and the local daemon are separate dependencies. Check both on the Pi.

```bash
sudo apt install python3-pigpio
python3 -c "import pigpio"
command -v pigpiod
```

If the daemon is missing, follow the [upstream build instructions](https://github.com/joan2937/pigpio/blob/master/README) for your Pi and verify compatibility with your kernel. If no daemon is running, start a local-only instance with `sudo pigpiod -l`. Avoid running multiple daemons. Confirm connectivity before launching.

```bash
python3 -c "import pigpio; p=pigpio.pi('127.0.0.1',8888); print('Connected',p.connected); p.stop()"
ros2 launch terracore rover.launch.py hardware:=true speed:=0.2 runtime_s:=2.0
```

Check both range topics with motor power still off. Point the sensors toward a flat target at a known distance. Confirm the left and right readings change independently. A missing echo can indicate open space or a disconnected sensor. Both inhibit motion. With verified wiring, secure the chassis on a stand with all wheels clear, keep a physical power cutoff accessible and check the first two-second forward phase using the run service. Verify wheel direction before testing longer runs.

**Operating limits** — The sequence includes blind reverse and pivot motions. Front sensors cannot protect the sides or rear. The 20 cm threshold is inherited and does not guarantee stopping clearance. A blocked rover can resume when the path clears. A lost terminal or service client does not cancel motion. A frozen process, power fault or lost daemon connection can leave outputs active. Use independent motor power isolation and a hardware watchdog before unattended use. This is a supervised bench sequence.

## Wiring reference

[Print the A3 drawing](../schematics/TerraCore-v0.3.pdf) or [open its SVG source](../schematics/TerraCore-v0.3.svg). The drawing assumes the original LK Cokiono 4WD shield, four DC motors, two standard 5 V HC-SR04 modules, a Pi 4B with USB-C power and a separately rated motor supply. The shield terminal order and supply ratings remain unverified.

For each ECHO line, connect the sensor through 330 Ω to a junction. Connect that junction to the Pi input and through 470 Ω to ground. The nominal junction voltage is 5 × 470 / 800 ≈ 2.94 V. Use one pair per sensor and verify the level before connecting to the Pi. See [GPIO Zero distance sensor wiring](https://gpiozero.readthedocs.io/en/stable/api_input.html#distancesensor-hc-sr04) and [Raspberry Pi GPIO documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio).

| Signal pair | Physical header pins, in order |
| --- | --- |
| Front left, rear left | 11 / 12 and 18 / 22 |
| Front right, rear right | 15 / 16 and 37 / 36 |
| PWM left / right | 32 / 33 |
| Left trigger / echo | 38 / 40 |
| Right trigger / echo | 29 / 31 |
| Sensor 5 V / common ground | 2 / 6 |

Do not run the legacy scripts alongside ROS. Record the exact driver model, jumper configuration, measured ECHO voltage and motor supply in the [test record](TESTING.md).
