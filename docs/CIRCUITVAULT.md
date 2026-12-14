# CircuitVault handoff

Register the Pi as a device in CircuitVault. Use the actual positive SQLite device ID as the launch argument, for example `device_id:=7` only if the Pi has ID 7. Hardware mode publishes one JSON object per valid sensor per second even when idle. Simulation and ID zero suppress export. Inspect locally with `ros2 topic echo /terracore/circuitvault/readings`.

```json
{"device_id":7,"sensor_name":"HC-SR04 front_left","metric":"Distance","value":17.3,"unit":"cm"}
```

The schema matches [CircuitVault SensorRepository](https://github.com/HarrisonLabrecque/CircuitVault/blob/63f5e2fa20d41ab5f2c2d1e8c21a62352e0f510c/database/sensor_repository.py). A future receiver should decode msg.data, verify the registered device, validate readings and call SensorRepository.add_reading. The current repository timestamps inserts. Consider rate limiting or batching before storing continuous telemetry.

This package does not open a network server, modify CircuitVault or write its database. ROS_LOCALHOST_ONLY keeps the demo on the Pi. A future desktop integration needs a bridge or a configured ROS network. Keep drive-control access isolated from telemetry clients.

## Receiver contract

The ROS topic is `/terracore/circuitvault/readings` with message type `std_msgs/msg/String`. Parse the JSON in the data field. The left and right sensors produce separate records.

| Field | Interpretation |
| --- | --- |
| device_id | Positive integer from the destination inventory |
| sensor_name | HC-SR04 front_left or HC-SR04 front_right |
| metric | Distance |
| value | Finite numeric centimetres, rounded to two decimals |
| unit | cm |

The source emits valid sides independently. A single record cannot establish the health of the other sensor. The payload has no sample ID, timestamp or run identifier. Store receipt time separately if timing matters. Avoid deduplicating by distance because consecutive values can be identical.

## Integration checks

- [x] Both sample payloads passed the referenced Python validator.
- [ ] Confirm ID zero and simulation produce no records on a live ROS graph.
- [ ] In hardware mode with motor power disconnected, compare each valid value against the range topic multiplied by 100.
- [ ] Implement a receiver that rejects unknown devices and invalid fields before writing.
- [ ] Test storage in a disposable database, including reconnection and repeated values.

No end-to-end database write has been verified.
