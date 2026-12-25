"""Lab 1 자동 시험. 고치지 마세요.

  python -m pytest test_aeb.py -v
  AEB_CODE=다른파일.py python -m pytest test_aeb.py -v     다른 코드를 시험할 때

README.md의 합격 기준을 그대로 확인합니다.
"""
import os
import pathlib

import numpy as np
import pytest

import sim
from run import load_brake

HERE = pathlib.Path(__file__).resolve().parent
EmergencyBrake = load_brake(os.environ.get("AEB_CODE", HERE / "aeb.py"))
SPEEDS = (1.0, 3.0, 5.0)
GAP_MIN, GAP_MAX = 0.10, 1.00     # 정지한 뒤 앞범퍼와 장애물 사이 [m]


def check_stop(scene, speed):
    result = sim.simulate(EmergencyBrake(), scene, speed)
    assert not result.collided, f"{speed:g} m/s에서 충돌했습니다."
    assert result.braked, f"{speed:g} m/s에서 제동하지 않았습니다."
    assert result.gap >= GAP_MIN, f"{speed:g} m/s에서 여유가 {result.gap:.2f} m로 너무 짧습니다."
    assert result.gap <= GAP_MAX, f"{speed:g} m/s에서 {result.gap:.2f} m나 남기고 너무 일찍 멈췄습니다."


@pytest.mark.parametrize("speed", SPEEDS)
def test_기준1_벽_앞에서_멈춘다(speed):
    check_stop("wall", speed)


@pytest.mark.parametrize("scene", ("corridor", "near-wall"))
@pytest.mark.parametrize("speed", SPEEDS)
def test_기준2_복도에서_괜히_멈추지_않는다(scene, speed):
    result = sim.simulate(EmergencyBrake(), scene, speed)
    log = result.log
    k = int(np.argmax(log["brake"]))
    assert not result.braked, (f"{scene}, {speed:g} m/s: 부딪힐 것이 없는데 출발 {log['time_s'][k]:.1f}초 뒤 "
                               f"제동했습니다. 빔 방향 {log['beam_deg'][k]:.0f}도.")


def test_기준3_앞을_일부만_막은_기둥에도_멈춘다():
    check_stop("pillar", 3.0)


def scan(front=10.0):
    """정면에만 front [m]의 물체가 있고 나머지는 멀리 비어 있는 스캔."""
    angles = np.deg2rad(np.linspace(-135.0, 135.0, 819))
    ranges = np.full(819, 20.0)
    ranges[np.abs(angles) < np.deg2rad(5.0)] = front
    return ranges, angles


def test_기준4_잘못된_측정값이_섞여도_판단한다():
    ranges, angles = scan(front=0.3)
    ranges[::7], ranges[3::11] = np.inf, np.nan
    assert EmergencyBrake().update(ranges, angles, 3.0), "0.3 m 앞의 벽을 놓쳤습니다."
    ranges, angles = scan()
    ranges[::7], ranges[3::11] = np.inf, np.nan
    assert not EmergencyBrake().update(ranges, angles, 3.0), "빈 길에서 제동했습니다."


def test_기준4_서_있거나_후진할_때는_제동하지_않는다():
    ranges, angles = scan(front=0.3)
    for speed in (0.0, -1.0):
        assert not EmergencyBrake().update(ranges, angles, speed), f"속도 {speed:g} m/s에서 제동했습니다."
