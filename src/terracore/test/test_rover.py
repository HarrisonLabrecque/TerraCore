import unittest
from unittest.mock import MagicMock, patch
import time

from terracore.board import Board
from terracore.core import Sequence, reading, valid, PINS, ENABLE, SONAR


class Logic(unittest.TestCase):
    def setUp(self):
        self.f = Sequence(0.25, 2.)
        self.f.start(0.)

    def test_cycle(self):
        self.assertEqual([self.f.step(t / 4, 1, 1) for t in range(5)],
                         ['forward', 'backward', 'left', 'right', 'forward'])

    def test_avoidance(self):
        self.assertEqual(self.f.step(0, .2, 1), 'right')
        self.assertEqual(self.f.step(.05, 1, .1), 'left')
        self.assertEqual(self.f.step(.1, .1, .1), 'stop')
        self.assertEqual(self.f.step(.4, 1, 1), 'forward')

    def test_timeout(self):
        self.assertEqual(self.f.step(2, .1, .1), 'stop')
        self.assertEqual(self.f.state, 'complete')

    def test_interruption(self):
        self.assertEqual(self.f.step(.6, 1, 1), 'stop')
        self.assertEqual(self.f.state, 'loop_timeout')

    def test_invalid_latches(self):
        for value in [None, float('nan'), float('inf'), 0, 4.1]:
            self.assertFalse(valid(value))
        self.assertEqual(self.f.step(.1, 1, None), 'stop')
        self.assertEqual(self.f.step(.2, 1, 1), 'stop')
        self.assertTrue(self.f.start(.3))
        self.assertFalse(self.f.start(.4))

    def test_idle_stop(self):
        self.f.stop()
        self.assertEqual(self.f.step(.1, 1, 1), 'stop')

    def test_mapping(self):
        self.assertEqual(reading(7, 'front_right', .341),
                         dict(device_id=7, sensor_name='HC-SR04 front_right',
                              metric='Distance', unit='cm', value=34.1))
        with self.assertRaises(ValueError):
            reading(0, 'front_left', 1)

    def test_gpio_unique(self):
        self.assertEqual(len(set(sum(PINS + SONAR, ENABLE))), 14)


class Driver(unittest.TestCase):
    def setUp(self):
        with patch.dict('sys.modules', pigpio=MagicMock()):
            self.b = Board(.4)
        self.addCleanup(self.b.close)

    def test_outputs(self):
        for action, expected in [('forward', [17, 24, 22, 26]),
                                 ('backward', [18, 25, 23, 16]),
                                 ('left', [18, 25, 22, 26]),
                                 ('right', [17, 24, 23, 16]), ('stop', [])]:
            self.b.pi.reset_mock()
            self.b.drive(action)
            writes = self.b.pi.write.call_args_list
            self.assertEqual([c.args[0] for c in writes if c.args[1]], expected)
            self.assertEqual(self.b.pi.set_PWM_dutycycle.call_args.args,
                             (13, 102 if expected else 0))

    def test_sonar(self):
        b = self.b
        b.ping()
        b.edge(0, 1, 2**32 - 500)
        b.edge(0, 0, 500)
        self.assertAlmostEqual(b.distances()[0], .1715)
        b.ping()
        self.assertEqual(b.active, 1)
        b.ping()
        self.assertIsNone(b.distances()[1])
        b.samples[0] = (1, time.monotonic() - 1)
        self.assertIsNone(b.distances()[0])
