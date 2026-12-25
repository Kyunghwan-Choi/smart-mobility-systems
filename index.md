---
title: "Home"
---
<div class="intro">
<div>
<h1>Smart Mobility Systems</h1>
<p class="term">KAIST MO.50301, Spring 2027</p>
<p>Students build the software of a small autonomous race car, from sensing to control, on the open <a href="https://roboracer.ai/">RoboRacer</a> platform (formerly F1TENTH). The first half works in simulation; the second half moves the same software to a real car and adds energy use as a second goal beside lap time.</p>
</div>
<figure class="track">
{% include track.svg %}
<p class="readout"><span id="track-now">Speed (m/s) over one lap, by corner</span><button type="button" id="track-run" hidden>Run a lap</button></p>
<figcaption>
Racing line and speed computed for a made-up track, 72 m a lap, with the car drawn to scale. Week 11 is about finding this line, and weeks 12 to 14 about what it costs in energy.
</figcaption>
</figure>
</div>
<script src="{{ '/assets/track.js' | relative_url }}" data-src="{{ '/assets/track.json' | relative_url }}" defer></script>

<dl class="facts home-facts">
<div><dt>Lecture</dt><dd>Tue 14:30–17:30</dd></div>
<div><dt>Lab</dt><dd>Fri 13:30–16:30</dd></div>
<div><dt>Room</dt><dd>L409, Munji Campus</dd></div>
<div><dt>Instructor</dt><dd>Kyunghwan Choi, <a href="mailto:kh.choi@kaist.ac.kr">kh.choi@kaist.ac.kr</a></dd></div>
<div><dt>Office hours</dt><dd>After class or by appointment</dd></div>
</dl>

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
