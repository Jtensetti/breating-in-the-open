extends RefCounted
## Visual layer only. Pass references already resolved on the separate figures.
## A rigid grip tracks its parent in local space, with no per-frame copying.


static func connect_visual(item: Node3D, anchor: Node3D, slot: Node3D) -> bool:
	if not is_instance_valid(item) or not is_instance_valid(anchor) or not is_instance_valid(slot):
		return false
	if not item.is_inside_tree() or not slot.is_inside_tree():
		return false
	if not item.is_ancestor_of(anchor) or item == slot or item.is_ancestor_of(slot):
		return false
	if slot.get_child_count() > 0 or item.top_level:
		return false
	var item_world := item.global_transform
	if is_zero_approx(item_world.basis.determinant()):
		return false
	var local_grip := item_world.affine_inverse() * anchor.global_transform
	if is_zero_approx(local_grip.basis.determinant()):
		return false
	item.reparent(slot, false)
	item.transform = local_grip.affine_inverse()
	return true


static func release_visual(item: Node3D, container: Node3D) -> bool:
	if not is_instance_valid(item) or not is_instance_valid(container):
		return false
	if not item.is_inside_tree() or not container.is_inside_tree():
		return false
	if item == container or item.is_ancestor_of(container) or item.get_parent() == container:
		return false
	if is_zero_approx(container.global_transform.basis.determinant()):
		return false
	item.reparent(container, true)
	return true
