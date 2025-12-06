#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ClAuDe Example: Box with Hole
This example demonstrates how to create a box and subtract a hole from it.
"""

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector
import Part

# Create or get active document
doc = App.activeDocument()
if doc is None:
    doc = App.newDocument("BoxWithHole")

# Create main box (200mm x 150mm x 100mm)
box = Part.makeBox(200, 150, 100, Vector(0, 0, 0))
box_object = doc.addObject("Part::Feature", "Box")
box_object.Shape = box
box_object.Label = "Main Box"
box_object.ViewObject.ShapeColor = (0.7, 0.7, 0.7)

# Create hole (diameter=20mm, depth=50mm, centered)
hole_radius = 10  # 20mm diameter = 10mm radius
hole_center_x = 100  # Center of box
hole_center_y = 75
hole = Part.makeCylinder(hole_radius, 50, Vector(hole_center_x, hole_center_y, 25))

# Subtract hole from box
result = box.cut(hole)

# Update the box with the hole
box_object.Shape = result
box_object.Label = "Box with Hole"

# Recompute and fit view
doc.recompute()
if hasattr(Gui, 'SendMsgToActiveView'):
    Gui.SendMsgToActiveView("ViewFitAll")

print("Box with hole created successfully!")
