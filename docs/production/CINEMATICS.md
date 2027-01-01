# Sequences, music and the tools proposed for them

An evaluation from 1 January 2027 of the proposal in [SENARE](../SENARE.md). Nothing was downloaded or run. The figures come from the projects' own pages and papers.

## Which moments gain from a change of camera

Plates A1 to A3 show the first seconds: eyes open under leaves, the turtle island comes into view, and the traveller stands up. That moment is made in the game itself in `spel/skript/huvud.gd`, with the same world, light and figure as play. It starts only for a new character at Kite's End, any input ends it at once, and it stays away when reduced motion is on. Someone who skips it loses nothing.

Leaders, chapters and the choice in the archive need no sequence. They happen where the traveller stands, others can walk up, and a cut would hide what may be acted upon. The world goes on for everybody, so no sequence may stop it.

## ACE-Step 1.5 · music from a model

| Question | Answer |
|---|---|
| Terms | The code is MIT. Users have asked for a licence file beside the weights, so their terms have to be settled before use |
| What it was trained on | Not settled. A third party says licensed, free and synthetic music. We have not confirmed it |
| Needs | The paper names under 4 GB of video memory for the small model. The 4B models want 12 to 20 GB. The weakest computer has 8 GB shared by everything |
| What it would give | Finished pieces as sound files |
| What it would cost | The music now follows the place, the hour and danger because it is made in code while the game runs. A file cannot do that without being cut in layers |

**Decision:** not used. It may serve as a sketchbook for melodies if the owner wants recorded pieces later. Settle the terms for the weights first, and credit it in [CREDITS](../../CREDITS.md).

## ComfyUI · pictures from a model

| Question | Answer |
|---|---|
| Terms | The core is GPL-3.0 and its desktop app is AGPL-3.0 or commercial. That binds changes to the tool, not the pictures. The terms of a picture follow the model that made it |
| Needs | Runs on Apple Silicon through PyTorch. Each model sets its own need for memory. No minimum is published for 8 GB |
| What it would give | Concept images, or flat pictures for surfaces |
| What it would cost | The game paints its surfaces in shaders and holds almost no pictures. Generated surfaces would break the shared paint, cost video memory and need a source and licence each |

**Decision:** not used in the game. The approved plates already cover what concept images would be for.

## How original material is made now

Figures and tools come from the model kit under `design/veyr-kit` with a manifest. Houses, ground, creatures and effects are built in Rust and painted in shaders. Sound and music are made in `klient/src/ljud.rs`. [assets.json](../../spel/assets.json) lists each packed file with its source.

Sources: [ACE-Step 1.5](https://github.com/ACE-Step/ACE-Step-1.5), [its paper](https://arxiv.org/abs/2602.00744), [the question about the weights](https://huggingface.co/ACE-Step/Ace-Step1.5/discussions/27), [ComfyUI requirements](https://docs.comfy.org/installation/system_requirements), [ComfyUI Desktop](https://docs.comfy.org/installation/desktop).
