#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ClAuDe Example: Simple Cube
This example demonstrates how to create a simple cube in FreeCAD.
"""

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector
import Part

# Create or get active document
doc = App.activeDocument()
if doc is None:
    doc = App.newDocument("SimpleCube")

# Create a cube (100mm x 100mm x 100mm)
cube = Part.makeBox(100, 100, 100)
cube_object = doc.addObject("Part::Feature", "Cube")
cube_object.Shape = cube
cube_object.Label = "Simple Cube"

# Set color (gray)
cube_object.ViewObject.ShapeColor = (0.5, 0.5, 0.5)
cube_object.ViewObject.Transparency = 0

# Recompute and fit view
doc.recompute()
if hasattr(Gui, 'SendMsgToActiveView'):
    Gui.SendMsgToActiveView("ViewFitAll")

print("Simple cube created successfully!")
