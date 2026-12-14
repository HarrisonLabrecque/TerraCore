# ROS 2 interface · /terracore/rover

One rclpy node owns the hardware, so ROS messaging delays between nodes cannot separate the motor decision from local sensor checks. The control timer runs at 20 Hz using steady time. The two sensors alternate every 80 ms. During motion, an invalid reading, a sample older than 350 ms or a control gap over 500 ms latches a stop once the loop runs. A new start request is required. Valid sonar readings are 0.02–4 m. Verify the assumed 15-degree field of view on your modules.

The default cycle is forward, backward, pivot left, pivot right, ten seconds each. It repeats for up to 600 seconds from arming. One blocked side causes a turn away during the forward phase. Both blocked sides pause that phase. The total runtime continues. Unlike v0.2, the node reevaluates avoidance on each control tick, waits for explicit start and remains available after completion. There is no odometry, mapping or Nav2 integration.

| ROS interface | Type | Purpose |
| --- | --- | --- |
| /terracore/run | std_srvs/srv/SetBool | True starts a sequence, false stops it |
| /terracore/range/front_left | sensor_msgs/msg/Range | Left distance in metres |
| /terracore/range/front_right | sensor_msgs/msg/Range | Right distance in metres |
| /terracore/status | std_msgs/msg/String | JSON mode, state, requested phase, applied direction and sensor health |
| /terracore/circuitvault/readings | std_msgs/msg/String | Opt-in JSON readings for a future receiver |

Range and status snapshots publish about once per second and on state changes. Range stamps represent report time. Invalid samples use NaN. CSV logs append under `~/.ros/terracore/` as `simulation.csv` or `hardware.csv` with Unix seconds, state, applied direction, left and right centimetres, empty rear field and status. A normal shutdown disables outputs and closes the log.

## Launch arguments

The launch file sets the namespace to `/terracore`. The executable uses relative service and topic names. Running it directly without a namespace changes those names. Restart the node to apply parameter changes.

| Parameter | Type | Default | Accepted input or effect |
| --- | --- | --- | --- |
| hardware | bool | false | true opens pigpiod on localhost port 8888 |
| device_id | int | 0 | Nonnegative, zero disables export |
| speed | float | 0.4 | Greater than 0 and at most 1, requested duty fraction |
| threshold_m | float | 0.2 | 0.02 inclusive to 4 exclusive |
| phase_s | float | 10.0 | 0.1 to 600 inclusive |
| runtime_s | float | 600.0 | Greater than 0 and at most 600 |
| sim_left_m | float | 0.8 | Fixed left range in simulation |
| sim_right_m | float | 0.8 | Fixed right range in simulation |

## Message examples

A clear forward phase reports the following JSON in the String data field.

```json
{"mode":"simulation","state":"moving","phase":"forward","direction":"forward","sensors_ok":true}
```

The phase is the scheduled action. Direction is the command chosen after avoidance, with no wheel feedback. Both range publishers use ultrasound, frame IDs `front_left_sonar` and `front_right_sonar`, and a field of view of 0.262 rad. Range and status publishers keep one sample each. The CircuitVault publisher keeps ten. See the [telemetry contract](CIRCUITVAULT.md).

The SetBool response contains success and message. A repeated start during an active run returns false. Stop requests return true even if already idle. See [service commands](USER_GUIDE.md).

## CSV header

```csv
timestamp,state,direction,distance_front_left,distance_front_right,distance_back,status
```

Missing distances are blank. Files append across sessions. Archive large logs with the node stopped.
