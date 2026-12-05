
import math

# Robot dimensions in meters
BASE_HEIGHT = 0.08
L1 = 0.12
L2 = 0.15
L3 = 0.09
EE = 0.06

# Shoulder height above the ground
SHOULDER_HEIGHT = BASE_HEIGHT + L1


def forward_kinematics(joint_angles):
    """
    Input: [q1, q2, q3, q4] in radians
    Output: end-effector position (x, y, z) in meters
    """

    q1, q2, q3, q4 = joint_angles

    # Cumulative arm angles
    a2 = q2
    a3 = q2 + q3
    a4 = q2 + q3 + q4

    # Radial distance from the base axis
    r = (
        L2 * math.cos(a2)
        + L3 * math.cos(a3)
        + EE * math.cos(a4)
    )

    # Vertical position
    z = (
        SHOULDER_HEIGHT
        - L2 * math.sin(a2)
        - L3 * math.sin(a3)
        - EE * math.sin(a4)
    )

    # Convert radial distance into X and Y
    x = r * math.cos(q1)
    y = r * math.sin(q1)

    return x, y, z


def inverse_kinematics(x, y, z):
    """
    Input: target x, y, z in meters
    Output: [q1, q2, q3, q4] in radians

    Wrist is kept straight: q4 = 0.
    Returns None if the target is unreachable.
    """

    q1 = math.atan2(y, x)

    r = math.sqrt(x**2 + y**2)
    h = SHOULDER_HEIGHT - z

    # Keep wrist straight: combine L3 and end effector
    effective_L3 = L3 + EE

    distance_sq = r**2 + h**2

    cos_q3 = (
        distance_sq - L2**2 - effective_L3**2
    ) / (2 * L2 * effective_L3)

    if cos_q3 < -1.0 or cos_q3 > 1.0:
        return None

    # Elbow-down solution
    q3_standard = math.acos(cos_q3)

    q2_standard = (
        math.atan2(h, r)
        - math.atan2(
            effective_L3 * math.sin(q3_standard),
            L2 + effective_L3 * math.cos(q3_standard)
        )
    )

    # URDF joints rotate around positive Y
    q2 = q2_standard
    q3 = q3_standard

    q4 = 0.0

    return [q1, q2, q3, q4]

def cartesian_path(start, target, steps=20):
    """
    Generate a straight-line Cartesian path.

    start:  (x, y, z) in meters
    target: (x, y, z) in meters

    Returns a list of joint-angle solutions in radians.
    """

    path = []

    for i in range(1, steps + 1):

        t = i / steps

        x = start[0] + t * (target[0] - start[0])
        y = start[1] + t * (target[1] - start[1])
        z = start[2] + t * (target[2] - start[2])

        solution = inverse_kinematics(x, y, z)

        if solution is None:
            return None

        path.append(solution)

    return path
