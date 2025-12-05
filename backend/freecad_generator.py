import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class FreeCADScriptGenerator:
    """Generates FreeCAD Python scripts from design parameters"""
    
    def __init__(self):
        self.script_template = None
    
    def generate_script(self, parameters: Dict[str, Any], units: str = "mm") -> str:
        """
        Generate a FreeCAD Python script from design parameters.
        
        Args:
            parameters: Design parameters extracted from Claude
            units: Units to use (mm, cm, m, inches)
        
        Returns:
            FreeCAD Python script as string
        """
        
        shape_type = parameters.get("shape_type", "box").lower()
        dimensions = parameters.get("dimensions", {})
        position = parameters.get("position", {"x": 0, "y": 0, "z": 0})
        rotation = parameters.get("rotation", {"x": 0, "y": 0, "z": 0})
        color = self._normalize_color(parameters.get("color", "gray"))
        
        # Generate base script
        script = self._generate_header(units)
        
        # Generate shape creation code
        if shape_type == "cube" or shape_type == "box":
            script += self._generate_box(dimensions, position, rotation, color)
        elif shape_type == "cylinder":
            script += self._generate_cylinder(dimensions, position, rotation, color)
        elif shape_type == "sphere":
            script += self._generate_sphere(dimensions, position, rotation, color)
        elif shape_type == "cone":
            script += self._generate_cone(dimensions, position, rotation, color)
        elif shape_type == "torus":
            script += self._generate_torus(dimensions, position, rotation, color)
        else:
            # Default to box
            script += self._generate_box(dimensions, position, rotation, color)
        
        # Add features if any
        features = parameters.get("features", [])
        for feature in features:
            script += self._generate_feature(feature)
        
        # Add finalization code
        script += self._generate_footer()
        
        logger.info(f"Generated FreeCAD script for {shape_type}")
        return script
    
    def _generate_header(self, units: str) -> str:
        """Generate script header with imports and initialization"""
        return f"""#!/usr/bin/env python
# -*- coding: utf-8 -*-
\"\"\"
Auto-generated FreeCAD Script by ClAuDe CAD Copilot
This script creates a 3D design based on AI interpretation.
\"\"\"

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector
import Part

# Create or get active document
doc = App.activeDocument()
if doc is None:
    doc = App.newDocument("Design")

# Set units to {units}
App.Units.setSchema("MilliMeter" if "{units}" == "mm" else "{units}")

# Create new body in Part Design workbench
from PartDesign import Body
body = Body.Body(doc)
body.Label = "DesignBody"

"""
    
    def _generate_box(self, dimensions: Dict, position: Dict, rotation: Dict, color: tuple) -> str:
        """Generate code to create a box"""
        length = dimensions.get("length", 100)
        width = dimensions.get("width", 100)
        height = dimensions.get("height", 100)
        x = position.get("x", 0)
        y = position.get("y", 0)
        z = position.get("z", 0)
        
        return f"""# Create Box
box = Part.makeBox({length}, {width}, {height}, Vector({x}, {y}, {z}))
box_object = doc.addObject("Part::Feature", "Box")
box_object.Shape = box
box_object.Label = "Box"

# Set color
box_object.ViewObject.ShapeColor = {color}
box_object.ViewObject.Transparency = 0

"""
    
    def _generate_cylinder(self, dimensions: Dict, position: Dict, rotation: Dict, color: tuple) -> str:
        """Generate code to create a cylinder"""
        radius = dimensions.get("radius", 50)
        height = dimensions.get("height", 100)
        x = position.get("x", 0)
        y = position.get("y", 0)
        z = position.get("z", 0)
        
        return f"""# Create Cylinder
cylinder = Part.makeCylinder({radius}, {height}, Vector({x}, {y}, {z}))
cylinder_object = doc.addObject("Part::Feature", "Cylinder")
cylinder_object.Shape = cylinder
cylinder_object.Label = "Cylinder"

# Set color
cylinder_object.ViewObject.ShapeColor = {color}
cylinder_object.ViewObject.Transparency = 0

"""
    
    def _generate_sphere(self, dimensions: Dict, position: Dict, rotation: Dict, color: tuple) -> str:
        """Generate code to create a sphere"""
        radius = dimensions.get("radius", 50)
        x = position.get("x", 0)
        y = position.get("y", 0)
        z = position.get("z", 0)
        
        return f"""# Create Sphere
sphere = Part.makeSphere({radius}, Vector({x}, {y}, {z}))
sphere_object = doc.addObject("Part::Feature", "Sphere")
sphere_object.Shape = sphere
sphere_object.Label = "Sphere"

# Set color
sphere_object.ViewObject.ShapeColor = {color}
sphere_object.ViewObject.Transparency = 0

"""
    
    def _generate_cone(self, dimensions: Dict, position: Dict, rotation: Dict, color: tuple) -> str:
        """Generate code to create a cone"""
        radius = dimensions.get("radius", 50)
        height = dimensions.get("height", 100)
        x = position.get("x", 0)
        y = position.get("y", 0)
        z = position.get("z", 0)
        
        return f"""# Create Cone
cone = Part.makeCone({radius}, 0, {height}, Vector({x}, {y}, {z}))
cone_object = doc.addObject("Part::Feature", "Cone")
cone_object.Shape = cone
cone_object.Label = "Cone"

# Set color
cone_object.ViewObject.ShapeColor = {color}
cone_object.ViewObject.Transparency = 0

"""
    
    def _generate_torus(self, dimensions: Dict, position: Dict, rotation: Dict, color: tuple) -> str:
        """Generate code to create a torus"""
        major_radius = dimensions.get("major_radius", 80)
        minor_radius = dimensions.get("minor_radius", 20)
        x = position.get("x", 0)
        y = position.get("y", 0)
        z = position.get("z", 0)
        
        return f"""# Create Torus
torus = Part.makeTorus({major_radius}, {minor_radius}, Vector({x}, {y}, {z}))
torus_object = doc.addObject("Part::Feature", "Torus")
torus_object.Shape = torus
torus_object.Label = "Torus"

# Set color
torus_object.ViewObject.ShapeColor = {color}
torus_object.ViewObject.Transparency = 0

"""
    
    def _generate_feature(self, feature: Dict[str, Any]) -> str:
        """Generate code for additional features like holes, pockets, etc."""
        feature_type = feature.get("type", "").lower()
        
        if feature_type == "hole":
            return self._generate_hole(feature)
        elif feature_type == "pocket":
            return self._generate_pocket(feature)
        elif feature_type == "fillet":
            return self._generate_fillet(feature)
        elif feature_type == "chamfer":
            return self._generate_chamfer(feature)
        
        return ""
    
    def _generate_hole(self, feature: Dict) -> str:
        """Generate hole feature"""
        diameter = feature.get("diameter", 10)
        depth = feature.get("depth", 50)
        x = feature.get("x", 0)
        y = feature.get("y", 0)
        
        return f"""# Create Hole
hole_radius = {diameter / 2}
hole_pos = Vector({x}, {y}, 0)
hole = Part.makeCylinder(hole_radius, {depth}, hole_pos)
hole_object = doc.addObject("Part::Feature", "Hole")
hole_object.Shape = hole
hole_object.Label = "Hole"

"""
    
    def _generate_pocket(self, feature: Dict) -> str:
        """Generate pocket feature"""
        width = feature.get("width", 20)
        depth = feature.get("depth", 10)
        x = feature.get("x", 0)
        y = feature.get("y", 0)
        
        return f"""# Create Pocket
pocket = Part.makeBox({width}, {width}, {depth}, Vector({x}, {y}, 0))
pocket_object = doc.addObject("Part::Feature", "Pocket")
pocket_object.Shape = pocket
pocket_object.Label = "Pocket"

"""
    
    def _generate_fillet(self, feature: Dict) -> str:
        """Generate fillet feature"""
        radius = feature.get("radius", 2)
        
        return f"""# Note: Fillet operation requires edge selection in FreeCAD GUI
# Fillet radius: {radius}

"""
    
    def _generate_chamfer(self, feature: Dict) -> str:
        """Generate chamfer feature"""
        size = feature.get("size", 1)
        
        return f"""# Note: Chamfer operation requires edge selection in FreeCAD GUI
# Chamfer size: {size}

"""
    
    def _generate_footer(self) -> str:
        """Generate script footer with finalization code"""
        return """# Recompute document to update 3D view
doc.recompute()

# Fit all objects in view
if hasattr(Gui, 'SendMsgToActiveView'):
    Gui.SendMsgToActiveView("ViewFitAll")

print("Design created successfully!")
"""
    
    def _normalize_color(self, color: Any) -> tuple:
        """Convert color name or value to RGB tuple (0.0-1.0)"""
        color_map = {
            "red": (1.0, 0.0, 0.0),
            "green": (0.0, 1.0, 0.0),
            "blue": (0.0, 0.0, 1.0),
            "yellow": (1.0, 1.0, 0.0),
            "cyan": (0.0, 1.0, 1.0),
            "magenta": (1.0, 0.0, 1.0),
            "white": (1.0, 1.0, 1.0),
            "black": (0.0, 0.0, 0.0),
            "gray": (0.5, 0.5, 0.5),
            "grey": (0.5, 0.5, 0.5),
        }
        
        if isinstance(color, str):
            return color_map.get(color.lower(), (0.5, 0.5, 0.5))
        
        if isinstance(color, (list, tuple)) and len(color) == 3:
            return tuple(color)
        
        return (0.5, 0.5, 0.5)  # Default gray
