"""Lab 1 emergency braking: this is the only file you edit.

EmergencyBrake.update() is called once per LiDAR scan.
The tests (test_aeb.py), the experiments (run.py), and the ROS 2 node
(safety_node.py) all use this class.
"""
import numpy as np


class EmergencyBrake:
    def __init__(self):
        # Keep the values you choose here, e.g. self.threshold = ... [s]

        # Values for the graphs. Set them in update() and run.py records them.
        self.ttc = np.inf        # smallest time to collision in this scan [s]
        self.beam_deg = np.nan   # direction of that beam [deg], 0 = ahead, left +

    def update(self, ranges, angles, speed):
        """Return True if the car should brake.

        ranges: range of each beam [m], measured from the LiDAR. May contain inf or nan.
        angles: direction of each beam [rad], 0 = ahead, left +, right -. Same length as ranges.
        speed:  forward speed of the car [m/s]. Negative in reverse.
        """
        return False
