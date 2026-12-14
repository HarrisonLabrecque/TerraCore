"""Local pigpiod backend. Only one sonar is triggered at a time."""
import time
from contextlib import suppress
from threading import Lock

from .core import DRIVE, ENABLE, PINS, SONAR, valid


class Board:
    def __init__(self, speed):
        import pigpio
        self.speed = speed
        self.pi = pigpio.pi('127.0.0.1', 8888)
        if not self.pi.connected:
            self.pi.stop()
            raise RuntimeError('Cannot reach local pigpiod')
        self.callbacks = []
        self.lock = Lock()
        self.active = None
        self.next_side = 0
        self.samples = [(None, 0.), (None, 0.)]
        self.last = None
        try:
            for pin in ENABLE:
                self.pi.write(pin, 0)
                self.pi.set_PWM_frequency(pin, 1000)
                self.pi.set_PWM_range(pin, 255)
            self.drive('stop')
            for i, (trigger, echo) in enumerate(SONAR):
                self.pi.write(trigger, 0)
                self.pi.set_mode(echo, pigpio.INPUT)
                self.callbacks.append(self.pi.callback(
                    echo, pigpio.EITHER_EDGE,
                    lambda pin, level, tick, side=i: self.edge(side, level, tick)))
        except BaseException:
            self.close()
            raise

    def edge(self, side, level, tick):
        with self.lock:
            if self.active != side or time.monotonic() - self.sent > 0.035:
                return
            if level == 1:
                self.rise = tick
            elif level == 0 and self.rise is not None:
                metres = ((tick - self.rise) & 0xffffffff) * 0.0001715
                self.samples[side] = (metres if valid(metres) else None, self.sent)
                self.active = None

    def ping(self):
        with self.lock:
            if self.active is not None:
                self.samples[self.active] = (None, 0.)
            side = self.next_side
            self.next_side = 1 - side
            self.active, self.rise, self.sent = side, None, time.monotonic()
        self.pi.gpio_trigger(SONAR[side][0], 10, 1)

    def distances(self):
        with self.lock:
            now = time.monotonic()
            return tuple(d if now - t <= 0.35 else None for d, t in self.samples)

    def drive(self, command):
        if command == self.last:
            return
        self.last = None
        for pin in ENABLE:
            self.pi.set_PWM_dutycycle(pin, 0)
        for pair in PINS:
            for pin in pair:
                self.pi.write(pin, 0)
        if command != 'stop':
            for i, pair in enumerate(PINS):
                self.pi.write(pair[0 if DRIVE[command][i // 2] > 0 else 1], 1)
            for pin in ENABLE:
                self.pi.set_PWM_dutycycle(pin, round(255 * self.speed))
        self.last = command

    def close(self):
        for pin in (*ENABLE, *(p for pair in PINS for p in pair)):
            with suppress(Exception):
                self.pi.write(pin, 0)
        for callback in self.callbacks:
            with suppress(Exception):
                callback.cancel()
        self.pi.stop()
