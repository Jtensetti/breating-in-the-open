extends RefCounted
## Holds 30 frames a second on a hot or slow computer. It looks at the median and
## the slowest twentieth of the last 45 frames and gives up contact shade and crisp shadow, far shapes and sharpness, in
## that order. The player's own graphics setting is the best it ever goes back to.

const STEPS := [
	{"map": 2048, "reach": 1.0, "shape": 1.0, "scale": 1.0},
	{"map": 1024, "reach": 1.0, "shape": 1.5, "scale": 1.0},   # a finer sun map keeps this renderer's tiles too busy
	{"map": 1024, "reach": 0.7, "shape": 3.0, "scale": 0.85},
	{"map": 1024, "reach": 0.5, "shape": 4.0, "scale": 0.7},
	{"map": 1024, "reach": 0.0, "shape": 5.0, "scale": 0.6},
]
const SLOW := 0.029   # seconds; leaves 4 ms for uneven frames under 33
const LIMIT := 0.0345 # the slowest twentieth; a 60 Hz screen shows a late frame for 33.3 ms, and that is still 30 a second
const EVEN := 2       # past this step a lower one only costs looks, it does not even out the frames
const FAST := 0.019

var step := 0
var _times: Array[float] = []
var _calm := 0.0
var _rough := 0
var _patience := 64.0
var _rose := false    # the last change was upwards

## Takes one frame in seconds. True when the step changed.
func feed(dt: float) -> bool:
	_times.append(dt)
	if _times.size() < 45: return false
	_times.sort()
	var usual := _times[22]
	_rough = _rough + 1 if _times[42] > LIMIT else 0   # a loading hitch can straddle two looks
	_times.clear()
	if (usual > SLOW and step < STEPS.size() - 1) or (_rough > 2 and step < EVEN):
		step += 1
		_rough = 0
		_calm = 0.0
		# A rise that did not hold waits longer before the next try.
		_patience = minf(_patience * 2.0, 240.0) if _rose else maxf(_patience, 64.0)
		_rose = false
		return true
	_calm = _calm + usual * 45.0 if usual < FAST else 0.0
	if step == 0 or _calm < _patience: return false
	step -= 1
	_calm = 0.0
	if _rose: _patience = maxf(_patience * 0.5, 8.0)   # the last rise held, so the next one comes sooner
	_rose = true
	return true
