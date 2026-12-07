---
name: frc-enclosures
description: Design or review robot-mounted FRC electronics cases and camera brackets, including hawk-cam. Use for case selection, enclosure DFM and cost, mounting hardware, optical alignment, cable access, or pit replacement.
---

# FRC enclosures

Design from both mating interfaces. On the robot side, identify the actual tube face, plate or extrusion, available access, and team hardware. On the device side, locate supports, connectors and the features that must hold position. If the host is unspecified, use a 1-inch-wide punched tube face as a reference installation and label it as an assumption.

When choosing a case architecture, reviewing manufacturability, or estimating cost, use [Case selection, DFM and cost](references/manufacturing.md). Base the choice on the intended quantity, available processes, assembly labor and the dimensions that control function.

- Start a general-purpose foot with two well-separated #10 clearance holes on one line, an integer multiple of 0.500 in (12.7 mm) apart. Select the span to suit the footprint and loading. Model the mating part, hardware and installation tool before claiming fit. For other hosts, clearance sizes, fastening options and team precedents, consult [FRC mounting practice](references/mounting.md).
- Give the robot mount, enclosure closure and PCB retention independent jobs. A frame bolt should clamp against a defined bearing surface. A pit crew should be able to replace the camera without opening the electronics or losing its aim. A removable foot or fixed wedge is useful when installations differ.
- For a camera, dimension the optical center and viewing direction from accessible mounting datums. Preserve that relationship through impact, cable handling and removal. For aperture design, thermal checks, service access and this board's unresolved lens location, use [Camera integration](references/camera.md).
- Match the result to the request. For a concept, identify the preferred joint and what could invalidate it. For a release, make it possible to install from the drawing and hardware callouts, and report which fits and operating checks were demonstrated in CAD or on hardware. Cite the target drawing for critical dimensions. Where season legality is in scope, use the applicable FIRST manual and updates for that season.
