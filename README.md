# TerraCore · ROS 2 Humble

**v0.3.0 in development · Raspberry Pi 4B · Hardware testing pending**

TerraCore runs a four-wheel rover through a timed driving sequence. Two front ultrasonic sensors steer the rover away from nearby objects during the forward phase. The ROS 2 node reports distances, commanded motion and sensor health, and logs each run to CSV.

This branch targets Ubuntu Server 22.04 arm64 with ROS 2 Humble. The [v0.2 Python implementation](https://github.com/HarrisonLabrecque/TerraCore/tree/4ec229264d2b67edb9ff8340b8151065fedecaa2/src) provides the original GPIO map and sequence.

## First run

1. Confirm that `src/terracore/package.xml` exists. Follow [Installation](docs/INSTALLATION.md) to build the package and run the tests.
2. Use the [operator guide](docs/USER_GUIDE.md) to run a 12-second simulation. The node starts idle and waits for a service request.
3. Before connecting motor power, review the [hardware guide](docs/HARDWARE.md) and [Pi 4B schematic](schematics/TerraCore-v0.3.pdf). Record commissioning results in the [test plan](docs/TESTING.md).

**Supervised use only.** Reverse and pivot phases have no rear or side sensing. Keep a physical power cutoff accessible. Ending a service client or SSH session does not reliably stop the rover.

## Developer reference

| Document | What it covers |
| --- | --- |
| [Software requirements](docs/SRS.md) | Observable behavior and acceptance criteria |
| [Software design](docs/SDD.md) | Control loop, state transitions and GPIO ownership |
| [ROS 2 interface](docs/ROS2_INTERFACE.md) | Node, services, topics, parameters and CSV format |
| [CircuitVault](docs/CIRCUITVAULT.md) | Telemetry format and proposed desktop receiver |
| [Roadmap](docs/ROADMAP.md) | Milestones and open decisions |
| [Changelog](CHANGELOG.md) | Changes since the Wiimote prototype |

The [editable wiring drawing](schematics/TerraCore-v0.3.svg) labels driver inputs by function. Confirm the actual shield revision before wiring. See the [licensing notice](LICENSE) for the current project status.
