"""Lab 1 긴급제동: 이 파일만 고칩니다.

EmergencyBrake.update()는 라이다가 한 번 돌 때마다 호출됩니다.
시험(test_aeb.py), 실험(run.py), ROS 2 노드(safety_node.py)가 모두 이 클래스를 씁니다.
"""
import numpy as np


class EmergencyBrake:
    def __init__(self):
        # 정할 값을 여기에 모아 둡니다. 예: self.threshold = ... [s]

        # 그래프에 그릴 값입니다. update()에서 채우면 run.py가 기록합니다.
        self.ttc = np.inf        # 이번 스캔에서 가장 작은 충돌 예상 시간 [s]
        self.beam_deg = np.nan   # 그 값을 만든 빔의 방향 [도], 정면 0, 왼쪽 +

    def update(self, ranges, angles, speed):
        """제동해야 하면 True를 돌려준다.

        ranges: 빔별 거리 [m], 라이다 중심에서 잰 값. inf나 nan이 섞일 수 있다.
        angles: 빔별 방향 [rad], 정면 0, 왼쪽 +, 오른쪽 -. ranges와 길이가 같다.
        speed:  차의 전진 속도 [m/s]. 후진이면 음수.
        """
        return False
