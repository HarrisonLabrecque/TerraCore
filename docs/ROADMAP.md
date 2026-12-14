# Development roadmap

These milestones are proposals. Version numbers beyond v0.3.0 and release dates remain open.

## 1. Validate the ROS 2 port

- [ ] Build on the target Pi 4B and run all eleven tests with ROS available.
- [ ] Verify the driver revision, input voltage levels, power isolation and PWM behavior.
- [ ] Complete supervised tests T01–T09 and attach evidence for each applicable check.
- [ ] Record unresolved limitations and decide on a license before distributing a release.

## 2. Connect CircuitVault

- [ ] Decide whether the Pi or desktop hosts the receiver and how readings travel between them.
- [ ] Agree on measurement timestamps, device identity, storage rate and duplicate handling.
- [ ] Demonstrate a reading from each sensor in a disposable CircuitVault database.
- [ ] Verify that loss of the receiver does not affect rover control.

## 3. Evaluate motion improvements

Measure stopping distance and reversal behavior before increasing speed. Evaluate an independent watchdog and rear sensing before extending motion beyond supervised bench use. Consider wheel feedback if measured speed or distance becomes a requirement.

See [requirements](SRS.md) for the current scope and [testing](TESTING.md) for the evidence needed to assess it.
