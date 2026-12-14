"""ROS-independent behavior and telemetry conversions. Distances are metres."""
from math import isfinite

PHASES = ('forward', 'backward', 'left', 'right')
SIDES = ('front_left', 'front_right')
PINS = ((17, 18), (24, 25), (22, 23), (26, 16))
ENABLE = (12, 13)
SONAR = ((20, 21), (5, 6))
DRIVE = {'forward': (1, 1), 'backward': (-1, -1),
         'left': (-1, 1), 'right': (1, -1), 'stop': (0, 0)}


def valid(distance):
    return distance is not None and isfinite(distance) and 0.02 <= distance <= 4.0


def reading(device_id, side, metres):
    if device_id <= 0 or side not in SIDES or not valid(metres):
        raise ValueError('Invalid sensor association or measurement')
    return dict(device_id=device_id, sensor_name='HC-SR04 ' + side,
                metric='Distance', value=round(metres * 100, 2), unit='cm')


class Sequence:
    def __init__(self, phase_s=10., runtime_s=600., threshold_m=0.2):
        if not (0.1 <= phase_s <= 600 and 0 < runtime_s <= 600
                and 0.02 <= threshold_m < 4):
            raise ValueError('Invalid phase, runtime or threshold')
        self.phase_s, self.runtime_s, self.threshold = phase_s, runtime_s, threshold_m
        self.stop('idle')

    def stop(self, reason='stopped'):
        self.started = None
        self.state = reason
        self.direction = 'stop'
        self.phase = 'none'
        return self.direction

    def start(self, now):
        if self.started is not None:
            return False
        self.started = self.changed = now
        self.index = 0
        self.phase = PHASES[0]
        self.state = 'armed'
        return True

    def step(self, now, left, right):
        if self.started is None:
            return 'stop'
        if now - self.started >= self.runtime_s:
            return self.stop('complete')
        if now - self.changed > 0.5:
            return self.stop('loop_timeout')
        dt = now - self.changed
        self.changed = now
        if not (valid(left) and valid(right)):
            return self.stop('sensor_fault')
        if self.state == 'armed':
            self.remaining = self.phase_s
        elif self.state != 'blocked':
            self.remaining -= dt
        if self.remaining <= 1e-8:
            self.index = (self.index + 1) % len(PHASES)
            self.phase = PHASES[self.index]
            self.remaining = self.phase_s
        self.direction = self.phase
        self.state = 'moving'
        if self.phase == 'forward':
            l, r = left <= self.threshold, right <= self.threshold
            if l and r:
                self.state, self.direction = 'blocked', 'stop'
            elif l or r:
                self.state, self.direction = 'avoiding', 'right' if l else 'left'
        return self.direction
