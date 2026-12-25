---
title: "Syllabus"
sheet: true
---
<p class="lead"><a href="{{ '/files/MO50301_Syllabus_Spring2027.pdf' | relative_url }}">Download the syllabus (PDF)</a></p>

<dl class="facts">
<div><dt>L:L:C</dt><dd>3:3:4</dd></div>
<div><dt>Course type</dt><dd>Elective (Undergraduate/Graduate)</dd></div>
<div><dt>Class time</dt><dd>Tue 14:30–17:30 (lecture), Fri 13:30–16:30 (lab)</dd></div>
<div><dt>Classroom</dt><dd>L409, Munji Campus</dd></div>
<div><dt>Instructor</dt><dd>Kyunghwan Choi, <a href="mailto:kh.choi@kaist.ac.kr">kh.choi@kaist.ac.kr</a></dd></div>
<div><dt>Office hours</dt><dd>After class or by appointment</dd></div>
</dl>

## Description

Students build the software of a small autonomous race car, from sensing to control, on the open RoboRacer platform (formerly F1TENTH). The first half works in simulation; the second half moves the same software to a real car and adds energy use as a second goal beside lap time. AI tools are used throughout and can do much of the work. Engineering judgment, however, grows only through practice, so students set the goal, form their own expectation, judge the evidence, and decide what to do next.

## Learning objectives

By the end of the course, students should be able to:

- build and understand the main modules of an autonomous driving system in ROS 2: reactive driving, mapping and localization, and planning and control;
- transfer it from simulation to a real car, and measure and explain the differences;
- plan and evaluate driving that balances lap time and energy use;
- lead AI-assisted development: set goals, judge results, and decide the next step from evidence.

## Weekly format

From week 2, students study the assigned lecture or notes and submit one question by Monday evening. On Tuesday, the class discusses the questions, finds faults in AI-generated results, and plans Friday's experiment; each student submits a prediction. On Friday, students build, test, and compare the results with the prediction.

Work is individual in simulation and in teams of two or three on the real cars, up to two teams per car. The weekly topics are in the [schedule]({{ '/' | relative_url }}#schedule).

## Working with AI

Labs and the project are AI-Based; predictions and the midterm explanation are AI-Free. AI may help with the other steps, but the student decides and defends the decision. Each lab is recorded in a short log. The success criteria are given in Labs 1–3; from Lab 4 on, students set the criteria and design the experiments.

1. **Specify:** decide what the car must do and what counts as success.
2. **Predict:** write down your own expectation, with a reason, before running anything.
3. **Build:** let AI write code, but know what each part does and how you tested it.
4. **Compare:** look at the data yourself and judge whether the prediction held.
5. **Diagnose:** choose the most likely cause and the one test worth running next.

## Prerequisites

Python programming, linear algebra, and basic dynamics or feedback control. ROS 2 and Linux basics are taught in week 1; C++ and prior robotics experience are not required.

## Assessment

| Component | Weight |
|---|---|
| Labs and engineering logs | 30% |
| Midterm simulator challenge | 25% |
| Final project and race | 35% |
| Attendance and weekly questions | 10% |

**Midterm simulator challenge (individual).** This replaces a written midterm. Each student runs a time trial in simulation (10%), then explains without AI what the system does and why, and predicts the effect of a change (15%).

**Final project and race (team).** Race score (15%): lap time within an energy limit, scored against a published reference. Report on design, experiments, and interpretation (15%). Presentation with individual questions (5%).

## Course policy

The course follows KAIST rules. Sources, reused code, collaboration, and use of AI tools must be disclosed. Students must be able to explain what they built and why, and to reproduce their experiments. Students may drive the cars only after the week 9 safety check (battery, emergency stop, manual driving).

Course materials and references are listed under [Resources]({{ '/resources/' | relative_url }}).
