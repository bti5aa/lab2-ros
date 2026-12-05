import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint


class ArmMover(Node):

    def __init__(self):
        super().__init__('arm_mover')

        self.publisher = self.create_publisher(
            JointTrajectory,
            '/arm_controller/joint_trajectory',
            10
        )

        self.timer = self.create_timer(2.0, self.send_trajectory)
        self.sent = False

    def send_trajectory(self):
        if self.sent:
            return

        msg = JointTrajectory()
        msg.joint_names = [
            'joint1',
            'joint2',
            'joint3',
            'joint4'
        ]

        point = JointTrajectoryPoint()
        point.positions = [0.0, -0.3, 0.3, -0.2]
        point.time_from_start.sec = 3

        msg.points.append(point)

        self.publisher.publish(msg)
        self.get_logger().info('Arm movement command sent!')

        self.sent = True


def main(args=None):
    rclpy.init(args=args)
    node = ArmMover()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
