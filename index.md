---
title: "Home"
hero: relief
lead: "Build the software of a small autonomous race car, first in simulation, then on a real one."
---
<dl class="facts home-facts">
<div><dt>Term</dt><dd>KAIST, Spring 2027</dd></div>
<div><dt>Lecture</dt><dd>Tue 14:30–17:30</dd></div>
<div><dt>Lab</dt><dd>Fri 13:30–16:30</dd></div>
<div><dt>Room</dt><dd>L409, Munji Campus</dd></div>
<div><dt>Instructor</dt><dd>Kyunghwan Choi, <a href="mailto:kh.choi@kaist.ac.kr">kh.choi@kaist.ac.kr</a></dd></div>
</dl>

## About the course

Students build the software of a small autonomous race car, from sensing to control, on the open [RoboRacer](https://roboracer.ai/) platform (formerly F1TENTH). The first half works in simulation; the second half moves the same software to a real car and adds energy use as a second goal beside lap time. More in the [syllabus]({{ '/syllabus/' | relative_url }}).

## Announcements

{% capture raw %}{% include_relative announcements.md %}{% endcapture %}
{% assign items = raw | split: "
## " %}
{% if items.size > 1 %}
{% for item in items offset:1 limit:2 %}
### {{ item }}
{% endfor %}
[All announcements]({{ '/announcements/' | relative_url }})
{% else %}
No announcements yet.
{% endif %}

## Schedule {#schedule}

Tentative. Select a week number for that week's page and materials.

{% include schedule.html %}

L, T, and R are lecture, tutorial, and lab numbers in the [RoboRacer course kit](https://f1tenth-coursekit.readthedocs.io/en/latest/). Notes are provided by the instructor. The schedule may be adjusted to the academic calendar and to car availability.
