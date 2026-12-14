# TerraCore changelog

## v0.3.0 — Unreleased

### Added

- ROS 2 Humble launch file, a run service, two range topics and JSON status.
- Fixed-input simulation, driver tests and a ROS service smoke test.
- Optional CircuitVault-compatible readings for a registered device ID.

### Changed

- The Raspberry Pi 4B port starts idle and requires a start request. After the run limit it waits for another request.
- Direct pigpio callbacks alternate sonar triggers. A bad range or a delayed control loop stops an active sequence when the loop processes the fault.
- During forward motion, the controller reassesses blocked sides on each tick. A two-sided blockage pauses the forward phase.
- CSV reports now include periodic snapshots and separate files for simulation and hardware.

### Pending

ROS validation on the Pi, electrical checks, physical motion tests and a CircuitVault receiver remain open.

## v0.2.0 — Standalone Python baseline

Introduced the four-phase sequence, dual front HC-SR04 inputs, side-specific PWM enables and CSV logging. See the [source snapshot](https://github.com/HarrisonLabrecque/TerraCore/tree/4ec229264d2b67edb9ff8340b8151065fedecaa2).

## v0.1.0 — Original prototype

The [Wiimote prototype](https://github.com/HarrisonLabrecque/TerraCore/tree/prototype) used Bluetooth button input and four GPIO Zero motor objects.
