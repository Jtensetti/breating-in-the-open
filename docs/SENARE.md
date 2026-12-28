# Goal 2 · Steam and hosting

Distribution and official operation follow after goal 1. The platform work for a standalone world of one's own begins already in [T-06](TEKNIK.md#t-06). Keep the [ownership promises](AGANDE.md) on all systems. Start from a frozen, played and version-tagged delivery. This document does not entail any store release.

## From a private world to a test branch on Steam

1. Check the working title, rights and licences. Handle the partner account, tax, fee, store page, content declaration and up-to-date information about AI-assisted material. Go through [CREDITS](../CREDITS.md). Present real gameplay images as gameplay images. Check current dates and terms in the partner account before promising a release.
2. Prepare a separate delivery per system for Windows, Linux and macOS. Tie the launch options to the right client. Keep the server in the same version and delivery. A store integration may offer an invitation to a friend. If the integration is missing, local play and direct connection still work.
3. Build on a clean copy. Check that keys, personal worlds, logs, intermediate products and design references outside the game stay out of the content. First use a preview check according to [SteamPipe](https://partner.steamgames.com/doc/sdk/uploading) and then a restricted test branch with authorised testers. No automatic publishing to the regular branch.
4. Run all of T-06 on an installation from Steam, on direct launch from a permitted copy of one's own, offline and on a clean machine without Steam. Repeat with an upgrade, a failed download and a rollback on a copy of the save file. Also test Steam Deck with its actual controller, screen and sleep mode. Report native Linux and any compatibility route separately.
5. Review all seven promises, including a rehearsed shutdown with a working world file without personal data. Let outsiders restart the delivered server. Keep older versions, migration instructions and a known working rollback available.

## Official world

- Measure capacity and cost for operation, backup and restoration. Handle transport security according to [BESLUT](BESLUT.md), operational protection, moderation and data protection before an official world opens.
- Decide how the official world is financed and when the source code is opened. Preserve the option of hosting it yourself.
- Playtest with real people at a growing scale. Include all three systems, Steam Deck and mixed groups. Document drop-outs, failures and continued access when the store or host is unavailable.

## Stage 4 · short film sequences

Jonatan's proposal of 28 December 2026. Keep the sequences few and possible to leave. Evaluate [ComfyUI](https://github.com/comfy-org/comfyui) for visual workflows and [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5) for original music. First test which moments truly gain from a change of camera. Check rights and resource needs before we choose models. A player who skips must get the same state and the same freedom to act as one who watches. Neither service may be required to play.

## Stage 4 · reflections, light and readability

As proposed on 28 December 2026, we choose three comparisons in the engine.

* Test planar reflections on Leth's sheets of water and on the calm water at Kite's End. Limit the range of the extra camera. Also measure what a player looking along the water's surface sees.
* Test bloom on glowing bronze, furnace openings and the lamps of the shafts. Read handles and warnings against the light. Exempt the interface from the effect.
* Test volumetric light where sun reaches the steam in The Bellfoundry and where the shaft lets in light in The Flour Vault. Preserve the view of the next safe surface.

Compare identical game views in motion with the effects on and off. Measure median, 95th percentile and memory on every target platform and examine edge artefacts. The requirements also apply when a graphics card lacks support for an effect. The trials are open. Procedural placement with MultiMesh, material emission, light sources, weather and daylight already belong in stage 2.
