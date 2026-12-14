# Verification and bench record

**Development snapshot** — Ten logic and mocked-driver tests passed. The ROS smoke test skipped because rclpy was unavailable. Hardware commissioning and full CircuitVault integration remain pending.

## Reproduce the checks

After [installation](INSTALLATION.md), use a sourced terminal on the Pi.

```bash
cd ~/terracore_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
export ROS_LOCALHOST_ONLY=1
python3 -m unittest discover -s src/terracore/test -v
```

Expect eleven tests in the supplied package. A skipped ROS case leaves T02 open. The driver tests use mocks. The ROS smoke test creates a simulated node and a service client. It does not operate physical motors.

## Acceptance checklist

| ID | Procedure | Expected evidence | Status |
| --- | --- | --- | --- |
| T01 | Launch with defaults | Simulation, idle, stop and no GPIO client | Logic passed, launch pending |
| T02 | Follow the [operator guide](USER_GUIDE.md), repeat start before completion, then stop | Success, refusal, success and stopped state | ROS pending |
| T03 | Simulate clear inputs, 2 s phases and 12 s runtime | Four phases then forward and backward, complete at about 12 s | Logic passed, timing pending |
| T04 | Run separate simulations with left/right metres 0.12/0.8, 0.8/0.12 and 0.12/0.12 | Right pivot, left pivot and blocked stop respectively. Unit test covers resumption | Logic passed, ROS pending |
| T05 | Test invalid simulation input with sim_left_m:=0.0. Run stale sonar and interruption tests | Start refused, stale data invalid, loop gap latched | Unit cases passed, ROS pending |
| T06 | Inspect GPIO mapping and conduct the [raised-wheel checkout](HARDWARE.md) | Correct wheel polarity and zero drive after stop | Mock passed, hardware pending |
| T07 | Compare range and status topics against CSV during simulation | 0.8 m appears as 80 cm, seven columns, blank rear | Pending |
| T08 | Complete the [handoff checks](CIRCUITVAULT.md) | Validator accepts both sides, no unintended records | Schema passed, transport pending |
| T09 | Stop the sequence, then interrupt launch with motor power isolated | Outputs low, log readable, node exits | Pending |

Never induce a process stall or disconnect the daemon with the motors powered. If motion differs from the command, isolate power and review the wiring before repeating a test.

## Copy for each bench session

| Record | Observed result |
| --- | --- |
| Date, operator, branch and commit | |
| Ubuntu release, kernel and ROS distribution | |
| Pi model, driver revision and jumper settings | |
| Motor supply and measured left/right ECHO levels | |
| Reference distance and reported left/right ranges | |
| Test IDs, expected and observed behavior | |
| Pass, fail or blocked with reason | |
| Evidence path and follow-up issue | |
