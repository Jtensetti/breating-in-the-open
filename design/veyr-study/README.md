# Veyr • Godot 4.8

Open `project.godot` in this folder and run the scene. Switch between Pibble and The Tuning Gate with Tab. Rotate the camera with the arrow keys. Space freezes the movement. Both models are created by [models.gd](models.gd). [Art direction and test image](../../docs/ART_DIRECTION.md).

The following can be run from this folder without a graphics window. The first command examines the geometry, reads both GLB files back and compares triangle count and outer dimensions with a deviation of at most one millimetre. The second starts the scene.

```sh
godot --headless --script check.gd
godot --headless --quit-after 5
```

To deliberately recreate the two static GLB files with their existing names, run `godot --headless --script check.gd -- --export-models`. This overwrites the files here and reads them back. The simple breathing and the movement of the bell take place in the presentation scene. Game rules, animation trees and collision shapes are not included. Import the files separately into a test project or use the GDScript factory. Keep the size at 1.0 and use the local ground point as the origin. No external packages or game files are required.
