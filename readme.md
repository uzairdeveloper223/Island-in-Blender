# Island

My first Blender project, I made using Python. All the animations, modeling, shading, and lighting were done entirely using Blender's Python API (`bpy`).

This project generates a beautiful, premium low-poly scenic island at sunset, complete with a striped lighthouse, dynamic water waves, a wooden coastline pier, a detailed sailboat, winding flagstone paths, pine forests, beach palm trees, and scattered flower beds.

---

## Features

* **Procedural Terrain and Shoreline**: Shaped using multi-octave trigonometric noise algorithms to form natural hills, beaches, and cliffs. Includes a styled foam layer matching the shoreline contours.
* **Tapered Striped Lighthouse**: Fully detailed base door with handle, balcony deck, handrail posts, glass lantern frame, glowing core, and a rotating spotlight with a matching volumetric light beam.
* **Winding Flagstone Path**: Raycasted dynamically to follow the exact height of the terrain mesh from the pier up to the lighthouse.
* **Vegetation and Detail Forests**: Multi-layered pine trees on grass fields, custom curved palm trees along the sand beach, and hundreds of flat grass tufts and colorful flower beds.
* **Coastal Wooden Dock and Details**: Hand-rotated support piles, custom plank decking, and props like a low-poly barrel bound with metal rings.
* **Low-Poly Sailboat**: Custom-extruded wooden hull, mast, jib and main sails, and a lifebuoy detail.
* **Golden Hour Lighting**: Dual-sun sunset lighting scheme with soft golden light casting long dramatic shadows across the landscape and twilight fill light coloring the sky.

---

## Cinematic Camera Animation

The camera follows a scripted 15-second path (360 frames @ 24fps):
1. **0s - 7s**: Orbits 180 degrees around the entire island, targeting the upper lighthouse lantern tower.
2. **7s - 8s**: Smoothly pans down to the water, transitioning the target focus from the lighthouse to the sailboat.
3. **8s - 15s**: Orbits the sailboat at a wide angle, capturing the details of the hull, mast, and sails against the low-poly waves.

---

## Repository Structure

* **`procedural_island.py`**: The complete Python script containing all geometry generation, shading, layout, and animation keyframing logic.
* **`island.blend`**: The pre-configured Blender file containing the setup, custom materials, and final render settings.

---

## How to Run

1. Open **`island.blend`** in Blender 4.2+ (or a fresh scene).
2. Switch to the **Scripting** workspace tab at the top.
3. Open or paste **`procedural_island.py`** into the Text Editor.
4. Click the **Run Script** (Play) button or press `Alt + P`.
5. Switch the viewport shading to **Material Preview** or **Rendered** mode.
6. Press the Spacebar to watch the cinematic camera orbit animation.

---

## Video Demo

[![Island Demo Video]](https://github-production-user-asset-6210df.s3.amazonaws.com/151128570/598026132-1cb2d036-59d0-43f6-9eec-87bdea2c6418.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIAVCODYLSA53PQK4ZA%2F20260526%2Fus-east-1%2Fs3%2Faws4_request&X-Amz-Date=20260526T073016Z&X-Amz-Expires=300&X-Amz-Signature=a5e9f54575c7384757bd02799e3498e9ca77a2f407ba78e855f46660c9fa544a&X-Amz-SignedHeaders=host&response-content-type=video%2Fmp40)


