extends RefCounted
## Gallery only. All kit joints have identity rest rotation.
## Apply once per frame to a single imported figure, in seconds since spawn.
## Use time = 0 to return to the exact carrying pose.

static func pose(figure: Node3D, time: float) -> void:
    var hips := figure.find_child("Hips", true, false) as Node3D
    if not hips:
        return
    var torso := hips.get_node_or_null("Chest") as Node3D
    if not torso:
        return
    var breath := sin(time * 1.65)
    var glance := sin(time * 0.88) * (0.65 + 0.35 * cos(time * 1.65))
    var swing := sin(time * 1.05)
    var nudge := sin(time * 2.26) * sin(time * 0.47)
    torso.rotation = Vector3(0.009 * breath, 0.031 * swing, 0.016 * glance)
    torso.get_node("Head").rotation = Vector3(-0.034 * breath, 0.17 * glance, 0.025 * swing)
    var left := torso.get_node("ArmL/ForearmL") as Node3D
    var right := torso.get_node("ArmR/ForearmR") as Node3D
    left.rotation = Vector3(-0.038 * swing, 0.025 * breath, 0.01 * glance)
    right.rotation = Vector3(0.037 * swing, -0.024 * breath, -0.012 * glance)
    var grip_l := left.get_node("HandL/GripL") as Node3D
    var grip_r := right.get_node("HandR/GripR") as Node3D
    if grip_r.has_node("WeaverStaff/Plumb"):
        grip_r.rotation.z = 0.062 * glance
        var staff := grip_r.get_node("WeaverStaff") as Node3D
        # The plumb bob follows the local vertical of the unanimated model.
        staff.get_node("Plumb").basis = (torso.basis * right.basis * grip_r.basis).inverse()
    if grip_l.has_node("WayShield"):
        grip_l.rotation.y = -0.12 * glance
        right.rotation.x += 0.058 * breath
    if torso.has_node("SailL") and torso.has_node("SailR"):
        torso.get_node("SailL").rotation.z = 0.071 * nudge
        torso.get_node("SailR").rotation.z = -0.071 * nudge
    if torso.has_node("Basket"):
        right.rotation.x += 0.08 * breath
        for index in 3:
            var flask := hips.get_node_or_null("Flask" + str(index)) as Node3D
            if flask:
                flask.rotation.z = 0.058 * sin(time * (1.51 + index * 0.077))
    if grip_l.has_node("Spanner"):
        left.rotation.x -= 0.14 * nudge
    if grip_r.has_node("RedLantern"):
        grip_r.rotation.z = 0.085 * glance
        grip_l.rotation.x = -left.rotation.x - torso.rotation.x
    if grip_l.has_node("CityKeys") or grip_l.has_node("Doorknocker"):
        grip_l.rotation.y = 0.23 * nudge
    if torso.has_node("Crow"):
        torso.get_node("Crow").rotation.y = 0.25 * sin(time * 2.11) + 0.26 * glance
    if grip_l.has_node("Quill"):
        grip_l.rotation.z = 0.11 * sin(time * 5.2) * swing
    if torso.has_node("ScarfTail"):
        torso.get_node("ScarfTail").rotation.y = 0.12 * nudge
