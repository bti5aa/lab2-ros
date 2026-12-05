
import tkinter as tk
from tkinter import messagebox
import rclpy
import math

from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

from .arm_kinematics import (
    forward_kinematics,
    inverse_kinematics,
    cartesian_path
)


class ArmGUI(Node):

    def __init__(self):
        super().__init__('arm_gui')

        self.publisher = self.create_publisher(
            JointTrajectory,
            '/arm_controller/joint_trajectory',
            10
        )

        self.joint_names = ['joint1', 'joint2', 'joint3', 'joint4']
        self.values = [0.0, 0.0, 0.0, 0.0]

        # URDF limits in radians
        self.limits = [
            (-math.pi, math.pi),
            (-2.2, 2.2),
            (-2.4, 2.4),
            (-2.0, 2.0)
        ]

        self.root = tk.Tk()
        self.root.title('ROS 2 Robotic Arm Controller')
        self.root.geometry('520x780')
        self.root.resizable(False, False)

        tk.Label(
            self.root,
            text='ROBOTIC ARM CONTROL',
            font=('Arial', 18, 'bold')
        ).pack(pady=12)

        self.scales = []
        self.labels = []

        for i, name in enumerate(self.joint_names):
            frame = tk.Frame(self.root)
            frame.pack(fill='x', padx=20, pady=4)

            label = tk.Label(
                frame,
                text=f'{name}: 0.0°',
                font=('Arial', 11)
            )
            label.pack()

            self.labels.append(label)

            slider = tk.Scale(
                frame,
                from_=math.degrees(self.limits[i][0]),
                to=math.degrees(self.limits[i][1]),
                resolution=1,
                orient='horizontal',
                length=430,
                command=lambda value, index=i:
                    self.update_joint(index, value)
            )

            slider.set(0)
            slider.pack()
            self.scales.append(slider)

        tk.Label(
            self.root,
            text='END EFFECTOR POSITION',
            font=('Arial', 13, 'bold')
        ).pack(pady=(12, 4))

        self.position_label = tk.Label(
            self.root,
            text='X: 0.00 cm\nY: 0.00 cm\nZ: 0.00 cm',
            font=('Arial', 12),
            justify='left'
        )
        self.position_label.pack()

        tk.Label(
            self.root,
            text='INVERSE KINEMATICS - TARGET POSITION',
            font=('Arial', 12, 'bold')
        ).pack(pady=(12, 5))

        target_frame = tk.Frame(self.root)
        target_frame.pack()

        self.x_entry = self.make_entry(target_frame, 'X (cm)')
        self.y_entry = self.make_entry(target_frame, 'Y (cm)')
        self.z_entry = self.make_entry(target_frame, 'Z (cm)')

        tk.Button(
            self.root,
            text='MOVE TO POSITION',
            command=self.move_to_position,
            font=('Arial', 11, 'bold'),
            width=22
        ).pack(pady=5)
        
        tk.Button(
            self.root,
            text='MOVE LINEARLY',
            command=self.move_linearly,
            font=('Arial', 11, 'bold'),
            width=22
        ).pack(pady=5)
        
        tk.Button(
            self.root,
            text='RESET ALL JOINTS',
            command=self.reset_joints,
            font=('Arial', 10, 'bold'),
            width=22
        ).pack(pady=5)

        self.status = tk.Label(
            self.root,
            text='Ready',
            font=('Arial', 10)
        )
        self.status.pack(pady=5)

        self.update_position()

        self.root.protocol('WM_DELETE_WINDOW', self.close)
        self.root.after(100, self.spin_ros)

    def make_entry(self, parent, label_text):
        frame = tk.Frame(parent)
        frame.pack(side='left', padx=8)

        tk.Label(frame, text=label_text).pack()

        entry = tk.Entry(frame, width=9, justify='center')
        entry.insert(0, '0')
        entry.pack()

        return entry

    def update_joint(self, index, value):
        self.values[index] = float(value)

        self.labels[index].config(
            text=f'{self.joint_names[index]}: {float(value):.1f}°'
        )

        self.update_position()
        self.send_trajectory()

    def update_position(self):
        angles_rad = [math.radians(v) for v in self.values]
        x, y, z = forward_kinematics(angles_rad)

        self.position_label.config(
            text=(
                f'X: {x * 100:.2f} cm\n'
                f'Y: {y * 100:.2f} cm\n'
                f'Z: {z * 100:.2f} cm'
            )
        )

    def send_trajectory(self):
        msg = JointTrajectory()
        msg.joint_names = self.joint_names

        point = JointTrajectoryPoint()
        point.positions = [math.radians(v) for v in self.values]
        point.time_from_start.sec = 2

        msg.points.append(point)
        self.publisher.publish(msg)

        self.status.config(text='Command published')

    def move_to_position(self):
        try:
            x = float(self.x_entry.get()) / 100.0
            y = float(self.y_entry.get()) / 100.0
            z = float(self.z_entry.get()) / 100.0

            solution = inverse_kinematics(x, y, z)

            if solution is None:
                messagebox.showwarning(
                    'Unreachable target',
                    'The requested position is outside the workspace.'
                )
                return

            for i, angle in enumerate(solution):
                lower, upper = self.limits[i]

                if not lower <= angle <= upper:
                    messagebox.showwarning(
                        'Joint limit exceeded',
                        f'{self.joint_names[i]} is outside its URDF limits.'
                    )
                    return

            self.values = [
                math.degrees(angle) for angle in solution
            ]

            for i, value in enumerate(self.values):
                self.scales[i].set(value)
                self.labels[i].config(
                    text=f'{self.joint_names[i]}: {value:.1f}°'
                )

            self.update_position()
            self.send_trajectory()

            self.status.config(text='IK target command published')

        except ValueError:
            messagebox.showerror(
                'Invalid input',
                'Please enter valid numbers for X, Y and Z.'
            )

    def reset_joints(self):
        self.values = [0.0, 0.0, 0.0, 0.0]

        for i, slider in enumerate(self.scales):
            slider.set(0)
            self.labels[i].config(
                text=f'{self.joint_names[i]}: 0.0°'
            )

        self.update_position()
        self.send_trajectory()

    def move_linearly(self):
        try:
            x = float(self.x_entry.get()) / 100.0
            y = float(self.y_entry.get()) / 100.0
            z = float(self.z_entry.get()) / 100.0

            start = forward_kinematics([
                math.radians(v) for v in self.values
            ])

            target = (x, y, z)

            path = cartesian_path(start, target, steps=20)

            if path is None:
                messagebox.showwarning(
                    'Invalid path',
                    'One or more Cartesian points are unreachable.'
                )
                return

            for solution in path:
                for i, angle in enumerate(solution):
                    lower, upper = self.limits[i]

                    if not lower <= angle <= upper:
                        messagebox.showwarning(
                            'Joint limit exceeded',
                            f'{self.joint_names[i]} exceeds its limit.'
                        )
                        return

            msg = JointTrajectory()
            msg.joint_names = self.joint_names

            for i, solution in enumerate(path):
                point = JointTrajectoryPoint()
                point.positions = solution
                point.time_from_start.sec = i + 1
                msg.points.append(point)

            self.publisher.publish(msg)

            self.values = [
                math.degrees(a) for a in path[-1]
            ]

            for i, value in enumerate(self.values):
                self.scales[i].set(value)
                self.labels[i].config(
                    text=f'{self.joint_names[i]}: {value:.1f}°'
                )

            self.update_position()
            self.status.config(text='Cartesian path published')

        except ValueError:
            messagebox.showerror(
                'Invalid input',
                'Enter valid X, Y and Z values.'
            )

    def spin_ros(self):
        rclpy.spin_once(self, timeout_sec=0.0)
        self.root.after(20, self.spin_ros)

    def close(self):
        self.root.destroy()

    def destroy_node(self):
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ArmGUI()

    try:
        node.root.mainloop()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
