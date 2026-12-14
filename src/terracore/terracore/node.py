"""TerraCore ROS 2 Humble adapter."""
import csv
import json
from pathlib import Path
import time

import rclpy
from rclpy.clock import Clock, ClockType
from rclpy.node import Node
from sensor_msgs.msg import Range
from std_msgs.msg import String
from std_srvs.srv import SetBool

from .board import Board
from .core import SIDES, Sequence, reading, valid


class Rover(Node):
    def __init__(self):
        super().__init__('rover')
        self.board = self.file = None
        self.clock_steady = Clock(clock_type=ClockType.STEADY_TIME)
        get = lambda key, value: self.declare_parameter(key, value).value
        self.hardware = get('hardware', False)
        self.device = get('device_id', 0)
        self.speed = get('speed', 0.4)
        self.sim = get('sim_left_m', 0.8), get('sim_right_m', 0.8)
        self.fsm = Sequence(get('phase_s', 10.0), get('runtime_s', 600.0),
                            get('threshold_m', 0.2))
        if not 0 < self.speed <= 1 or self.device < 0:
            raise ValueError('Check speed and device_id')
        self.ranges = [self.create_publisher(Range, 'range/' + s, 1) for s in SIDES]
        self.status = self.create_publisher(String, 'status', 1)
        self.export = self.create_publisher(String, 'circuitvault/readings', 10)
        self.create_service(SetBool, 'run', self.run)
        self.previous = None
        self.report_at = 0.
        self.mode = 'hardware' if self.hardware else 'simulation'
        path = Path.home() / '.ros' / 'terracore' / (self.mode + '.csv')
        path.parent.mkdir(parents=True, exist_ok=True)
        self.file = path.open('a', newline='', encoding='utf8')
        self.writer = csv.writer(self.file)
        if self.file.tell() == 0:
            self.writer.writerow(['timestamp', 'state', 'direction', 'distance_front_left',
                                  'distance_front_right', 'distance_back', 'status'])
        try:
            if self.hardware:
                self.board = Board(self.speed)
                self.create_timer(0.08, self.board.ping, clock=self.clock_steady)
            self.create_timer(0.05, self.update, clock=self.clock_steady)
            self.get_logger().info(f'{self.mode} idle, logging to {path}')
        except BaseException:
            self.close()
            raise

    def distances(self):
        return self.board.distances() if self.board else self.sim

    def run(self, request, response):
        if not request.data:
            self.fsm.stop()
            if self.board:
                self.board.drive('stop')
            response.success, response.message = True, 'Stopped'
        elif not all(map(valid, self.distances())):
            response.success, response.message = False, 'Need two fresh valid ranges'
        elif self.fsm.start(time.monotonic()):
            response.success, response.message = True, self.mode + ' sequence armed'
        else:
            response.success, response.message = False, 'Already running'
        return response

    def update(self):
        now = time.monotonic()
        values = self.distances()
        action = self.fsm.step(now, *values)
        if self.board:
            self.board.drive(action)
        key = self.fsm.state, self.fsm.phase, action
        heartbeat = now >= self.report_at
        if key == self.previous and not heartbeat:
            return
        self.previous = key
        stamp = self.get_clock().now().to_msg()
        if heartbeat:
            self.report_at = now + 1.
        for side, pub, metres in zip(SIDES, self.ranges, values):
            msg = Range()
            msg.header.stamp, msg.header.frame_id = stamp, side + '_sonar'
            msg.radiation_type = Range.ULTRASOUND
            msg.field_of_view = 0.262
            msg.min_range, msg.max_range = 0.02, 4.0
            msg.range = float(metres) if valid(metres) else float('nan')
            pub.publish(msg)
            if heartbeat and self.hardware and self.device and valid(metres):
                payload = reading(self.device, side, metres)
                self.export.publish(String(data=json.dumps(payload, allow_nan=False)))
        state = dict(mode=self.mode, state=key[0], phase=key[1], direction=action,
                     sensors_ok=all(map(valid, values)))
        self.status.publish(String(data=json.dumps(state)))
        cm = [round(d * 100, 2) if valid(d) else None for d in values]
        self.writer.writerow([time.time(), key[0], action, *cm, None,
                              f'{self.mode} phase={key[1]} sensors_ok={state["sensors_ok"]}'])
        self.file.flush()

    def close(self):
        if self.board:
            self.board.close()
        if self.file:
            self.file.close()


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = Rover()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node:
            try:
                node.close()
            finally:
                node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
