# Lab 1: Emergency Braking with LiDAR

Build an emergency brake that stops the car before it hits a wall, and that does not stop for no reason while the car drives along a hallway. You may write the code with AI, but **you make the prediction, the judgment, and the choice of the next experiment yourself.**

This is an individual lab, due in week 3.

| When | What you do | Form |
| --- | --- | --- |
| By Monday evening | Study L2 and L3, solve 2 problems, submit 1 question | [prep.md](prep.md) |
| Tuesday | Discussion, review of an AI result, experiment plan, prediction | [plan.md](plan.md) |
| Friday | Build, test, compare with the prediction, change one thing and test again | [log.md](log.md) |

## Key idea

The instantaneous time to collision (iTTC) tells you, for each LiDAR beam, how many seconds remain before a collision if the car keeps its current speed.

- Let θ be the beam direction, r the range of that beam, and v the speed of the car. Along the beam, the range shrinks at v cos θ.
- Compute r ÷ (v cos θ) only for beams whose range is shrinking. The other beams cannot lead to a collision, so set them to infinity.
- Brake when the smallest value falls below a threshold τ.

If τ is small, the car brakes late. If τ is large, it stops too early or for no reason. Finding the balance is the point of this lab.

## Pass criteria

The criteria are given in this lab. The automatic test checks exactly this table.

| Criterion | Condition | Pass |
| --- | --- | --- |
| 1. Stop before the wall | Drive straight at 1, 3, and 5 m/s | 0.1 m to 1.0 m between the front bumper and the wall |
| 2. No false stops | Drive along a 2 m wide hallway at 1, 3, and 5 m/s, once in the center and once 0.5 m from the wall | No braking |
| 3. See an obstacle that blocks only part of the path | A 0.1 m wide pillar, 0.15 m to the left of the center line, at 3 m/s | 0.1 m to 1.0 m |
| 4. Handle unusual input | Ranges containing inf and nan; car at rest or in reverse | Correct decision |

The 1.0 m upper limit is there because an emergency brake that stops too early gets in the way of normal driving.

## The simulated car

| Item | Value |
| --- | --- |
| Width, length | 0.31 m, 0.58 m |
| LiDAR position | 0.18 m behind the front bumper. The range r is measured from the LiDAR |
| LiDAR | 819 beams from -135 to +135 degrees; 0 is straight ahead, left is + |
| Time between decisions | 0.01 s |
| Deceleration a, braking delay t_d | **Unknown. You measure them on Friday.** |

For Tuesday's prediction, assume a = 5 m/s² and t_d = 0.1 s.

## Setup

Use the simulator environment from week 1 (Python 3.12 or later). Move to this folder and install once. If the simulator is already installed, as in the course container, run only `pip install matplotlib pytest`.

```
pip install -r requirements.txt
```

`aeb.py` is the only file you edit. The other files run the experiments and the tests.

## Friday, step by step

**1. Build.** Fill in `update()` in `aeb.py` with AI. Put your Tuesday plan in the instruction, together with the description of the inputs and output in the file. Store the smallest time to collision in `self.ttc`, the direction of that beam in `self.beam_deg`, and the threshold in `self.threshold`, and they will appear in the graphs.

**2. Test.** A summary is printed, and the graphs are saved in `results/`.

```
python run.py wall --speed 1 3 5 --label before
python run.py corridor --speed 3 --full
```

The scenes include `wall`, `corridor`, `near-wall` (0.5 m from the wall), and `pillar`. The summary shows the speed and the gap at the moment of braking, and the direction of the beam that triggered it.

**3. Measure a and t_d.** Read from the graph how the speed falls after braking starts. If you need numbers, use the CSV files in `results/`.

**4. Compare with your prediction.** If they differ, choose one cause, change one thing, and test again.

```
python run.py wall --speed 3 --label after
python run.py --plot results/before_wall_3.csv results/after_wall_3.csv
```

**5. Run the automatic test.** It takes less than a minute.

```
python -m pytest test_aeb.py -v --tb=line
```

**6. Check in the ROS 2 simulator.** Start the simulator and the keyboard control, run the node in a new terminal, and drive toward a wall. The node uses the same `aeb.py`.

```
source /opt/ros/jazzy/setup.bash
python3 safety_node.py
```

## When you are stuck

- **If the result looks wrong,** first fill in the four lines of the help card in [log.md](log.md). Bring a graph, not your code.
- **For installation or runtime errors,** ask AI, then a classmate, then the TA. If it is not solved in 15 minutes, take the working code and continue the experiment. Write this in your log; no points are lost.

## Submit

- `aeb.py`
- One page of [log.md](log.md) and one before/after graph
- The last summary line of the automatic test

## Going further (not a pass criterion)

Run the pillar scene at 1 m/s. Does code that passes at 3 m/s also stop here? If the result is different, explain why with a sketch.

## Sources

The definition of time to collision and the ROS topics are adapted for this course from RoboRacer [Lab 2: Automatic Emergency Braking](https://github.com/f1tenth/f1tenth_lab2_template) (MIT, Copyright 2021 xLab for Safe Autonomous Systems) and the [RoboRacer course kit](https://f1tenth-coursekit.readthedocs.io/en/latest/) ([CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)). The adapted parts are shared under the same CC BY-NC-SA 4.0 license. The simulator is [f1tenth_gym](https://github.com/f1tenth/f1tenth_gym) (MIT).
