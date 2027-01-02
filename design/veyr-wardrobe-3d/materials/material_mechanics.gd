extends RefCounted
## Bridge from material family to existing guarded live response and contact solver.
## Does not infer chain ownership, dimensions, collision proxies or gameplay effects.
const Library = preload("library.gd")
const Live = preload("../response/live/wardrobe_live_layer.gd")
const Contact = preload("../response/wardrobe_response.gd")
var library: Library
func _init(shared: Library) -> void:
	library = shared
func register_chain(layer: Live, family: String, anchor: StringName, names: PackedStringArray,
	tip: Vector3, fitted_max_degrees: float, frequency_hz: float, tested_clearance: Callable) -> bool:
	var p := library.response_profile(family)
	if p.is_empty() or family in ["neutral","composite","eye","glass","emissive","metal","wood","ceramic"] or not tested_clearance.is_valid():
		return false
	return layer.add_chain(anchor,names,tip,fitted_max_degrees,frequency_hz,tested_clearance,false,p)
func register_contact(driver: Contact, pair: StringName, family_a: String, family_b: String,
	effective_mass_kg: float) -> bool:
	var a := library.response_profile(family_a)
	var b := library.response_profile(family_b)
	if a.is_empty() or b.is_empty() or a.contact_cue == "unresolved" or b.contact_cue == "unresolved" or family_a=="neutral" or family_b=="neutral":
		return false
	return driver.add_pair(pair,_surface(a.contact_cue),_surface(b.contact_cue),effective_mass_kg,clampf((float(a.damping)+float(b.damping))*.5,0.0,1.0))
static func _surface(cue: String) -> StringName:
	if cue == "metal": return &"metal"
	if cue == "fur": return &"fur"
	if cue in ["cloth","hair","feather","membrane"]: return &"fabric"
	return StringName(cue)
