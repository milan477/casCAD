#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ClAuDe Example: Cylinder
This example demonstrates how to create a cylinder in FreeCAD.
"""

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector
import Part

# Create or get active document
doc = App.activeDocument()
if doc is None:
    doc = App.newDocument("CylinderExample")

# Create a cylinder (radius=50mm, height=150mm)
cylinder = Part.makeCylinder(50, 150, Vector(0, 0, 0))
cylinder_object = doc.addObject("Part::Feature", "Cylinder")
cylinder_object.Shape = cylinder
cylinder_object.Label = "Example Cylinder"

# Set color (blue)
cylinder_object.ViewObject.ShapeColor = (0.0, 0.0, 1.0)
cylinder_object.ViewObject.Transparency = 0

# Recompute and fit view
doc.recompute()
if hasattr(Gui, 'SendMsgToActiveView'):
    Gui.SendMsgToActiveView("ViewFitAll")

print("Cylinder created successfully!")
