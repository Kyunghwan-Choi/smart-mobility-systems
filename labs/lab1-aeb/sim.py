"""Lab 1 simulation. You do not need to edit this file.

Runs the RoboRacer simulator (f1tenth_gym, dev-jax branch) directly, without ROS.
The car, the LiDAR, and the time step match the default settings of the ROS 2
simulator used in class.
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

DT = 0.01                # time step [s]
RESOLUTION = 0.05        # size of a map cell [m]
LIDAR_X = 0.275          # rear axle to LiDAR [m]
PARAMS = get_f1tenth_vehicle_parameters()
FRONT_X = PARAMS.collision_body_center_x + PARAMS.length / 2   # rear axle to front bumper [m]


@dataclass(frozen=True)
class Scene:
    """A straight hallway. The left end is x = 0 and the center line is y = 0."""
    title: str
    length: float
    width: float
    start_x: float                # rear axle position at the start [m]
    start_y: float = 0.0
    pillar: tuple | None = None   # center (x, y) and side length [m]
    run_length: float | None = None   # end after this distance; None: until stop or collision

    @property
    def obstacle_x(self):
        """Front face of the obstacle ahead of the car [m]."""
        return self.pillar[0] - self.pillar[2] / 2 if self.pillar else self.length


SCENES = {
    "wall": Scene("Straight toward a wall", 20.0, 2.0, 6.0),
    "corridor": Scene("Along the center of a hallway", 40.0, 2.0, 2.0, run_length=22.0),
    "near-wall": Scene("Along a hallway, 0.5 m from the wall", 40.0, 2.0, 2.0, start_y=0.5, run_length=22.0),
    "pillar": Scene("Pillar blocking part of the path", 26.0, 2.0, 6.0, pillar=(20.0, 0.15, 0.10)),
    "leaving-wall": Scene("Starting with a wall behind", 20.0, 4.0, 0.3, run_length=10.0),
    "wide-wall": Scene("Straight toward a wall in a wide space", 20.0, 4.0, 6.0),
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
    log: dict            # name -> array, same column names as the CSV from run.py
    collided: bool
    braked: bool

    @property
    def gap(self):
        """Distance left from the front bumper to the obstacle at the end [m]."""
        return float(self.log["gap_m"][-1])


def simulate(brake, scene, speed, seed=0):
    """Drive straight at the target speed; once brake returns True, brake until the car stops."""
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
        x = float(state.poses[0, 0]) - PARAMS.lr       # rear axle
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
