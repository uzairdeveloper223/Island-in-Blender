import bpy
import bmesh
import math
import random
from mathutils import Vector, Color
def clean_scene():
    if bpy.ops.object.mode_set.poll():
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in bpy.data.meshes:
        bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        bpy.data.materials.remove(block)
    for block in bpy.data.lights:
        bpy.data.lights.remove(block)
    for block in bpy.data.cameras:
        bpy.data.cameras.remove(block)
    for block in bpy.data.curves:
        bpy.data.curves.remove(block)
    for col in list(bpy.data.collections):
        if col.name != "Master Collection":
            bpy.data.collections.remove(col)
def create_collections():
    col_names = ["01_Terrain", "02_Lighthouse", "03_Nature", "04_Props", "05_Lighting_Camera"]
    cols = {}
    master = bpy.context.scene.collection
    for name in col_names:
        col = bpy.data.collections.new(name)
        master.children.link(col)
        cols[name] = col
    return cols
def get_input_socket(node, suggestions):
    for sug in suggestions:
        if sug in node.inputs:
            return node.inputs[sug]
        for socket in node.inputs:
            if sug.lower() == socket.name.lower() or sug.lower() in socket.identifier.lower():
                return socket
    return None
def add_safe_uv_sphere(segments, rings, radius, location):
    try:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=radius, location=location)
    except TypeError:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, rings=rings, radius=radius, location=location)
def get_all_fcurves(action):
    fcurves = []
    if not action:
        return fcurves
    if hasattr(action, "fcurves") and action.fcurves:
        fcurves.extend(action.fcurves)
    else:
        try:
            for layer in action.layers:
                for strip in layer.strips:
                    if hasattr(strip, "channelbag") and strip.channelbag:
                        fcurves.extend(strip.channelbag.fcurves)
                    elif hasattr(strip, "channelbags") and strip.channelbags:
                        for cb in strip.channelbags:
                            fcurves.extend(cb.fcurves)
        except Exception:
            pass
    return fcurves
def set_parent(child, parent):
    child.parent = parent
    try:
        child.matrix_parent_inverse = parent.matrix_world.inverted()
    except Exception:
        pass
def create_shader_material(name, base_color, roughness=0.5, metallic=0.0, emission=None, emission_strength=1.0, transparency=None):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    node_output = nodes.new(type='ShaderNodeOutputMaterial')
    node_output.location = (300, 0)
    node_principled = nodes.new(type='ShaderNodeBsdfPrincipled')
    node_principled.location = (0, 0)
    links.new(node_principled.outputs['BSDF'], node_output.inputs['Surface'])
    socket_base_color = get_input_socket(node_principled, ['Base Color', 'Color', 'Base_Color', 'BaseColor'])
    if socket_base_color:
        socket_base_color.default_value = base_color
    socket_roughness = get_input_socket(node_principled, ['Roughness', 'Rough'])
    if socket_roughness:
        socket_roughness.default_value = roughness
    socket_metallic = get_input_socket(node_principled, ['Metallic', 'Metal'])
    if socket_metallic:
        socket_metallic.default_value = metallic
    if emission:
        socket_emission = get_input_socket(node_principled, ['Emission Color', 'Emission', 'Emit', 'EmissionColor'])
        if socket_emission:
            socket_emission.default_value = emission
        socket_strength = get_input_socket(node_principled, ['Emission Strength', 'Emission_Strength', 'Strength'])
        if socket_strength:
            socket_strength.default_value = emission_strength
    if transparency is not None:
        socket_alpha = get_input_socket(node_principled, ['Alpha', 'Transparency'])
        if socket_alpha:
            socket_alpha.default_value = transparency
        try:
            mat.blend_method = 'BLEND'
        except AttributeError:
            pass
        try:
            mat.surface_render_method = 'BLENDED'
        except AttributeError:
            pass
        try:
            mat.shadow_method = 'HASHED'
        except AttributeError:
            pass
    return mat
def create_all_materials():
    mats = {}
    mats["Grass"] = create_shader_material("Grass", (0.18, 0.44, 0.15, 1.0), roughness=0.9)
    mats["Sand"] = create_shader_material("Sand", (0.85, 0.72, 0.45, 1.0), roughness=0.9)
    mats["Rock"] = create_shader_material("Rock", (0.35, 0.32, 0.30, 1.0), roughness=0.85)
    mats["Water"] = create_shader_material("Water", (0.05, 0.42, 0.65, 1.0), roughness=0.05, transparency=0.7)
    mats["Foam"] = create_shader_material("Foam", (0.95, 0.95, 0.95, 1.0), roughness=0.8)
    mats["LighthouseRed"] = create_shader_material("LighthouseRed", (0.75, 0.12, 0.12, 1.0), roughness=0.7)
    mats["LighthouseWhite"] = create_shader_material("LighthouseWhite", (0.90, 0.90, 0.90, 1.0), roughness=0.7)
    mats["LighthouseDark"] = create_shader_material("LighthouseDark", (0.15, 0.15, 0.15, 1.0), roughness=0.6)
    mats["LanternGlass"] = create_shader_material("LanternGlass", (0.9, 0.95, 0.98, 1.0), roughness=0.02, transparency=0.25)
    mats["LighthouseBeam"] = create_shader_material("LighthouseBeam", (1.0, 0.95, 0.7, 1.0), emission=(1.0, 0.95, 0.7, 1.0), emission_strength=8.0, transparency=0.2)
    mats["LightEmission"] = create_shader_material("LightEmission", (1.0, 0.95, 0.6, 1.0), emission=(1.0, 0.95, 0.6, 1.0), emission_strength=12.0)
    mats["WoodDark"] = create_shader_material("WoodDark", (0.28, 0.16, 0.08, 1.0), roughness=0.9)
    mats["WoodLight"] = create_shader_material("WoodLight", (0.54, 0.38, 0.22, 1.0), roughness=0.85)
    mats["Sail"] = create_shader_material("Sail", (0.92, 0.88, 0.82, 1.0), roughness=0.95)
    mats["LifebuoyRed"] = create_shader_material("LifebuoyRed", (0.85, 0.10, 0.10, 1.0), roughness=0.5)
    mats["FlowerYellow"] = create_shader_material("FlowerYellow", (0.95, 0.78, 0.05, 1.0), roughness=0.8)
    mats["FlowerRed"] = create_shader_material("FlowerRed", (0.88, 0.15, 0.35, 1.0), roughness=0.8)
    mats["FlowerBlue"] = create_shader_material("FlowerBlue", (0.15, 0.45, 0.88, 1.0), roughness=0.8)
    return mats
def get_terrain_height(terrain_obj, x, y):
    origin = Vector((x, y, 100.0))
    direction = Vector((0.0, 0.0, -1.0))
    result = terrain_obj.ray_cast(origin, direction)
    if result[0]:
        return result[1].z
    return 0.0
def create_island_terrain(collection, mats):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=80, size=55.0)
    terrain_obj = bpy.context.active_object
    terrain_obj.name = "Procedural_Island_Terrain"
    for col in terrain_obj.users_collection:
        col.objects.unlink(terrain_obj)
    collection.objects.link(terrain_obj)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = terrain_obj.data
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        dist = math.sqrt(x**2 + y**2)
        max_radius = 26.0
        if dist < max_radius:
            factor = (1.0 - (dist / max_radius)**2)**1.6
            noise = 0.0
            noise += 2.8 * math.sin(x * 0.12) * math.cos(y * 0.12)
            noise += 1.4 * math.sin(x * 0.32 + 1.2) * math.cos(y * 0.28 + 2.5)
            noise += 0.5 * math.sin(x * 0.75) * math.cos(y * 0.75)
            height = factor * (8.5 + noise)
            if height < 0.6:
                height = 0.3 + 0.5 * height
            v.co.z = height
        else:
            v.co.z = -0.4 - (dist - max_radius) * 0.25
    terrain_obj.data.materials.append(mats["Grass"])
    terrain_obj.data.materials.append(mats["Sand"])
    terrain_obj.data.materials.append(mats["Rock"])
    for poly in me.polygons:
        z_height = poly.center.z
        z_normal = poly.normal.z
        if z_height < 0.65:
            poly.material_index = 1
        elif z_normal < 0.72 and z_height > 1.2:
            poly.material_index = 2
        else:
            poly.material_index = 0
    bpy.ops.object.shade_flat()
    tri_mod = terrain_obj.modifiers.new(name="Triangulate", type='TRIANGULATE')
    bpy.ops.object.modifier_apply(modifier="Triangulate")
    me.update()
    return terrain_obj
def create_water_plane(collection, mats, size=80.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=50, y_subdivisions=50, size=size)
    water_obj = bpy.context.active_object
    water_obj.name = "Procedural_Ocean"
    water_obj.location.z = 0.0
    for col in water_obj.users_collection:
        col.objects.unlink(water_obj)
    collection.objects.link(water_obj)
    water_obj.data.materials.append(mats["Water"])
    me = water_obj.data
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        v.co.z = 0.12 * math.sin(x * 0.45) * math.cos(y * 0.45) + 0.05 * math.sin(x * 0.8 + y * 0.5)
    bpy.ops.object.shade_flat()
    tri_mod = water_obj.modifiers.new(name="Triangulate", type='TRIANGULATE')
    bpy.ops.object.modifier_apply(modifier="Triangulate")
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=64, y_subdivisions=64, size=53.0)
    foam_obj = bpy.context.active_object
    foam_obj.name = "Coastal_Foam_Ring"
    foam_obj.location.z = 0.03
    for col in foam_obj.users_collection:
        col.objects.unlink(foam_obj)
    collection.objects.link(foam_obj)
    foam_obj.data.materials.append(mats["Foam"])
    me_foam = foam_obj.data
    for v in me_foam.vertices:
        x, y = v.co.x, v.co.y
        dist = math.sqrt(x**2 + y**2)
        if 25.5 <= dist <= 27.5:
            v.co.z = 0.05 + 0.08 * math.sin(x * 0.5) * math.cos(y * 0.5)
        else:
            v.co.z = -5.0
    bpy.ops.object.shade_flat()
    return water_obj
def create_lighthouse(collection, mats, terrain_obj):
    lx, ly = 0.0, 1.2
    lz = get_terrain_height(terrain_obj, lx, ly)
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(lx, ly, lz))
    lh_parent = bpy.context.active_object
    lh_parent.name = "Lighthouse_Group"
    for col in lh_parent.users_collection:
        col.objects.unlink(lh_parent)
    collection.objects.link(lh_parent)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=3.2, depth=2.0, location=(lx, ly, lz + 1.0))
    base_obj = bpy.context.active_object
    base_obj.name = "Lighthouse_Foundation"
    set_parent(base_obj, lh_parent)
    base_obj.data.materials.append(mats["Rock"])
    tower_heights = [2.0, 2.0, 2.0, 2.0, 2.0]
    tower_radii = [2.6, 2.3, 2.0, 1.7, 1.4, 1.1]
    current_z = lz + 2.0
    for i in range(5):
        h = tower_heights[i]
        r_bottom = tower_radii[i]
        r_top = tower_radii[i+1]
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=r_bottom, radius2=r_top, depth=h, location=(lx, ly, current_z + h/2.0))
        seg = bpy.context.active_object
        seg.name = f"Lighthouse_Tower_Seg_{i+1}"
        set_parent(seg, lh_parent)
        if i % 2 == 0:
            seg.data.materials.append(mats["LighthouseRed"])
        else:
            seg.data.materials.append(mats["LighthouseWhite"])
        current_z += h
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1.7, depth=0.3, location=(lx, ly, current_z + 0.15))
    balcony = bpy.context.active_object
    balcony.name = "Lighthouse_Balcony_Deck"
    set_parent(balcony, lh_parent)
    balcony.data.materials.append(mats["LighthouseDark"])
    rail_height = 0.8
    for j in range(12):
        angle = j * (2 * math.pi / 12)
        rx = lx + 1.55 * math.cos(angle)
        ry = ly + 1.55 * math.sin(angle)
        bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=0.04, depth=rail_height, location=(rx, ry, current_z + 0.3 + rail_height/2.0))
        post = bpy.context.active_object
        post.name = f"Lighthouse_Rail_Post_{j}"
        set_parent(post, lh_parent)
        post.data.materials.append(mats["LighthouseDark"])
    current_z += 0.3
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.0, depth=1.8, location=(lx, ly, current_z + 0.9))
    lantern = bpy.context.active_object
    lantern.name = "Lighthouse_Lantern_Frame"
    set_parent(lantern, lh_parent)
    lantern.data.materials.append(mats["LanternGlass"])
    for j in range(8):
        angle = j * (2 * math.pi / 8)
        cx = lx + 0.98 * math.cos(angle)
        cy = ly + 0.98 * math.sin(angle)
        bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=0.06, depth=1.8, location=(cx, cy, current_z + 0.9))
        col = bpy.context.active_object
        col.name = f"Lighthouse_Lantern_Col_{j}"
        set_parent(col, lh_parent)
        col.data.materials.append(mats["LighthouseDark"])
    current_z += 1.8
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.2, radius2=0.0, depth=1.2, location=(lx, ly, current_z + 0.6))
    roof = bpy.context.active_object
    roof.name = "Lighthouse_Roof"
    set_parent(roof, lh_parent)
    roof.data.materials.append(mats["LighthouseRed"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=0.03, depth=1.0, location=(lx, ly, current_z + 1.2 + 0.5))
    spire = bpy.context.active_object
    spire.name = "Lighthouse_Roof_Spire"
    set_parent(spire, lh_parent)
    spire.data.materials.append(mats["LighthouseDark"])
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, ly - 2.8, lz + 1.0))
    door = bpy.context.active_object
    door.name = "Lighthouse_Keeper_Door"
    door.scale = (0.8, 0.2, 1.3)
    set_parent(door, lh_parent)
    door.data.materials.append(mats["WoodDark"])
    add_safe_uv_sphere(segments=8, rings=8, radius=0.06, location=(lx + 0.3, ly - 2.95, lz + 1.0))
    handle = bpy.context.active_object
    handle.name = "Lighthouse_Door_Handle"
    set_parent(handle, lh_parent)
    handle.data.materials.append(mats["LighthouseDark"])
    glowing_z = current_z - 0.9
    add_safe_uv_sphere(segments=12, rings=12, radius=0.4, location=(lx, ly, glowing_z))
    glow_sphere = bpy.context.active_object
    glow_sphere.name = "Lighthouse_Glow_Bulb"
    set_parent(glow_sphere, lh_parent)
    glow_sphere.data.materials.append(mats["LightEmission"])
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(lx, ly, glowing_z))
    rot_empty = bpy.context.active_object
    rot_empty.name = "Lighthouse_Rotating_Empty"
    set_parent(rot_empty, lh_parent)
    spot_data = bpy.data.lights.new(name="Lighthouse_Spot_Data", type='SPOT')
    spot_data.color = (1.0, 0.95, 0.7)
    spot_data.energy = 8000.0
    spot_data.spot_size = math.radians(22.0)
    spot_data.spot_blend = 0.2
    spot_data.shadow_soft_size = 0.5
    spot_obj = bpy.data.objects.new(name="Lighthouse_Spot_Light", object_data=spot_data)
    collection.objects.link(spot_obj)
    spot_obj.location = (lx, ly, glowing_z)
    spot_obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    set_parent(spot_obj, rot_empty)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.2, radius2=4.5, depth=22.0, location=(lx, ly + 11.0, glowing_z), rotation=(math.radians(-90.0), 0.0, 0.0))
    beam_mesh = bpy.context.active_object
    beam_mesh.name = "Lighthouse_Visible_Light_Beam"
    set_parent(beam_mesh, rot_empty)
    beam_mesh.data.materials.append(mats["LighthouseBeam"])
    rot_empty.rotation_mode = 'XYZ'
    rot_empty.rotation_euler = (0, 0, 0)
    rot_empty.keyframe_insert(data_path="rotation_euler", frame=1)
    rot_empty.rotation_euler = (0, 0, math.radians(360))
    rot_empty.keyframe_insert(data_path="rotation_euler", frame=120)
    action = rot_empty.animation_data.action
    fcurves = get_all_fcurves(action)
    z_fcurve = None
    for fc in fcurves:
        if fc.data_path == "rotation_euler" and fc.array_index == 2:
            z_fcurve = fc
            break
    if z_fcurve:
        modifier = z_fcurve.modifiers.new(type='CYCLES')
        modifier.mode_after = 'REPEAT'
        for kp in z_fcurve.keyframe_points:
            kp.handle_left_type = 'FREE'
            kp.handle_right_type = 'FREE'
            kp.interpolation = 'LINEAR'
    return lh_parent
def create_wooden_dock(collection, mats, terrain_obj):
    px, py = 16.5, -16.5
    pz = get_terrain_height(terrain_obj, px, py)
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(px, py, pz))
    dock_parent = bpy.context.active_object
    dock_parent.name = "Wooden_Dock_Group"
    for col in dock_parent.users_collection:
        col.objects.unlink(dock_parent)
    collection.objects.link(dock_parent)
    poles_coords = [
        (px - 0.9, py - 0.9, -1.0),
        (px + 0.9, py - 0.9, -1.0),
        (px - 0.9, py + 1.8, -1.5),
        (px + 0.9, py + 1.8, -1.5)
    ]
    for i, (wx, wy, water_z) in enumerate(poles_coords):
        pole_z = get_terrain_height(terrain_obj, wx, wy)
        h = abs(pole_z - water_z) + 1.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.18, depth=h, location=(wx, wy, water_z + h/2.0))
        pole = bpy.context.active_object
        pole.name = f"Dock_Pile_{i+1}"
        set_parent(pole, dock_parent)
        pole.data.materials.append(mats["WoodDark"])
        pole.rotation_euler = (math.radians(random.uniform(-3, 3)), math.radians(random.uniform(-3, 3)), 0.0)
    plank_start = py - 1.2
    plank_count = 8
    plank_step = 0.55
    for k in range(plank_count):
        y_coord = plank_start + k * plank_step
        x_coord = px
        z_coord = get_terrain_height(terrain_obj, x_coord, y_coord) + 0.7
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x_coord, y_coord, z_coord))
        plank = bpy.context.active_object
        plank.name = f"Dock_Plank_{k+1}"
        plank.scale = (2.2, 0.45, 0.08)
        set_parent(plank, dock_parent)
        plank.data.materials.append(mats["WoodLight"])
        plank.rotation_euler = (0, 0, math.radians(random.uniform(-2, 2)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.35, depth=0.9, location=(px - 0.6, py + 1.5, pz + 1.15))
    barrel = bpy.context.active_object
    barrel.name = "Dock_Cargo_Barrel"
    set_parent(barrel, dock_parent)
    barrel.data.materials.append(mats["WoodDark"])
    bpy.ops.mesh.primitive_torus_add(align='WORLD', location=(px - 0.6, py + 1.5, pz + 1.45), major_radius=0.37, minor_radius=0.02)
    ring1 = bpy.context.active_object
    ring1.name = "Barrel_Ring_1"
    set_parent(ring1, dock_parent)
    ring1.data.materials.append(mats["LighthouseDark"])
    bpy.ops.mesh.primitive_torus_add(align='WORLD', location=(px - 0.6, py + 1.5, pz + 0.85), major_radius=0.37, minor_radius=0.02)
    ring2 = bpy.context.active_object
    ring2.name = "Barrel_Ring_2"
    set_parent(ring2, dock_parent)
    ring2.data.materials.append(mats["LighthouseDark"])
    return dock_parent
def create_sailboat(collection, mats):
    bx, by, bz = 21.0, -15.0, -0.15
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(bx, by, bz))
    boat_parent = bpy.context.active_object
    boat_parent.name = "Sailboat_Group"
    for col in boat_parent.users_collection:
        col.objects.unlink(boat_parent)
    collection.objects.link(boat_parent)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, bz + 0.35))
    hull = bpy.context.active_object
    hull.name = "Boat_Hull"
    hull.scale = (1.5, 4.0, 0.7)
    set_parent(hull, boat_parent)
    hull.data.materials.append(mats["WoodDark"])
    bm = bmesh.new()
    bm.from_mesh(hull.data)
    for v in bm.verts:
        if v.co.y > 0.8:
            v.co.x *= 0.15
            v.co.z += 0.2
    bm.to_mesh(hull.data)
    bm.free()
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, bz + 0.55))
    seat = bpy.context.active_object
    seat.name = "Boat_Bench"
    seat.scale = (1.2, 0.6, 0.1)
    set_parent(seat, boat_parent)
    seat.data.materials.append(mats["WoodLight"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.08, depth=5.5, location=(bx, by + 0.5, bz + 2.8))
    mast = bpy.context.active_object
    mast.name = "Boat_Mast"
    set_parent(mast, boat_parent)
    mast.data.materials.append(mats["WoodLight"])
    sail_mesh = bpy.data.meshes.new(name="Sail_Mesh")
    sail_obj = bpy.data.objects.new(name="Boat_Sail_Main", object_data=sail_mesh)
    collection.objects.link(sail_obj)
    set_parent(sail_obj, boat_parent)
    sail_obj.location = (bx, by + 0.5, bz + 2.8)
    verts = [
        (0.0, 0.0, 2.4),
        (0.0, -2.5, -2.2),
        (0.0, 0.0, -2.2)
    ]
    faces = [(0, 1, 2)]
    sail_mesh.from_pydata(verts, [], faces)
    sail_mesh.update()
    sail_obj.data.materials.append(mats["Sail"])
    jib_mesh = bpy.data.meshes.new(name="Jib_Mesh")
    jib_obj = bpy.data.objects.new(name="Boat_Sail_Jib", object_data=jib_mesh)
    collection.objects.link(jib_obj)
    set_parent(jib_obj, boat_parent)
    jib_obj.location = (bx, by + 0.5, bz + 2.8)
    verts_jib = [
        (0.0, 0.1, 1.8),
        (0.0, 1.8, -2.0),
        (0.0, 0.1, -2.0)
    ]
    faces_jib = [(0, 1, 2)]
    jib_mesh.from_pydata(verts_jib, [], faces_jib)
    jib_mesh.update()
    jib_obj.data.materials.append(mats["Sail"])
    bpy.ops.mesh.primitive_torus_add(align='WORLD', location=(bx - 0.85, by - 0.5, bz + 0.4), major_radius=0.3, minor_radius=0.1)
    buoy = bpy.context.active_object
    buoy.name = "Boat_Lifebuoy"
    buoy.rotation_euler = (0.0, math.radians(90.0), 0.0)
    set_parent(buoy, boat_parent)
    buoy.data.materials.append(mats["LifebuoyRed"])
    boat_parent.rotation_euler = (0, 0, math.radians(-15))
    return boat_parent
def create_stone_path(collection, mats, terrain_obj):
    start_x, start_y = 15.0, -15.0
    end_x, end_y = 0.0, 1.5
    steps = 30
    path_parent = bpy.data.objects.new(name="Stone_Path_Group", object_data=None)
    collection.objects.link(path_parent)
    for i in range(steps):
        t = i / float(steps - 1)
        x = start_x + (end_x - start_x) * t
        y = start_y + (end_y - start_y) * t
        winding = 2.4 * math.sin(t * math.pi * 2.5)
        x += winding
        z = get_terrain_height(terrain_obj, x, y)
        bpy.ops.mesh.primitive_cylinder_add(vertices=7, radius=random.uniform(0.48, 0.65), depth=0.12, location=(x, y, z + 0.02))
        stone = bpy.context.active_object
        stone.name = f"Path_Stone_{i+1}"
        set_parent(stone, path_parent)
        stone.data.materials.append(mats["Rock"])
        stone.scale = (random.uniform(0.85, 1.25), random.uniform(0.85, 1.25), 0.8)
        stone.rotation_euler = (0.0, 0.0, math.radians(random.uniform(0, 360)))
    return path_parent
def spawn_pine_tree(collection, mats, x, y, z, scale):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(x, y, z))
    tree_parent = bpy.context.active_object
    tree_parent.name = "Pine_Tree"
    tree_parent.scale = (scale, scale, scale)
    for col in tree_parent.users_collection:
        col.objects.unlink(tree_parent)
    collection.objects.link(tree_parent)
    bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.25, depth=2.0, location=(x, y, z + 1.0))
    trunk = bpy.context.active_object
    trunk.name = "Pine_Trunk"
    set_parent(trunk, tree_parent)
    trunk.data.materials.append(mats["WoodDark"])
    cone_coords = [
        (1.8, 1.5, z + 2.2),
        (1.4, 1.6, z + 3.2),
        (1.0, 1.8, z + 4.2)
    ]
    for i, (radius, depth, cz) in enumerate(cone_coords):
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=radius, radius2=0.0, depth=depth, location=(x, y, cz))
        foliage = bpy.context.active_object
        foliage.name = f"Pine_Foliage_{i+1}"
        set_parent(foliage, tree_parent)
        foliage.data.materials.append(mats["Grass"])
        foliage.rotation_euler = (0.0, 0.0, math.radians(random.uniform(0, 360)))
def spawn_palm_tree(collection, mats, x, y, z, scale):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(x, y, z))
    palm_parent = bpy.context.active_object
    palm_parent.name = "Palm_Tree"
    palm_parent.scale = (scale, scale, scale)
    for col in palm_parent.users_collection:
        col.objects.unlink(palm_parent)
    collection.objects.link(palm_parent)
    segments = 7
    seg_height = 0.8
    curr_x, curr_y, curr_z = x, y, z
    curr_rot = 0.0
    for j in range(segments):
        dx = 0.15 * math.sin(j * 0.3)
        dy = -0.15 * math.sin(j * 0.3)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.25 - (j * 0.015), depth=seg_height, location=(curr_x + dx/2.0, curr_y + dy/2.0, curr_z + seg_height/2.0))
        seg = bpy.context.active_object
        seg.name = f"Palm_Trunk_Seg_{j}"
        set_parent(seg, palm_parent)
        seg.data.materials.append(mats["WoodLight"])
        seg.rotation_euler = (math.radians(j * 3.5), math.radians(j * -3.5), 0.0)
        curr_x += dx
        curr_y += dy
        curr_z += seg_height - 0.05
    leaf_count = 6
    for k in range(leaf_count):
        angle = k * (2 * math.pi / leaf_count)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(curr_x + 0.8 * math.cos(angle), curr_y + 0.8 * math.sin(angle), curr_z + 0.3))
        leaf = bpy.context.active_object
        leaf.name = f"Palm_Leaf_{k+1}"
        leaf.scale = (1.4, 0.45, 0.05)
        set_parent(leaf, palm_parent)
        leaf.data.materials.append(mats["Grass"])
        leaf.rotation_euler = (math.radians(15), math.radians(random.uniform(-10, 10)), angle)
def create_all_vegetation(collection, mats, terrain_obj):
    pine_spots = [
        (-8.0, 8.0), (-6.0, 12.0), (-11.0, 5.0),
        (-3.0, -8.0), (-5.0, -5.0), (-8.0, -2.0),
        (5.0, 8.0), (8.0, 5.0), (7.0, 11.0),
        (9.0, -4.0), (12.0, -1.0), (10.0, -8.0)
    ]
    for x, y in pine_spots:
        z = get_terrain_height(terrain_obj, x, y)
        if z > 1.8:
            scale = random.uniform(0.75, 1.25)
            spawn_pine_tree(collection, mats, x, y, z - 0.1, scale)
    palm_spots = [
        (13.0, -14.0), (16.0, -10.0), (11.0, -16.0),
        (-14.0, -11.0), (-11.0, -15.0), (-16.0, -8.0),
        (-15.0, 12.0), (-12.0, 16.0)
    ]
    for x, y in palm_spots:
        z = get_terrain_height(terrain_obj, x, y)
        if z < 1.2:
            scale = random.uniform(0.8, 1.2)
            spawn_palm_tree(collection, mats, x, y, z - 0.15, scale)
    flower_colors = ["FlowerRed", "FlowerYellow", "FlowerBlue"]
    for i in range(120):
        fx = random.uniform(-18.0, 18.0)
        fy = random.uniform(-18.0, 18.0)
        fz = get_terrain_height(terrain_obj, fx, fy)
        if 1.0 <= fz <= 7.0:
            origin = Vector((fx, fy, 100.0))
            direction = Vector((0.0, 0.0, -1.0))
            result = terrain_obj.ray_cast(origin, direction)
            if result[0] and result[2].z > 0.8:
                if random.random() < 0.65:
                    bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=random.uniform(0.08, 0.14), depth=0.1, location=(fx, fy, fz + 0.05))
                    fl = bpy.context.active_object
                    fl.name = f"Flower_Field_{i}"
                    set_parent(fl, terrain_obj)
                    col_name = random.choice(flower_colors)
                    fl.data.materials.append(mats[col_name])
                    fl.rotation_euler = (0, 0, math.radians(random.uniform(0, 360)))
                else:
                    bpy.ops.mesh.primitive_cube_add(size=0.15, location=(fx, fy, fz + 0.1))
                    gt = bpy.context.active_object
                    gt.name = f"Grass_Tuft_{i}"
                    set_parent(gt, terrain_obj)
                    gt.scale = (random.uniform(0.4, 0.8), random.uniform(0.1, 0.3), random.uniform(1.2, 2.5))
                    gt.rotation_euler = (math.radians(random.uniform(10, 25)), 0.0, math.radians(random.uniform(0, 360)))
                    gt.data.materials.append(mats["Grass"])
def create_physics_stones(collection, mats, terrain_obj):
    physics_stones = []
    spawn_x, spawn_y = -8.0, -11.0
    for j in range(12):
        sx = spawn_x + random.uniform(-2.5, 2.5)
        sy = spawn_y + random.uniform(-2.5, 2.5)
        sz = get_terrain_height(terrain_obj, sx, sy)
        bpy.ops.mesh.primitive_cylinder_add(vertices=random.randint(5, 7), radius=random.uniform(0.35, 0.65), depth=random.uniform(0.3, 0.6), location=(sx, sy, sz + 0.15))
        stone = bpy.context.active_object
        stone.name = f"Cliff_Stone_{j+1}"
        stone.data.materials.append(mats["Rock"])
        for col in stone.users_collection:
            col.objects.unlink(stone)
        collection.objects.link(stone)
        stone.scale = (random.uniform(0.7, 1.3), random.uniform(0.7, 1.3), random.uniform(0.6, 1.2))
        stone.rotation_euler = (math.radians(random.uniform(-25, 25)), math.radians(random.uniform(-25, 25)), math.radians(random.uniform(0, 360)))
        physics_stones.append(stone)
    return physics_stones
def setup_lighting_and_camera(collection, terrain_obj):
    sun_data = bpy.data.lights.new(name="Golden_Sunset_Sun_Data", type='SUN')
    sun_data.color = (1.0, 0.72, 0.45)
    sun_data.energy = 5.5
    sun_data.angle = math.radians(8.0)
    sun_obj = bpy.data.objects.new(name="Main_Sunset_Sun", object_data=sun_data)
    collection.objects.link(sun_obj)
    sun_obj.location = (20.0, -20.0, 25.0)
    sun_obj.rotation_euler = (math.radians(62.0), math.radians(15.0), math.radians(-35.0))
    fill_data = bpy.data.lights.new(name="Twilight_Ambient_Fill_Data", type='SUN')
    fill_data.color = (0.2, 0.35, 0.6)
    fill_data.energy = 0.6
    fill_obj = bpy.data.objects.new(name="Twilight_Ambient_Fill", object_data=fill_data)
    collection.objects.link(fill_obj)
    fill_obj.location = (-15.0, 15.0, 25.0)
    fill_obj.rotation_euler = (math.radians(-45.0), 0.0, math.radians(45.0))
    cam_data = bpy.data.cameras.new(name="Scenic_Camera_Data")
    cam_obj = bpy.data.objects.new(name="Scenic_Camera", object_data=cam_data)
    collection.objects.link(cam_obj)
    cam_data.lens = 45.0
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.frame_end = 360
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0.0, 1.2, 10.0))
    cam_target = bpy.context.active_object
    cam_target.name = "Camera_Target"
    for col in cam_target.users_collection:
        col.objects.unlink(cam_target)
    collection.objects.link(cam_target)
    track_to = cam_obj.constraints.new(type='TRACK_TO')
    track_to.target = cam_target
    track_to.track_axis = 'TRACK_NEGATIVE_Z'
    track_to.up_axis = 'UP_Y'
    cam_target.location = (0.0, 1.2, 10.0)
    cam_target.keyframe_insert(data_path="location", frame=1)
    cam_target.keyframe_insert(data_path="location", frame=168)
    cam_target.location = (21.0, -15.0, 2.5)
    cam_target.keyframe_insert(data_path="location", frame=198)
    cam_target.keyframe_insert(data_path="location", frame=360)
    for f in range(1, 361):
        if f <= 168:
            t = (f - 1) / 167.0
            angle = math.radians(-45.0) + t * math.radians(180.0)
            cx = 0.0 + 55.0 * math.cos(angle)
            cy = 1.2 + 55.0 * math.sin(angle)
            cz = 26.0
        elif f >= 198:
            t = (f - 198) / 162.0
            angle = math.radians(-135.0) + t * math.radians(180.0)
            cx = 21.0 + 18.0 * math.cos(angle)
            cy = -15.0 + 18.0 * math.sin(angle)
            cz = 3.0
        else:
            angle_168 = math.radians(135.0)
            x_168 = 0.0 + 55.0 * math.cos(angle_168)
            y_168 = 1.2 + 55.0 * math.sin(angle_168)
            z_168 = 26.0
            angle_198 = math.radians(-135.0)
            x_198 = 21.0 + 18.0 * math.cos(angle_198)
            y_198 = -15.0 + 18.0 * math.sin(angle_198)
            z_198 = 3.0
            t = (f - 168) / 30.0
            t_smooth = t * t * (3.0 - 2.0 * t)
            cx = x_168 + (x_198 - x_168) * t_smooth
            cy = y_168 + (y_198 - y_168) * t_smooth
            cz = z_168 + (z_198 - z_168) * t_smooth
        cam_obj.location = (cx, cy, cz)
        cam_obj.keyframe_insert(data_path="location", frame=f)
def configure_render_engine():
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        try:
            scene.render.engine = 'BLENDER_EEVEE'
        except Exception:
            pass
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.shading.type = 'MATERIAL'
    scene.world.use_nodes = True
    bg_node = scene.world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs['Color'].default_value = (0.015, 0.02, 0.04, 1.0)
        bg_node.inputs['Strength'].default_value = 0.4
def main():
    clean_scene()
    cols = create_collections()
    mats = create_all_materials()
    terrain_obj = create_island_terrain(cols["01_Terrain"], mats)
    create_water_plane(cols["01_Terrain"], mats)
    create_lighthouse(cols["02_Lighthouse"], mats, terrain_obj)
    create_wooden_dock(cols["04_Props"], mats, terrain_obj)
    create_sailboat(cols["04_Props"], mats)
    create_stone_path(cols["01_Terrain"], mats, terrain_obj)
    create_all_vegetation(cols["03_Nature"], mats, terrain_obj)
    create_physics_stones(cols["01_Terrain"], mats, terrain_obj)
    setup_lighting_and_camera(cols["05_Lighting_Camera"], terrain_obj)
    configure_render_engine()
if __name__ == "__main__":
    main()
    print("DONE")
