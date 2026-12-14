# Run and observe the rover

## Terminal A · simulated sequence

After [building the package](INSTALLATION.md), launch the simulated node. Keep just one rover node running. Two instances in the same namespace could both respond to requests.

```bash
source /opt/ros/humble/setup.bash
source ~/terracore_ws/install/setup.bash
export ROS_LOCALHOST_ONLY=1
ros2 launch terracore rover.launch.py hardware:=false phase_s:=2.0 runtime_s:=12.0
```

## Terminal B · control and observation

The default launch is simulated and starts idle. In a second Pi terminal run the following. Apply these environment settings to every terminal that communicates with the rover.

```bash
source /opt/ros/humble/setup.bash
source ~/terracore_ws/install/setup.bash
export ROS_LOCALHOST_ONLY=1
ros2 topic echo /terracore/status --once
ros2 service call /terracore/run std_srvs/srv/SetBool "{data: true}"
ros2 topic echo /terracore/status
```

Ctrl+C in the echo terminal only stops the display. To stop the sequence, use the service below. Ctrl+C in the launch terminal shuts down the node.

```bash
ros2 service call /terracore/run std_srvs/srv/SetBool "{data: false}"
```

For an obstacle test relaunch with `sim_left_m:=0.12 sim_right_m:=0.12`, then request a start. Expect blocked and stop. With only the left side at 0.12 m expect a right turn. Simulation distances are fixed startup inputs. Restart to change launch settings.

## Interpret the result

Check for `mode=simulation` and `state=idle` in the JSON before sending a start. The service should return success. With clear simulated inputs, the first eight seconds cover forward, backward, left and right. The next four seconds repeat forward and backward. At the deadline, expect `complete` and `stop`. A manual stop instead reports `stopped`.

```bash
ros2 topic echo /terracore/range/front_left --once
ros2 topic echo /terracore/range/front_right --once
tail -n 8 ~/.ros/terracore/simulation.csv
```

| Symptom | Next check |
| --- | --- |
| Waiting for service | Check that Terminal A is running. Compare ROS_DOMAIN_ID and ROS_LOCALHOST_ONLY across shells. Run `ros2 node list`. |
| Already running | Stop the current sequence before starting a new one. |
| Need two fresh valid ranges | Check both range topics. Invalid input appears as NaN. |
| Blocked | Both readings are at or below the threshold. Send stop before approaching the rover because it can resume. |
| Sensor fault or loop timeout | Isolate motor power, inspect logs and resolve the cause before restarting. |

For hardware, use the [bench procedure](HARDWARE.md). Changing launch parameters requires restarting the node.
