---
title: A new paper says a simulated Unitree G1 finished 91.57 percent of obstacle courses after five short motion clips
dek: The method, called DOTS, was tested in simulation. The authors have not shown the same result on a real robot in this paper.
category: ai-research
date: 2026-12-31
added: 2027-01-02
why: Humanoid walking demos often use one fixed course. This study asks whether a robot can adapt when the obstacles change size and order.
sources:
- arXiv, DOTS | https://arxiv.org/abs/2612.49972
---
Researchers from LG Electronics and KAIST posted a paper on December 31 describing DOTS, a way to teach a humanoid to cross a sequence of obstacles. The work uses a simulated Unitree G1. It has been submitted to IEEE and is not yet a peer reviewed result.

The training data were five human motion clips, totaling 23.3 seconds, retargeted to the G1. The clips show walking and single obstacle moves, each at one obstacle size. They do not show the robot moving from one obstacle to the next.

## What the simulation measured

On simulated courses with ten obstacles, including sizes and spacing not in those clips, DOTS completed 91.57 percent of runs. The authors compared it with three other methods that started from the same five clips. Those baselines had near zero success on the same courses, the paper says.

DOTS trains one whole body policy with reinforcement learning. The clips guide exploration and encourage motion that looks like the demonstrations, without forcing the robot to copy a fixed path. The authors say the policy can change a maneuver when an obstacle's shape changes, and can connect one maneuver to the next.

The paper's videos are listed at a project page. The abstract does not report a real robot trial. Until that happens, the 91.57 percent figure describes the simulator only.
