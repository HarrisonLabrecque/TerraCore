"""Exercise the real rclpy node without opening Raspberry Pi GPIO."""
import tempfile
import unittest
from unittest.mock import patch
import importlib.util


@unittest.skipUnless(importlib.util.find_spec('rclpy'), 'Requires ROS 2')
class RosTest(unittest.TestCase):
    def test_simulated_service_and_publish(self):
        import rclpy
        from std_srvs.srv import SetBool
        from terracore.node import Rover
        rclpy.init(args=[])
        self.addCleanup(rclpy.shutdown)
        with tempfile.TemporaryDirectory() as home, patch.dict('os.environ', HOME=home):
            node = Rover()
            try:
                self.assertIsNone(node.board)
                node.update()
                self.assertEqual(node.fsm.state, 'idle')
                client = node.create_client(SetBool, 'run')
                self.assertTrue(client.wait_for_service(timeout_sec=3))
                for enabled in (True, False):
                    future = client.call_async(SetBool.Request(data=enabled))
                    rclpy.spin_until_future_complete(node, future, timeout_sec=3)
                    self.assertTrue(future.done())
                    self.assertTrue(future.result().success)
                    node.update()
                    self.assertEqual(node.fsm.direction, 'forward' if enabled else 'stop')
            finally:
                node.close()
                node.destroy_node()
