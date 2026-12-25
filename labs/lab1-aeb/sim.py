"""Lab 1 시뮬레이션. 고칠 필요가 없습니다.

RoboRacer 시뮬레이터(f1tenth_gym, dev-jax 브랜치)를 ROS 없이 직접 실행합니다.
차, 라이다, 계산 간격은 수업에서 쓰는 ROS 2 시뮬레이터의 기본 설정과 같습니다.
"""
import os
import warnings
from dataclasses import dataclass

os.environ.setdefault("JAX_PLATFORMS", "cpu")

import numpy as np

from f1tenth_gym.envs import F110Env
from f1tenth_gym.envs.dynamic_models import DynamicModel, get_f1tenth_vehicle_parameters
from f1tenth_gym.envs.env_config import (ControlConfig, EnvConfig, LoopCounterMode,
                                         ObservationConfig, ResetConfig, SimulationConfig)
from f1tenth_gym.envs.lidar import LiDARConfig
from f1tenth_gym.envs.observation import ObservationType
from f1tenth_gym.envs.reset import ResetStrategy
from f1tenth_gym.envs.track import Track
from f1tenth_gym.envs.track.track import TrackSpec

DT = 0.01                # 계산 간격 [s]
RESOLUTION = 0.05        # 지도 한 칸 [m]
LIDAR_X = 0.275          # 뒷바퀴 축에서 라이다까지 [m]
PARAMS = get_f1tenth_vehicle_parameters()
FRONT_X = PARAMS.collision_body_center_x + PARAMS.length / 2   # 뒷바퀴 축에서 앞범퍼까지 [m]


@dataclass(frozen=True)
class Scene:
    """길이 length, 폭 width인 직선 복도. 왼쪽 끝이 x = 0, 가운데가 y = 0."""
    title: str
    length: float
    width: float
    start_x: float                # 출발할 때 뒷바퀴 축의 위치 [m]
    start_y: float = 0.0
    pillar: tuple | None = None   # 기둥 중심 (x, y)와 한 변 (m)
    run_length: float | None = None   # 이만큼 달리면 종료. None이면 멈추거나 부딪힐 때까지

    @property
    def obstacle_x(self):
        """차가 달려가는 쪽에 있는 장애물의 앞면 [m]."""
        return self.pillar[0] - self.pillar[2] / 2 if self.pillar else self.length


SCENES = {
    "wall": Scene("벽으로 직진", 20.0, 2.0, 6.0),
    "corridor": Scene("복도 가운데로 주행", 40.0, 2.0, 2.0, run_length=22.0),
    "near-wall": Scene("벽에서 0.5 m 떨어져 주행", 40.0, 2.0, 2.0, start_y=0.5, run_length=22.0),
    "pillar": Scene("차 앞을 일부만 막은 기둥", 26.0, 2.0, 6.0, pillar=(20.0, 0.15, 0.10)),
    "leaving-wall": Scene("벽을 등지고 출발", 20.0, 4.0, 0.3, run_length=10.0),
    "wide-wall": Scene("넓은 곳에서 벽으로 직진", 20.0, 4.0, 6.0),
}


def make_track(scene):
    margin = 1.0
    nx = round((scene.length + 2 * margin) / RESOLUTION)
    ny = round((scene.width + 2 * margin) / RESOLUTION)
    x = (np.arange(nx) + 0.5) * RESOLUTION - margin
    y = (np.arange(ny) + 0.5) * RESOLUTION - margin - scene.width / 2
    xx, yy = np.meshgrid(x, y)
    free = (xx > 0) & (xx < scene.length) & (np.abs(yy) < scene.width / 2)
    if scene.pillar:
        px, py, size = scene.pillar
        free &= ~((np.abs(xx - px) < size / 2) & (np.abs(yy - py) < size / 2))
    spec = TrackSpec(name="lab1", image=None, resolution=RESOLUTION,
                     origin=(-margin, -margin - scene.width / 2, 0.0))
    return Track(spec=spec, occupancy_map=np.where(free, 255.0, 0.0).astype(np.float32))


@dataclass
class Result:
    scene: Scene
    speed: float
    log: dict            # 이름 -> 배열. 열 이름은 run.py가 저장하는 CSV와 같다.
    collided: bool
    braked: bool

    @property
    def gap(self):
        """끝났을 때 앞범퍼에서 장애물까지 남은 거리 [m]."""
        return float(self.log["gap_m"][-1])


def simulate(brake, scene, speed, seed=0):
    """목표 속도 speed로 직진하다가 brake가 True를 내면 멈출 때까지 제동한다."""
    scene = SCENES[scene] if isinstance(scene, str) else scene
    lidar = LiDARConfig(num_beams=819, range_min=0.05, range_max=25.0,
                        angle_min=np.deg2rad(-135.0), angle_max=np.deg2rad(135.0),
                        noise_std=0.01, base_link_to_lidar_tf=(LIDAR_X, 0.0, 0.0))
    config = EnvConfig(
        map_name=make_track(scene), params=PARAMS, num_agents=1, lidar_config=lidar,
        control_config=ControlConfig(),
        simulation_config=SimulationConfig(timestep=DT, integrator_timestep=DT,
                                           dynamics_model=DynamicModel.ST,
                                           loop_counter=LoopCounterMode.FRENET_BASED,
                                           compute_frenet_frame=False, max_laps=None),
        observation_config=ObservationConfig(type=ObservationType.DEFAULT),
        reset_config=ResetConfig(strategy=ResetStrategy.MAP_RANDOM_STATIC),
        render_enabled=False)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        env = F110Env(config=config, render_mode=None)
    env.reset(seed=seed, options={
        "poses": np.array([[scene.start_x + PARAMS.lr, scene.start_y, 0.0]])})
    state = env.unwrapped.sim.state
    angles = lidar.angle_min + np.arange(lidar.num_beams) * lidar.angle_increment

    names = ("time_s", "x_m", "gap_m", "speed_mps", "command_mps", "ttc_s", "beam_deg", "brake")
    rows, braking, collided = [], False, False
    for k in range(int(60.0 / DT)):
        x = float(state.poses[0, 0]) - PARAMS.lr       # 뒷바퀴 축
        v = float(state.standard_state[0, 3])
        collided = collided or bool(state.collisions[0])
        scan = np.array(state.scans[0], dtype=float)
        if not collided:
            braking = bool(brake.update(scan, angles, v)) or braking
        command = 0.0 if braking else speed
        gap = scene.obstacle_x - (x + FRONT_X)
        rows.append((k * DT, x, gap, v, command, float(getattr(brake, "ttc", np.nan)),
                     float(getattr(brake, "beam_deg", np.nan)), float(braking)))
        stopped = braking and abs(v) < 0.01
        finished = scene.run_length is not None and x - scene.start_x >= scene.run_length
        if collided or stopped or finished:
            break
        env.step(np.array([[0.0, command]]))
        state = env.unwrapped.sim.state
    env.close()
    return Result(scene, speed, dict(zip(names, np.array(rows).T)), collided, braking)
