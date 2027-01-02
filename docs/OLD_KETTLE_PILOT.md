# Old Kettle resident pilot

[Source and play instructions](https://github.com/Jtensetti/breating-in-the-open/blob/06b1b830e590c234815fbf905f797fd691d59e66/docs/STAGE2_RESIDENTS.md)

The December pilot has six open homes, twelve named residents and a dedicated timetable. Its roads, collision shapes, server protocol and save data belong together. The current game uses the rebuilt town and the later population simulation. The pilot is retained as a separate playable snapshot in the same history.

## Reproduce the snapshot

From a full clone, run the following in a terminal. The last command gives the pilot a separate save directory and enables Apple Silicon texture imports. Use a fresh destination.

```sh
git worktree add --detach ../veyr-kettle 06b1b830e590c234815fbf905f797fd691d59e66
cd ../veyr-kettle
python3 -c 'from pathlib import Path; p=Path("spel/project.godot"); p.write_text(p.read_text().replace("Breathing in the open", "Veyr Old Kettle").replace("import_etc2_astc=false", "import_etc2_astc=true"))'
```

Follow the desktop build instructions in that directory. Start a new traveller at Old Kettle. Talk with E and walk with X. Follow Sib Rowe from home to the loom at 05:54. One day takes 24 real minutes.
