# Software requirements specification

**Scope** — TerraCore v0.3.0 is a supervised ROS 2 bench rover for a Raspberry Pi 4B. The operator starts and stops a timed sequence. A future CircuitVault receiver can consume sensor data independently of driving.

The following criteria define acceptance of this implementation. The [test plan](TESTING.md) tracks verification separately.

| ID | Requirement | Observable acceptance criterion | Test |
| --- | --- | --- | --- |
| R01 | Start safely in simulation | Default launch opens no GPIO and reports idle until armed | T01, T02 |
| R02 | Control runs explicitly | True starts with two valid ranges, repeated start fails, false stops | T02 |
| R03 | Run the four phases | Clear inputs cycle forward, backward, left and right until the runtime limit | T03 |
| R04 | Respond to forward obstructions | One blocked side turns the rover away. Both pause the phase. Clearing both resumes it | T04 |
| R05 | Reject unusable data | An invalid side prevents start. A stale or invalid range during a run stops the sequence | T05 |
| R06 | Detect timing overruns | A control gap over 0.5 s ends an active run on the next tick unless already expired | T05 |
| R07 | Drive the mapped outputs | Four motor pairs follow direction and both enables drop to zero on stop | T06 |
| R08 | Report operating state | Two range topics and JSON status reflect the current inputs and command | T07 |
| R09 | Preserve run records | Separate mode-specific CSV files contain seven columns with rear range blank | T07 |
| R10 | Support optional inventory telemetry | Export only valid sides in hardware mode with a positive device ID | T08 |
| R11 | Release resources | Normal shutdown attempts to clear outputs, cancel callbacks and close the log | T09 |

## Boundaries

The controller assumes a compatible active-high driver and two front sensors. It cannot measure actual wheel speed, detect rear obstacles or guarantee a stop if the process freezes. The software provides no path planning, odometry, remote desktop receiver or independent emergency cutoff. The operator controls power isolation.
