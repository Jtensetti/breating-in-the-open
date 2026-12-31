# Breathing in the Open

**Master Production Requirements**

## 0. DOCUMENT CONTROL

Project: Breathing in the Open

World: Veyr

Repository: https://github.com/Jtensetti/breating-in-the-open

Product type: Persistent open-world MMORPG

World extent: 800 × 800 km

Minimum persistent NPC population: 230,000

Base character model count: 213

Faction count: 4

Race count: 8

Development stage count: 5

Project language: English

Requirement terminology

- MUST identifies a mandatory requirement.
- MUST NOT identifies a prohibited action.
- SHOULD identifies a recommended action.
- MAY identifies a permitted action.

Each requirement has a unique identifier.

Use these identifiers in implementation records, test records and production reports.

## 1. PRIMARY OBJECTIVE

- **OBJ-001:** Develop a complete and playable MMORPG.
- **OBJ-002:** Complete all five development stages.
- **OBJ-003:** Integrate all required game systems.
- **OBJ-004:** Maintain a persistent world state.
- **OBJ-005:** Maintain a persistent population.
- **OBJ-006:** Implement the approved visual design.
- **OBJ-007:** Implement the approved game mechanics.
- **OBJ-008:** Verify each mandatory requirement.
- **OBJ-009:** Correct defects before final acceptance.
- **OBJ-010:** Continue production until all mandatory requirements pass verification.
- **OBJ-011:** Do not identify a prototype as a finished product.
- **OBJ-012:** Do not identify an untested system as a verified system.
- **OBJ-013:** Do not use the number of source files as a measure of completion.
- **OBJ-014:** Use actual gameplay as the primary product acceptance method.

## 2. REPOSITORY AND COLLABORATION

- **REP-001:** Inspect the repository before you change source files.
- **REP-002:** Identify all active development branches.
- **REP-003:** Identify the latest verified commit on each relevant branch.
- **REP-004:** Read the existing project documentation.
- **REP-005:** Read the existing architecture documentation.
- **REP-006:** Read the existing design documentation.
- **REP-007:** Read the existing production records.
- **REP-008:** Inspect the existing game implementation.
- **REP-009:** Inspect `design/veyr-kit-1.5.1`.
- **REP-010:** Inspect `development/veyr-stage-2`.
- **REP-011:** Identify subsequent development branches.
- **REP-012:** Read `design/veyr-wardrobe/catalog.json`.
- **REP-013:** Read the character model production documentation.
- **REP-014:** Read the character animation requirements.
- **REP-015:** Read the World of Warcraft reference analysis.
- **REP-016:** Read the Breath of the Wild reference analysis.
- **REP-017:** Inspect the approved concept images.
- **REP-018:** Preserve verified existing work.
- **REP-019:** Use isolated branches or Git worktrees for parallel development.
- **REP-020:** Do not overwrite another agent's active production work.
- **REP-021:** Do not force-push.
- **REP-022:** Do not discard verified assets.
- **REP-023:** Do not replace a verified system without a documented technical reason.
- **REP-024:** Use versioned asset manifests.
- **REP-025:** Record asset dependencies.
- **REP-026:** Record system dependencies.
- **REP-027:** Use English for all project content.

Collaboration with ChatGPT

- **COL-001:** Treat ChatGPT as a separate production agent.
- **COL-002:** Obtain character assets from the designated design branch.
- **COL-003:** Use the latest verified character asset version.
- **COL-004:** Do not duplicate character production work.
- **COL-005:** Do not publish changes to the character production branch without explicit authorisation.
- **COL-006:** Record character integration defects.
- **COL-007:** Provide reproducible defect reports to ChatGPT.
- **COL-008:** Define shared asset formats.
- **COL-009:** Define shared animation interfaces.
- **COL-010:** Define shared material interfaces.
- **COL-011:** Define shared physics interfaces.
- **COL-012:** Define shared character metadata formats.
- **COL-013:** Verify asset compatibility before integration.

## 3. PRODUCTION PROCEDURE

- **PRD-001:** Audit the current implementation.
- **PRD-002:** Compare the implementation with this document.
- **PRD-003:** Identify incomplete requirements.
- **PRD-004:** Identify defective requirements.
- **PRD-005:** Identify missing dependencies.
- **PRD-006:** Establish the implementation order.
- **PRD-007:** Implement independent requirements in parallel when practical.
- **PRD-008:** Integrate each completed implementation.
- **PRD-009:** Execute automated tests.
- **PRD-010:** Execute gameplay tests.
- **PRD-011:** Inspect visual results.
- **PRD-012:** Measure performance.
- **PRD-013:** Correct identified defects.
- **PRD-014:** Execute regression tests.
- **PRD-015:** Commit verified changes.
- **PRD-016:** Update the production record.
- **PRD-017:** Continue with the next incomplete requirement.
- **PRD-018:** Do not stop after you create a plan.
- **PRD-019:** Do not stop after you create source files.
- **PRD-020:** Do not stop after a successful compilation.
- **PRD-021:** Do not stop after a successful unit test.
- **PRD-022:** Do not request approval for routine work within this mandate.
- **PRD-023:** Continue independent work when a dependency blocks one requirement.
- **PRD-024:** Request human intervention only when necessary.

Production record

Maintain a persistent production record.

Record the following information for each requirement:

- Requirement identifier.
- Requirement status.
- Implementation location.
- Responsible production agent.
- Dependencies.
- Commit identifier.
- Verification method.
- Verification result.
- Known defects.
- Performance measurements.
- Visual evidence, when applicable.

Use these status values:

- NOT STARTED
- IN PROGRESS
- IMPLEMENTED
- VERIFIED
- FAILED
- BLOCKED

Do not assign VERIFIED status without verification evidence.

## 4. DEVELOPMENT SKILLS

- **SKL-001:** Inspect the skill catalogue at https://github.com/gamedev-skills/awesome-gamedev-agent-skills.
- **SKL-002:** Evaluate all available skills.
- **SKL-003:** Evaluate the previously identified set of approximately 82 skills.
- **SKL-004:** Select skills that apply to the project.
- **SKL-005:** Adapt the selected skills to the existing game engine.
- **SKL-006:** Record the selected skills.
- **SKL-007:** Review external scripts before execution.
- **SKL-008:** Do not install unnecessary dependencies.

Include applicable skills for:

- Game architecture.
- World generation.
- Terrain generation.
- Level design.
- Environmental storytelling.
- Character modelling.
- Anatomy.
- Rigging.
- Skinning.
- Animation.
- Inverse kinematics.
- Navigation.
- Behaviour systems.
- Physics.
- Chemistry.
- Ecology.
- Hydrology.
- Combat.
- Quest design.
- Multiplayer.
- Networking.
- Rendering.
- Lighting.
- Materials.
- Shaders.
- Particles.
- Audio.
- Accessibility.
- Optimisation.
- Testing.

## 5. STAGE 1 — FOUNDATIONAL DESIGN

- **FND-001:** Preserve the approved game vision.
- **FND-002:** Preserve the approved world history.
- **FND-003:** Preserve the four factions.
- **FND-004:** Preserve the eight races.
- **FND-005:** Preserve the approved faction identities.
- **FND-006:** Preserve the approved racial identities.
- **FND-007:** Preserve the approved character designs.
- **FND-008:** Preserve the approved architectural designs.
- **FND-009:** Preserve the approved geographical concepts.
- **FND-010:** Preserve the approved physics systems.
- **FND-011:** Preserve the approved chemistry systems.
- **FND-012:** Preserve the relationship between surface, airborne and underground societies.
- **FND-013:** Use physics and chemistry as primary gameplay systems.
- **FND-014:** Do not replace systemic interactions with unrelated scripted abilities.
- **FND-015:** Do not implement inhalation and exhalation as the primary gameplay mechanic.
- **FND-016:** Use environmental interactions to teach game mechanics.
- **FND-017:** Use consistent rules across game systems.
- **FND-018:** Investigate differences between documentation and implementation.
- **FND-019:** Correct unintended differences.
- **FND-020:** Document necessary design changes.

## 6. STAGE 2 — WORLD PRODUCTION

### 6.1 World extent

- **WRL-001:** Implement a world extent of approximately 800 × 800 km.
- **WRL-002:** Support continuous geographical exploration.
- **WRL-003:** Maintain geographical continuity between world regions.
- **WRL-004:** Maintain correct spatial relationships between locations.
- **WRL-005:** Use world streaming.
- **WRL-006:** Use spatial partitioning.
- **WRL-007:** Use hierarchical simulation.
- **WRL-008:** Maintain persistent geographical state.
- **WRL-009:** Do not load the complete world into memory at the same time.
- **WRL-010:** Do not reduce the approved world extent without explicit authorisation.
- **WRL-011:** Provide meaningful content across the world.
- **WRL-012:** Vary content density according to geography and settlement patterns.
- **WRL-013:** Avoid large areas of unintended empty terrain.
- **WRL-014:** Give each major region a distinct geographical identity.
- **WRL-015:** Give each significant island a distinct environmental identity.
- **WRL-016:** Give each significant island a documented history.

### 6.2 Geography

- **GEO-001:** Implement mountains.
- **GEO-002:** Implement valleys.
- **GEO-003:** Implement cliffs.
- **GEO-004:** Implement coastlines.
- **GEO-005:** Implement islands.
- **GEO-006:** Implement archipelagos.
- **GEO-007:** Implement forests.
- **GEO-008:** Implement jungles.
- **GEO-009:** Implement deserts.
- **GEO-010:** Implement grasslands.
- **GEO-011:** Implement wetlands.
- **GEO-012:** Implement agricultural regions.
- **GEO-013:** Implement alpine regions.
- **GEO-014:** Implement cold regions.
- **GEO-015:** Implement caves.
- **GEO-016:** Implement underground environments.
- **GEO-017:** Implement floating islands.
- **GEO-018:** Implement vertical terrain.
- **GEO-019:** Implement plausible geological formations.
- **GEO-020:** Relate terrain features to geological processes.
- **GEO-021:** Relate terrain features to erosion.
- **GEO-022:** Relate terrain features to water movement.
- **GEO-023:** Relate terrain features to climate.
- **GEO-024:** Use distinct terrain compositions.
- **GEO-025:** Prevent unintended terrain intersections.
- **GEO-026:** Prevent unintended terrain gaps.
- **GEO-027:** Maintain traversable connections between accessible regions.

### 6.3 Infrastructure

- **INF-001:** Implement roads.
- **INF-002:** Implement streets.
- **INF-003:** Implement footpaths.
- **INF-004:** Implement bridges.
- **INF-005:** Implement tunnels.
- **INF-006:** Implement mountain passes.
- **INF-007:** Implement river crossings.
- **INF-008:** Implement ferries.
- **INF-009:** Implement maritime routes.
- **INF-010:** Implement airborne routes.
- **INF-011:** Implement vertical transport.
- **INF-012:** Implement underground transport routes.
- **INF-013:** Implement ports.
- **INF-014:** Implement lighthouses.
- **INF-015:** Implement sailing towers.
- **INF-016:** Connect settlements to transport networks.
- **INF-017:** Connect workplaces to transport networks.
- **INF-018:** Connect residential areas to transport networks.
- **INF-019:** Connect agricultural areas to transport networks.
- **INF-020:** Connect industrial areas to transport networks.
- **INF-021:** Connect trade locations to transport networks.
- **INF-022:** Support player navigation.
- **INF-023:** Support NPC navigation.
- **INF-024:** Prevent unintended route discontinuities.
- **INF-025:** Use infrastructure that corresponds to local geography.
- **INF-026:** Use infrastructure that corresponds to local culture.
- **INF-027:** Use infrastructure that corresponds to local technology.

### 6.4 Ground materials

- **MAT-001:** Implement stone.
- **MAT-002:** Implement sand.
- **MAT-003:** Implement clay.
- **MAT-004:** Implement soil.
- **MAT-005:** Implement gravel.
- **MAT-006:** Implement peat.
- **MAT-007:** Implement mud.
- **MAT-008:** Implement grass.
- **MAT-009:** Implement minerals.
- **MAT-010:** Implement snow.
- **MAT-011:** Implement ice.
- **MAT-012:** Assign physical properties to each ground material.
- **MAT-013:** Assign chemical properties to each applicable ground material.
- **MAT-014:** Define friction.
- **MAT-015:** Define density.
- **MAT-016:** Define permeability.
- **MAT-017:** Define moisture retention.
- **MAT-018:** Define thermal conductivity.
- **MAT-019:** Define structural strength.
- **MAT-020:** Define combustibility where applicable.
- **MAT-021:** Define chemical reactivity where applicable.
- **MAT-022:** Use material properties during gameplay interactions.
- **MAT-023:** Use material properties during character movement.
- **MAT-024:** Use material properties during environmental simulation.
- **MAT-025:** Use material properties during audio selection.

### 6.5 Hydrology

- **HYD-001:** Implement a connected hydrological system.
- **HYD-002:** Implement springs.
- **HYD-003:** Implement groundwater.
- **HYD-004:** Implement rainfall.
- **HYD-005:** Implement snowmelt.
- **HYD-006:** Implement streams.
- **HYD-007:** Implement tributaries.
- **HYD-008:** Implement rivers.
- **HYD-009:** Implement lakes.
- **HYD-010:** Implement wetlands.
- **HYD-011:** Implement waterfalls.
- **HYD-012:** Implement estuaries.
- **HYD-013:** Implement oceans.
- **HYD-014:** Implement drainage basins.
- **HYD-015:** Implement evaporation.
- **HYD-016:** Implement underground water systems.
- **HYD-017:** Implement seasonal water variation where applicable.
- **HYD-018:** Implement flooding where applicable.
- **HYD-019:** Assign a valid origin to each watercourse.
- **HYD-020:** Assign a valid destination to each watercourse.
- **HYD-021:** Connect tributaries to valid receiving water bodies.
- **HYD-022:** Calculate water movement from terrain elevation and applicable physical forces.
- **HYD-023:** Prevent unexplained watercourse termination.
- **HYD-024:** Prevent unexplained watercourse origin.
- **HYD-025:** Maintain hydrological continuity across world chunks.
- **HYD-026:** Maintain hydrological continuity across simulation levels.
- **HYD-027:** Use graph-based drainage representations where appropriate.
- **HYD-028:** Use local fluid simulation where gameplay requires it.
- **HYD-029:** Do not require full-resolution fluid simulation across the complete world.
- **HYD-030:** Permit the player to follow a watercourse from its origin to its destination.
- **HYD-031:** Permit the player to investigate connected tributaries.
- **HYD-032:** Maintain consistent water state during world streaming.

### 6.6 Natural processes

- **NAT-001:** Implement wind.
- **NAT-002:** Implement weather.
- **NAT-003:** Implement temperature variation.
- **NAT-004:** Implement moisture variation.
- **NAT-005:** Implement precipitation.
- **NAT-006:** Implement seasonal variation where applicable.
- **NAT-007:** Relate climate to geography.
- **NAT-008:** Relate climate to elevation.
- **NAT-009:** Relate climate to water availability.
- **NAT-010:** Relate vegetation to climate.
- **NAT-011:** Relate wildlife distribution to climate.
- **NAT-012:** Relate architecture to climate.
- **NAT-013:** Apply environmental conditions to applicable objects.
- **NAT-014:** Apply environmental conditions to applicable characters.
- **NAT-015:** Apply environmental conditions to applicable creatures.

### 6.7 Ecology

- **ECO-001:** Implement region-specific ecosystems.
- **ECO-002:** Implement trees.
- **ECO-003:** Implement shrubs.
- **ECO-004:** Implement grasses.
- **ECO-005:** Implement flowers.
- **ECO-006:** Implement fungi.
- **ECO-007:** Implement aquatic vegetation.
- **ECO-008:** Implement insects.
- **ECO-009:** Implement birds.
- **ECO-010:** Implement fish.
- **ECO-011:** Implement small animals.
- **ECO-012:** Implement large animals.
- **ECO-013:** Implement predators.
- **ECO-014:** Implement prey.
- **ECO-015:** Implement scavengers.
- **ECO-016:** Implement critters.
- **ECO-017:** Assign valid habitats to each species.
- **ECO-018:** Relate species distribution to climate.
- **ECO-019:** Relate species distribution to elevation.
- **ECO-020:** Relate species distribution to food availability.
- **ECO-021:** Relate species distribution to water availability.
- **ECO-022:** Relate species distribution to terrain.
- **ECO-023:** Implement species-specific movement.
- **ECO-024:** Implement feeding behaviour.
- **ECO-025:** Implement resting behaviour.
- **ECO-026:** Implement avoidance behaviour.
- **ECO-027:** Implement hunting behaviour where applicable.
- **ECO-028:** Implement social behaviour where applicable.
- **ECO-029:** Maintain plausible predator and prey relationships.
- **ECO-030:** Maintain ecological continuity during world streaming.
- **ECO-031:** Include non-combat creatures.
- **ECO-032:** Do not use all creatures as combat targets.

### 6.8 Architecture

- **ARC-001:** Implement diverse architectural systems.
- **ARC-002:** Use the approved architectural reference material.
- **ARC-003:** Implement dense historical settlements.
- **ARC-004:** Implement narrow streets.
- **ARC-005:** Implement narrow alleys.
- **ARC-006:** Implement covered alleys.
- **ARC-007:** Implement interconnected buildings.
- **ARC-008:** Implement courtyards.
- **ARC-009:** Implement irregular street networks.
- **ARC-010:** Implement asymmetrical districts.
- **ARC-011:** Implement monumental architecture.
- **ARC-012:** Implement palaces.
- **ARC-013:** Implement glass structures.
- **ARC-014:** Implement metal structures.
- **ARC-015:** Implement large modern structures.
- **ARC-016:** Implement cyberpunk-influenced districts.
- **ARC-017:** Implement commercial signage.
- **ARC-018:** Implement neon signage where appropriate.
- **ARC-019:** Implement industrial architecture.
- **ARC-020:** Implement rural architecture.
- **ARC-021:** Implement underground architecture.
- **ARC-022:** Implement airborne architecture.
- **ARC-023:** Implement vertical settlements.
- **ARC-024:** Implement historical building additions.
- **ARC-025:** Implement historical building modifications.
- **ARC-026:** Implement buildings constructed above older structures.
- **ARC-027:** Implement abandoned buildings.
- **ARC-028:** Implement damaged buildings.
- **ARC-029:** Implement repaired buildings.
- **ARC-030:** Implement region-specific building materials.
- **ARC-031:** Relate architecture to local climate.
- **ARC-032:** Relate architecture to local culture.
- **ARC-033:** Relate architecture to local technology.
- **ARC-034:** Relate architecture to local wealth.
- **ARC-035:** Relate architecture to local history.
- **ARC-036:** Relate architecture to faction identity.
- **ARC-037:** Use distinct architectural compositions.
- **ARC-038:** Prevent excessive repetition of building arrangements.
- **ARC-039:** Prevent unintended regular street grids.
- **ARC-040:** Provide accessible interiors for required gameplay.
- **ARC-041:** Provide accessible interiors for required NPC activities.
- **ARC-042:** Use interior streaming where necessary.
- **ARC-043:** Use modular components without excessive visual repetition.

### 6.9 Settlements and residential capacity

- **SET-001:** Implement cities.
- **SET-002:** Implement towns.
- **SET-003:** Implement villages.
- **SET-004:** Implement isolated communities.
- **SET-005:** Implement farms.
- **SET-006:** Implement industrial settlements.
- **SET-007:** Implement underground settlements.
- **SET-008:** Implement airborne settlements.
- **SET-009:** Provide residential capacity for at least 230,000 NPCs.
- **SET-010:** Implement detached residences.
- **SET-011:** Implement apartments.
- **SET-012:** Implement shared residences.
- **SET-013:** Implement communal residences.
- **SET-014:** Implement dormitories.
- **SET-015:** Implement barracks.
- **SET-016:** Implement mixed-use buildings.
- **SET-017:** Implement residential towers.
- **SET-018:** Implement occupational buildings.
- **SET-019:** Implement shops.
- **SET-020:** Implement workshops.
- **SET-021:** Implement factories.
- **SET-022:** Implement markets.
- **SET-023:** Implement agricultural workplaces.
- **SET-024:** Implement educational institutions where appropriate.
- **SET-025:** Implement administrative institutions where appropriate.
- **SET-026:** Implement cultural institutions where appropriate.
- **SET-027:** Implement ceremonial locations where appropriate.
- **SET-028:** Implement food distribution locations.
- **SET-029:** Implement water access.
- **SET-030:** Implement storage facilities.
- **SET-031:** Implement transport facilities.
- **SET-032:** Assign residential capacity to each residential building.
- **SET-033:** Assign occupational capacity to each applicable workplace.
- **SET-034:** Maintain a valid relationship between population and residential capacity.
- **SET-035:** Maintain a valid relationship between occupations and workplace capacity.
- **SET-036:** Do not assign each inhabitant a separate detached house.
- **SET-037:** Use residential arrangements that correspond to local culture.

### 6.10 Environmental storytelling

- **ENV-001:** Assign a history to each significant location.
- **ENV-002:** Identify the original purpose of each significant structure.
- **ENV-003:** Identify the current purpose of each significant structure.
- **ENV-004:** Represent historical changes with environmental assets.
- **ENV-005:** Represent historical damage with environmental assets.
- **ENV-006:** Represent historical repairs with environmental assets.
- **ENV-007:** Represent previous occupations with environmental assets.
- **ENV-008:** Represent cultural changes with environmental assets.
- **ENV-009:** Represent economic differences with environmental assets.
- **ENV-010:** Represent abandoned activities with environmental assets.
- **ENV-011:** Use environmental evidence to communicate history.
- **ENV-012:** Do not depend exclusively on written exposition.
- **ENV-013:** Make significant locations distinguishable.
- **ENV-014:** Provide environmental discoveries outside active quests.

## 7. PERSISTENT NPC POPULATION

### 7.1 Identity and population

- **NPC-001:** Create at least 230,000 persistent NPC identities.
- **NPC-002:** Assign a unique identifier to each NPC.
- **NPC-003:** Maintain the identifier across game sessions.
- **NPC-004:** Maintain the identifier across world streaming operations.
- **NPC-005:** Maintain the identifier across simulation levels.
- **NPC-006:** Assign a name to each applicable NPC.
- **NPC-007:** Assign an age.
- **NPC-008:** Assign a race.
- **NPC-009:** Assign a faction where applicable.
- **NPC-010:** Assign an appearance.
- **NPC-011:** Assign personality properties.
- **NPC-012:** Assign a residential location.
- **NPC-013:** Assign a household where applicable.
- **NPC-014:** Assign an occupation where applicable.
- **NPC-015:** Assign a workplace where applicable.
- **NPC-016:** Assign social relationships where applicable.
- **NPC-017:** Assign a daily schedule.
- **NPC-018:** Assign activity preferences.
- **NPC-019:** Assign movement properties.
- **NPC-020:** Maintain current location.
- **NPC-021:** Maintain current activity.
- **NPC-022:** Maintain current destination.
- **NPC-023:** Maintain relevant physical state.
- **NPC-024:** Maintain relevant possessions.
- **NPC-025:** Maintain relevant interaction history.
- **NPC-026:** Maintain persistent state after the player leaves the region.
- **NPC-027:** Do not use disposable crowd entities to satisfy the population requirement.

### 7.2 Daily activities

- **LIF-001:** Implement sleeping.
- **LIF-002:** Implement waking.
- **LIF-003:** Implement residential departure.
- **LIF-004:** Implement travel to workplaces.
- **LIF-005:** Implement occupational activities.
- **LIF-006:** Implement food preparation.
- **LIF-007:** Implement eating.
- **LIF-008:** Implement resting.
- **LIF-009:** Implement social interaction.
- **LIF-010:** Implement conversations.
- **LIF-011:** Implement shopping where applicable.
- **LIF-012:** Implement visits to other locations where applicable.
- **LIF-013:** Implement return travel.
- **LIF-014:** Implement environmental reactions.
- **LIF-015:** Implement schedule changes.
- **LIF-016:** Implement occupation-specific schedules.
- **LIF-017:** Implement age-specific schedules.
- **LIF-018:** Implement culture-specific schedules.
- **LIF-019:** Implement night occupations.
- **LIF-020:** Implement irregular schedules.
- **LIF-021:** Implement travel between settlements where applicable.
- **LIF-022:** Implement activities for NPCs without employment.
- **LIF-023:** Implement activities for children.
- **LIF-024:** Implement stationary occupational activities.
- **LIF-025:** Prevent identical schedules across the complete population.
- **LIF-026:** Prevent impossible travel schedules.
- **LIF-027:** Prevent conflicting activities.
- **LIF-028:** Use actual navigation routes for nearby NPC movement.
- **LIF-029:** Use valid travel-time calculations for distant NPC movement.
- **LIF-030:** Maintain activity continuity during simulation-level changes.

### 7.3 Continuous observation

- **OBS-001:** Permit the player to follow an NPC for 24 continuous in-game hours.
- **OBS-002:** Maintain NPC identity during observation.
- **OBS-003:** Maintain NPC appearance during observation.
- **OBS-004:** Maintain NPC schedule during observation.
- **OBS-005:** Maintain NPC destination during observation.
- **OBS-006:** Maintain NPC movement continuity during observation.
- **OBS-007:** Do not teleport an observed NPC without a valid gameplay cause.
- **OBS-008:** Do not remove an observed NPC because of a simulation-level change.
- **OBS-009:** Do not reset an observed NPC schedule.
- **OBS-010:** Do not replace an observed NPC with another identity.
- **OBS-011:** Support observation inside required buildings.
- **OBS-012:** Support observation between world regions.
- **OBS-013:** Support observation during occupational activities.
- **OBS-014:** Support observation during social activities.
- **OBS-015:** Support observation during residential activities.

### 7.4 Social and economic systems

- **SOC-001:** Implement persistent households.
- **SOC-002:** Implement relevant family relationships.
- **SOC-003:** Implement relevant occupational relationships.
- **SOC-004:** Implement relevant social relationships.
- **SOC-005:** Connect NPC occupations to actual economic activities.
- **SOC-006:** Connect NPC occupations to valid workplaces.
- **SOC-007:** Connect NPC households to valid residences.
- **SOC-008:** Implement plausible food distribution.
- **SOC-009:** Implement plausible resource distribution.
- **SOC-010:** Implement plausible trade relationships.
- **SOC-011:** Implement regional economic differences.
- **SOC-012:** Implement appropriate economic abstraction.
- **SOC-013:** Maintain economic state across simulation levels.
- **SOC-014:** Do not require individual real-time simulation of all economic transactions.

## 8. CHARACTER PRODUCTION

### 8.1 Base assets

- **CHR-001:** Integrate all 213 approved base character models.
- **CHR-002:** Use the approved character catalogue.
- **CHR-003:** Use the approved character concept images.
- **CHR-004:** Use the approved character anatomy.
- **CHR-005:** Use the approved wardrobe designs.
- **CHR-006:** Use the approved racial properties.
- **CHR-007:** Use the approved faction properties.
- **CHR-008:** Verify each model before integration.
- **CHR-009:** Verify mesh topology.
- **CHR-010:** Verify mesh deformation.
- **CHR-011:** Verify skeleton compatibility.
- **CHR-012:** Verify material compatibility.
- **CHR-013:** Verify animation compatibility.
- **CHR-014:** Verify physics compatibility.
- **CHR-015:** Verify facial deformation.
- **CHR-016:** Verify character LOD assets.
- **CHR-017:** Use the approved fox character as a visual reference.

### 8.2 Character variation

- **VAR-001:** Use the 213 base models to support the complete NPC population.
- **VAR-002:** Implement height variation.
- **VAR-003:** Implement body proportion variation.
- **VAR-004:** Implement body mass variation.
- **VAR-005:** Implement facial feature variation.
- **VAR-006:** Implement skin colour variation.
- **VAR-007:** Implement fur colour variation.
- **VAR-008:** Implement hairstyle variation.
- **VAR-009:** Implement hair colour variation.
- **VAR-010:** Implement facial hair variation.
- **VAR-011:** Implement tattoo variation.
- **VAR-012:** Implement body marking variation.
- **VAR-013:** Implement facial marking variation.
- **VAR-014:** Implement scar variation.
- **VAR-015:** Implement age-related appearance variation.
- **VAR-016:** Implement clothing colour variation.
- **VAR-017:** Implement clothing combination variation.
- **VAR-018:** Implement hat variation.
- **VAR-019:** Implement accessory variation.
- **VAR-020:** Implement footwear variation.
- **VAR-021:** Implement jewellery variation.
- **VAR-022:** Implement material variation.
- **VAR-023:** Implement clothing wear variation.
- **VAR-024:** Implement posture variation.
- **VAR-025:** Implement movement variation.
- **VAR-026:** Maintain racial anatomy during variation.
- **VAR-027:** Maintain faction identity during variation.
- **VAR-028:** Maintain cultural identity during variation.
- **VAR-029:** Relate clothing to occupation.
- **VAR-030:** Relate clothing to climate.
- **VAR-031:** Relate clothing to economic status.
- **VAR-032:** Support male character models.
- **VAR-033:** Support female character models.
- **VAR-034:** Support child character models.
- **VAR-035:** Support multiple body types.
- **VAR-036:** Support each approved racial identity.
- **VAR-037:** Support each approved faction identity.
- **VAR-038:** Maintain separate racial and faction identities.
- **VAR-039:** Permit members of the same race to belong to different factions.
- **VAR-040:** Prevent invalid asset combinations.
- **VAR-041:** Prevent excessive visual repetition in crowds.

### 8.3 Animation

- **ANM-001:** Implement idle animations.
- **ANM-002:** Implement idle animation variation.
- **ANM-003:** Implement walking animations.
- **ANM-004:** Implement running animations.
- **ANM-005:** Implement sprinting animations.
- **ANM-006:** Implement turning animations.
- **ANM-007:** Implement movement start animations.
- **ANM-008:** Implement movement stop animations.
- **ANM-009:** Implement sitting animations.
- **ANM-010:** Implement standing animations.
- **ANM-011:** Implement climbing animations.
- **ANM-012:** Implement carrying animations.
- **ANM-013:** Implement occupational animations.
- **ANM-014:** Implement cooking animations.
- **ANM-015:** Implement eating animations.
- **ANM-016:** Implement conversation gestures.
- **ANM-017:** Implement combat animations.
- **ANM-018:** Implement environmental reaction animations.
- **ANM-019:** Implement contextual interaction animations.
- **ANM-020:** Implement race-specific animations where necessary.
- **ANM-021:** Implement facial expressions.
- **ANM-022:** Implement eye movement.
- **ANM-023:** Implement head movement.
- **ANM-024:** Implement natural posture changes.
- **ANM-025:** Implement animation blending.
- **ANM-026:** Implement animation phase offsets.
- **ANM-027:** Implement procedural animation adjustments.
- **ANM-028:** Implement inverse kinematics.
- **ANM-029:** Implement foot placement on irregular terrain.
- **ANM-030:** Implement foot placement on slopes.
- **ANM-031:** Implement foot placement on stairs.
- **ANM-032:** Vary gait between individuals.
- **ANM-033:** Vary stride between individuals.
- **ANM-034:** Vary gesture frequency between individuals.
- **ANM-035:** Vary animation selection between individuals.
- **ANM-036:** Prevent persistent synchronised animation loops in crowds.
- **ANM-037:** Prevent excessive character stiffness.
- **ANM-038:** Prevent unintended foot sliding.
- **ANM-039:** Prevent unacceptable mesh deformation.
- **ANM-040:** Maintain movement continuity during animation transitions.

### 8.4 Character physics

- **CPH-001:** Apply wind forces to applicable hair assets.
- **CPH-002:** Apply wind forces to applicable fur assets.
- **CPH-003:** Apply wind forces to applicable fabric assets.
- **CPH-004:** Apply movement forces to applicable clothing assets.
- **CPH-005:** Apply movement forces to applicable equipment.
- **CPH-006:** Apply movement forces to applicable accessories.
- **CPH-007:** Implement cloth simulation where necessary.
- **CPH-008:** Implement secondary motion where necessary.
- **CPH-009:** Implement collision constraints.
- **CPH-010:** Prevent unacceptable clothing penetration.
- **CPH-011:** Apply wetness to applicable materials.
- **CPH-012:** Apply temperature effects where applicable.
- **CPH-013:** Apply relevant chemical effects.
- **CPH-014:** Select footstep audio from ground material properties.
- **CPH-015:** Select equipment audio from material properties.
- **CPH-016:** Implement appropriate metal movement audio.
- **CPH-017:** Use physics LOD.
- **CPH-018:** Activate expensive character physics only when necessary.

## 9. FACTIONS AND PLAYER ONBOARDING

- **FAC-001:** Implement four distinct factions.
- **FAC-002:** Define faction cultures.
- **FAC-003:** Define faction institutions.
- **FAC-004:** Define faction histories.
- **FAC-005:** Define faction technologies.
- **FAC-006:** Define faction social structures.
- **FAC-007:** Define faction architectural identities.
- **FAC-008:** Define faction clothing identities.
- **FAC-009:** Define faction economic differences.
- **FAC-010:** Preserve the approved faction design references.
- **FAC-011:** Prevent uniform appearance across all faction members.
- **FAC-012:** Maintain recognisable faction characteristics.
- **FAC-013:** Implement four distinct starting regions.
- **FAC-014:** Assign one starting region to each faction.
- **FAC-015:** Introduce foundational movement mechanics.
- **FAC-016:** Introduce foundational physical interactions.
- **FAC-017:** Introduce foundational chemical interactions.
- **FAC-018:** Introduce exploration.
- **FAC-019:** Introduce environmental observation.
- **FAC-020:** Introduce combat where appropriate.
- **FAC-021:** Introduce social interaction where appropriate.
- **FAC-022:** Introduce quests through gameplay.
- **FAC-023:** Use environmental guidance.
- **FAC-024:** Use discoverable interactions.
- **FAC-025:** Use appropriate early challenges.
- **FAC-026:** Teach comparable foundational skills in all starting regions.
- **FAC-027:** Use different cultural and geographical contexts.
- **FAC-028:** Prevent excessive tutorial interruptions.
- **FAC-029:** Prevent unnecessary tutorial text.
- **FAC-030:** Do not copy protected third-party game content.

## 10. PHYSICS AND CHEMISTRY

### 10.1 Physical systems

- **PHY-001:** Implement heat.
- **PHY-002:** Implement temperature transfer.
- **PHY-003:** Implement combustion.
- **PHY-004:** Implement moisture.
- **PHY-005:** Implement wind forces.
- **PHY-006:** Implement pressure where applicable.
- **PHY-007:** Implement buoyancy.
- **PHY-008:** Implement density.
- **PHY-009:** Implement friction.
- **PHY-010:** Implement momentum.
- **PHY-011:** Implement electricity where applicable.
- **PHY-012:** Implement conductivity.
- **PHY-013:** Implement structural strength where applicable.
- **PHY-014:** Apply physical properties to terrain.
- **PHY-015:** Apply physical properties to environmental objects.
- **PHY-016:** Apply physical properties to tools.
- **PHY-017:** Apply physical properties to equipment.
- **PHY-018:** Apply physical properties to characters.
- **PHY-019:** Apply physical properties to creatures.
- **PHY-020:** Use shared physical interaction rules.
- **PHY-021:** Maintain consistent physical interactions across game systems.
- **PHY-022:** Use local high-resolution simulation when necessary.
- **PHY-023:** Use abstract simulation when high-resolution simulation is unnecessary.

### 10.2 Chemical systems

- **CHM-001:** Define applicable material composition.
- **CHM-002:** Define applicable chemical properties.
- **CHM-003:** Define applicable reaction conditions.
- **CHM-004:** Define applicable reaction products.
- **CHM-005:** Implement relevant material reactions.
- **CHM-006:** Connect chemical reactions to physical conditions.
- **CHM-007:** Connect chemical reactions to environmental conditions.
- **CHM-008:** Connect chemical reactions to gameplay tools.
- **CHM-009:** Connect chemical reactions to combat where applicable.
- **CHM-010:** Provide visible reaction feedback.
- **CHM-011:** Provide audible reaction feedback where applicable.
- **CHM-012:** Maintain consistent reaction rules.
- **CHM-013:** Permit player experimentation.
- **CHM-014:** Do not require complete real-world chemical simulation.
- **CHM-015:** Prioritise consistent and understandable gameplay.

### 10.3 Floating islands

- **FLT-001:** Define the support mechanism for each applicable floating island.
- **FLT-002:** Implement the approved fire-driven lift concepts where applicable.
- **FLT-003:** Connect island support mechanisms to the physical systems.
- **FLT-004:** Connect island support mechanisms to the infrastructure.
- **FLT-005:** Connect island support mechanisms to the architecture.
- **FLT-006:** Vary support mechanism locations.
- **FLT-007:** Do not place all support mechanisms at island centres.
- **FLT-008:** Provide environmental evidence of the support mechanism.
- **FLT-009:** Maintain consistent internal operating rules.

## 11. STAGE 3 — GAMEPLAY PRODUCTION

### 11.1 Creature categories

- **CRT-001:** Implement ordinary wildlife.
- **CRT-002:** Implement critters.
- **CRT-003:** Implement neutral creatures.
- **CRT-004:** Implement territorial creatures.
- **CRT-005:** Implement hostile mobs.
- **CRT-006:** Implement monsters.
- **CRT-007:** Implement elite enemies.
- **CRT-008:** Implement rare creatures.
- **CRT-009:** Implement world bosses.
- **CRT-010:** Implement dungeon bosses.
- **CRT-011:** Implement raid bosses.
- **CRT-012:** Define the gameplay function of each creature category.
- **CRT-013:** Define creature-specific anatomy.
- **CRT-014:** Define creature-specific movement.
- **CRT-015:** Define creature-specific behaviour.
- **CRT-016:** Define creature-specific audio.
- **CRT-017:** Define creature-specific habitats.
- **CRT-018:** Connect applicable creatures to ecological systems.
- **CRT-019:** Connect applicable creatures to physical systems.
- **CRT-020:** Connect applicable creatures to chemical systems.
- **CRT-021:** Prevent excessive creature repetition.
- **CRT-022:** Prevent invalid creature placement.
- **CRT-023:** Maintain creature state where persistence is required.

### 11.2 Combat

- **CMB-001:** Implement player combat.
- **CMB-002:** Implement NPC combat.
- **CMB-003:** Implement creature combat.
- **CMB-004:** Implement movement-based combat interactions.
- **CMB-005:** Implement timing-based combat interactions.
- **CMB-006:** Implement tool-based combat interactions.
- **CMB-007:** Implement material-based combat interactions.
- **CMB-008:** Implement environmental combat interactions.
- **CMB-009:** Connect combat to physics.
- **CMB-010:** Connect combat to chemistry.
- **CMB-011:** Implement readable attack indicators.
- **CMB-012:** Implement appropriate impact feedback.
- **CMB-013:** Implement appropriate combat audio.
- **CMB-014:** Implement appropriate combat animations.
- **CMB-015:** Implement meaningful countermeasures.
- **CMB-016:** Implement distinct enemy behaviours.
- **CMB-017:** Implement appropriate enemy difficulty.
- **CMB-018:** Prevent excessive dependence on repetitive damage sequences.
- **CMB-019:** Maintain readable combat during multiple simultaneous interactions.

### 11.3 Bosses

- **BOS-001:** Assign a distinct identity to each boss.
- **BOS-002:** Assign distinct encounter mechanics.
- **BOS-003:** Assign appropriate environmental interactions.
- **BOS-004:** Implement encounter phases where applicable.
- **BOS-005:** Implement readable attack indicators.
- **BOS-006:** Implement meaningful countermeasures.
- **BOS-007:** Implement group coordination where applicable.
- **BOS-008:** Implement appropriate rewards.
- **BOS-009:** Implement boss-specific animations.
- **BOS-010:** Implement boss-specific audio.
- **BOS-011:** Do not create all bosses by increasing ordinary enemy size and health.

### 11.4 Quests

- **QST-001:** Implement a reusable quest engine.
- **QST-002:** Implement main narrative quests.
- **QST-003:** Implement regional narrative quests.
- **QST-004:** Implement faction quests.
- **QST-005:** Implement side quests.
- **QST-006:** Implement exploration quests.
- **QST-007:** Implement hidden discoveries.
- **QST-008:** Implement dynamic events.
- **QST-009:** Implement multi-stage quests.
- **QST-010:** Implement branching quest outcomes where appropriate.
- **QST-011:** Implement environmental puzzles.
- **QST-012:** Implement investigation quests.
- **QST-013:** Implement social quests.
- **QST-014:** Implement occupational quests.
- **QST-015:** Implement crafting quests.
- **QST-016:** Implement dungeon quests.
- **QST-017:** Implement raid quests.
- **QST-018:** Connect quests to valid world locations.
- **QST-019:** Connect quests to valid characters.
- **QST-020:** Connect quests to world history.
- **QST-021:** Connect applicable quests to current world conditions.
- **QST-022:** Maintain persistent quest state.
- **QST-023:** Prevent invalid quest destinations.
- **QST-024:** Prevent impossible quest objectives.
- **QST-025:** Prevent broken quest dependencies.
- **QST-026:** Prevent excessive repetition of quest structures.
- **QST-027:** Provide discoveries without active quest markers.
- **QST-028:** Provide additional quests for exploration.

### 11.5 Dungeons and raids

- **DNG-001:** Implement dungeons.
- **DNG-002:** Implement raids.
- **DNG-003:** Connect each dungeon to world geography.
- **DNG-004:** Connect each dungeon to world history.
- **DNG-005:** Connect each raid to world history.
- **DNG-006:** Use distinct architectural designs.
- **DNG-007:** Implement environmental storytelling.
- **DNG-008:** Implement traversal challenges.
- **DNG-009:** Implement physical puzzles where appropriate.
- **DNG-010:** Implement chemical puzzles where appropriate.
- **DNG-011:** Implement varied encounters.
- **DNG-012:** Implement appropriate boss encounters.
- **DNG-013:** Implement group coordination.
- **DNG-014:** Implement appropriate rewards.
- **DNG-015:** Implement replayable activities where appropriate.
- **DNG-016:** Prevent excessive dependence on linear corridor designs.

### 11.6 Progression

- **PGS-001:** Implement character progression.
- **PGS-002:** Implement equipment progression.
- **PGS-003:** Implement tool progression.
- **PGS-004:** Implement ability progression.
- **PGS-005:** Implement exploration rewards.
- **PGS-006:** Implement applicable crafting systems.
- **PGS-007:** Connect progression to meaningful gameplay.
- **PGS-008:** Maintain persistent progression state.
- **PGS-009:** Prevent unintended progression blockers.
- **PGS-010:** Implement mounts.
- **PGS-011:** Implement mount acquisition requirements.
- **PGS-012:** Implement mount-specific characteristics.
- **PGS-013:** Implement applicable airborne mounts.
- **PGS-014:** Do not make advanced mounts trivial to obtain.

### 11.7 Movement

- **MOV-001:** Implement walking.
- **MOV-002:** Implement running.
- **MOV-003:** Implement sprinting.
- **MOV-004:** Implement mounted movement.
- **MOV-005:** Implement flight.
- **MOV-006:** Implement applicable vertical movement.
- **MOV-007:** Use consistent movement rules for players and equivalent NPCs.
- **MOV-008:** Use approximately 4–6 km/h as the walking reference.
- **MOV-009:** Use approximately 24 km/h as the sprinting reference.
- **MOV-010:** Use approximately 6–15 km/h as the ordinary mount reference.
- **MOV-011:** Use approximately 10–15 km/h as the larger mount reference.
- **MOV-012:** Use approximately 25 km/h as an applicable mounted burst reference.
- **MOV-013:** Use approximately 58–97 km/h as the ordinary sustained flight reference.
- **MOV-014:** Support faster flight where the approved flight design requires it.
- **MOV-015:** Verify movement speeds against world scale.
- **MOV-016:** Verify movement speeds against travel times.
- **MOV-017:** Verify movement speeds against gameplay density.
- **MOV-018:** Document necessary movement speed changes.
- **MOV-019:** Do not increase movement speeds only to compensate for insufficient content.
- **MOV-020:** Do not reduce world scale only to compensate for insufficient transport systems.

## 12. STAGE 4 — VISUAL PRODUCTION

### 12.1 Art direction

- **ART-001:** Use the approved concept images as primary visual references.
- **ART-002:** Use the approved stylised visual direction.
- **ART-003:** Maintain visual consistency across world regions.
- **ART-004:** Maintain visual consistency across character assets.
- **ART-005:** Maintain visual consistency across environmental assets.
- **ART-006:** Maintain visual consistency across interface assets.
- **ART-007:** Use distinct regional colour compositions.
- **ART-008:** Use distinct regional material compositions.
- **ART-009:** Use readable silhouettes.
- **ART-010:** Use appropriate visual scale.
- **ART-011:** Prevent excessive decorative lighting.
- **ART-012:** Prevent excessive use of emissive clothing strips.
- **ART-013:** Prevent unintended visual repetition.
- **ART-014:** Do not substitute generic photorealism for the approved art direction.
- **ART-015:** Do not use concept images as evidence of implemented gameplay graphics.

### 12.2 Materials and textures

- **REN-001:** Implement physically based materials where appropriate.
- **REN-002:** Implement stylised shading.
- **REN-003:** Implement material layering.
- **REN-004:** Implement terrain textures.
- **REN-005:** Implement normal maps.
- **REN-006:** Implement roughness maps.
- **REN-007:** Implement metallic maps.
- **REN-008:** Implement height maps where appropriate.
- **REN-009:** Implement displacement techniques where appropriate.
- **REN-010:** Implement decals.
- **REN-011:** Implement procedural material variation.
- **REN-012:** Implement material weathering.
- **REN-013:** Implement vegetation shaders.
- **REN-014:** Implement water shaders.
- **REN-015:** Implement character shaders.
- **REN-016:** Implement hair shaders.
- **REN-017:** Implement fur shaders.
- **REN-018:** Implement fabric shaders.
- **REN-019:** Implement wetness effects.
- **REN-020:** Implement appropriate material transitions.
- **REN-021:** Prevent visible texture repetition where practical.
- **REN-022:** Prevent incorrect material assignments.
- **REN-023:** Maintain consistent material response to lighting.

### 12.3 Lighting

- **LGT-001:** Implement directional lighting.
- **LGT-002:** Implement local lighting.
- **LGT-003:** Implement global illumination where practical.
- **LGT-004:** Implement ambient occlusion.
- **LGT-005:** Implement contact shadows.
- **LGT-006:** Implement soft shadows where appropriate.
- **LGT-007:** Implement volumetric lighting where appropriate.
- **LGT-008:** Implement emissive materials.
- **LGT-009:** Implement controlled bloom.
- **LGT-010:** Implement exposure adaptation.
- **LGT-011:** Implement colour grading.
- **LGT-012:** Implement day and night lighting.
- **LGT-013:** Implement golden-hour lighting.
- **LGT-014:** Implement weather-dependent lighting.
- **LGT-015:** Implement region-specific lighting.
- **LGT-016:** Implement interior lighting.
- **LGT-017:** Relate interior lighting to available light sources.
- **LGT-018:** Relate lighting to environmental conditions.
- **LGT-019:** Maintain readable gameplay during darkness.
- **LGT-020:** Do not use golden-hour lighting as the permanent lighting condition.

### 12.4 Atmosphere and water rendering

- **ATM-001:** Implement atmospheric scattering.
- **ATM-002:** Implement clouds.
- **ATM-003:** Implement fog.
- **ATM-004:** Implement region-specific atmospheric conditions.
- **ATM-005:** Implement weather-dependent atmospheric conditions.
- **ATM-006:** Implement water surface rendering.
- **ATM-007:** Implement water movement rendering.
- **ATM-008:** Implement appropriate water reflections.
- **ATM-009:** Implement appropriate water transparency.
- **ATM-010:** Implement shoreline transitions.
- **ATM-011:** Implement waterfall rendering.
- **ATM-012:** Implement underwater rendering where applicable.
- **ATM-013:** Connect water rendering to the hydrological system.
- **ATM-014:** Connect atmospheric rendering to the weather system.

### 12.5 Particles and effects

- **VFX-001:** Implement rain effects.
- **VFX-002:** Implement snow effects.
- **VFX-003:** Implement dust effects.
- **VFX-004:** Implement sand effects.
- **VFX-005:** Implement smoke effects.
- **VFX-006:** Implement steam effects.
- **VFX-007:** Implement fire effects.
- **VFX-008:** Implement spark effects.
- **VFX-009:** Implement water spray.
- **VFX-010:** Implement waterfall particles.
- **VFX-011:** Implement leaf particles.
- **VFX-012:** Implement pollen particles where appropriate.
- **VFX-013:** Implement insect effects where appropriate.
- **VFX-014:** Implement chemical reaction effects.
- **VFX-015:** Implement combat effects.
- **VFX-016:** Implement applicable environmental damage effects.
- **VFX-017:** Connect applicable particles to wind.
- **VFX-018:** Connect applicable particles to physical interactions.
- **VFX-019:** Connect applicable particles to chemical interactions.
- **VFX-020:** Use particle LOD.
- **VFX-021:** Prevent excessive particle density.
- **VFX-022:** Maintain readable gameplay during visual effects.

### 12.6 Environmental composition

- **CMP-001:** Use the existing World of Warcraft reference analysis.
- **CMP-002:** Use the existing Breath of the Wild reference analysis.
- **CMP-003:** Implement visible landmarks.
- **CMP-004:** Implement distinct landmark silhouettes.
- **CMP-005:** Use triangular terrain compositions where appropriate.
- **CMP-006:** Use foreground elements.
- **CMP-007:** Use middle-ground elements.
- **CMP-008:** Use background elements.
- **CMP-009:** Use environmental framing.
- **CMP-010:** Use controlled sightlines.
- **CMP-011:** Use scale contrast.
- **CMP-012:** Use geographical guidance.
- **CMP-013:** Use discoverable routes.
- **CMP-014:** Alternate enclosed and open environments.
- **CMP-015:** Use gradual landscape revelation.
- **CMP-016:** Verify composition from normal gameplay camera positions.
- **CMP-017:** Verify composition during movement.
- **CMP-018:** Verify composition under different lighting conditions.
- **CMP-019:** Do not optimise only for promotional camera positions.

### 12.7 Rendering performance

- **RPF-001:** Implement mesh LOD.
- **RPF-002:** Implement texture streaming.
- **RPF-003:** Implement GPU instancing where appropriate.
- **RPF-004:** Implement occlusion culling.
- **RPF-005:** Implement frustum culling.
- **RPF-006:** Implement appropriate anti-aliasing.
- **RPF-007:** Implement appropriate reflection techniques.
- **RPF-008:** Implement optional motion blur where appropriate.
- **RPF-009:** Implement configurable graphics settings.
- **RPF-010:** Select rendering techniques for the actual game engine.
- **RPF-011:** Select rendering techniques for the target hardware.
- **RPF-012:** Measure rendering performance.
- **RPF-013:** Do not migrate the game engine without a documented technical justification.

## 13. AUDIO AND CINEMATICS

- **AUD-001:** Implement regional ambient audio.
- **AUD-002:** Implement weather audio.
- **AUD-003:** Implement wind audio.
- **AUD-004:** Implement water audio.
- **AUD-005:** Implement wildlife audio.
- **AUD-006:** Implement critter audio.
- **AUD-007:** Implement urban ambient audio.
- **AUD-008:** Implement crowd audio.
- **AUD-009:** Implement occupational audio.
- **AUD-010:** Implement footstep audio.
- **AUD-011:** Implement clothing audio.
- **AUD-012:** Implement armour audio.
- **AUD-013:** Implement equipment audio.
- **AUD-014:** Implement door audio.
- **AUD-015:** Implement machinery audio.
- **AUD-016:** Implement combat audio.
- **AUD-017:** Implement physical interaction audio.
- **AUD-018:** Implement chemical reaction audio.
- **AUD-019:** Implement interior acoustics.
- **AUD-020:** Implement underground acoustics.
- **AUD-021:** Implement spatial audio.
- **AUD-022:** Implement appropriate music.
- **AUD-023:** Relate audio to material properties.
- **AUD-024:** Relate audio to environmental conditions.
- **AUD-025:** Relate audio to distance.
- **AUD-026:** Use original or correctly licensed audio assets.
- **AUD-027:** Use audio LOD where necessary.
- **CIN-001:** Implement required cinematic sequences.
- **CIN-002:** Maintain visual consistency between cinematics and gameplay.
- **CIN-003:** Evaluate the existing ACE-Music workflow.
- **CIN-004:** Evaluate the existing ComfyUI workflow.
- **CIN-005:** Use appropriate production workflows for original assets.
- **CIN-006:** Do not use cinematic sequences to replace required gameplay.

## 14. STAGE 5 — MULTIPLAYER AND INTEGRATION

### 14.1 Multiplayer architecture

- **NET-001:** Implement multiplayer sessions.
- **NET-002:** Implement authoritative game state.
- **NET-003:** Implement player state synchronisation.
- **NET-004:** Implement relevant NPC state synchronisation.
- **NET-005:** Implement relevant creature state synchronisation.
- **NET-006:** Implement relevant environmental state synchronisation.
- **NET-007:** Implement relevant physical interaction synchronisation.
- **NET-008:** Implement relevant chemical interaction synchronisation.
- **NET-009:** Implement server-side validation.
- **NET-010:** Implement network interest management.
- **NET-011:** Implement spatial network partitioning.
- **NET-012:** Implement connection recovery.
- **NET-013:** Implement reconnection.
- **NET-014:** Implement session recovery where applicable.
- **NET-015:** Maintain consistent authoritative state.
- **NET-016:** Prevent duplicate authoritative entity identities.
- **NET-017:** Prevent unintended state divergence.
- **NET-018:** Separate authoritative simulation from client presentation where appropriate.
- **NET-019:** Measure network bandwidth.
- **NET-020:** Measure server tick performance.
- **NET-021:** Measure state synchronisation latency.

### 14.2 Persistence

- **PST-001:** Implement persistent player identity.
- **PST-002:** Implement persistent player progression.
- **PST-003:** Implement persistent player inventory.
- **PST-004:** Implement persistent NPC identity.
- **PST-005:** Implement persistent NPC state.
- **PST-006:** Implement persistent quest state.
- **PST-007:** Implement persistent relevant world changes.
- **PST-008:** Implement save operations.
- **PST-009:** Implement state recovery.
- **PST-010:** Implement backup procedures.
- **PST-011:** Implement migration procedures.
- **PST-012:** Verify data integrity.
- **PST-013:** Verify state restoration.
- **PST-014:** Prevent unintended data loss.

### 14.3 Hierarchical simulation

- **SIM-001:** Implement multiple simulation levels.
- **SIM-002:** Use full simulation for relevant nearby entities.
- **SIM-003:** Use reduced-frequency simulation for relevant distant entities.
- **SIM-004:** Use abstract simulation for unloaded regions.
- **SIM-005:** Maintain persistent entity state at all simulation levels.
- **SIM-006:** Maintain entity identity during simulation-level changes.
- **SIM-007:** Maintain valid entity location during simulation-level changes.
- **SIM-008:** Maintain valid entity activity during simulation-level changes.
- **SIM-009:** Maintain valid simulation time during simulation-level changes.
- **SIM-010:** Reconstruct detailed entity state when necessary.
- **SIM-011:** Use deterministic generation where appropriate.
- **SIM-012:** Use deterministic state reconstruction where appropriate.
- **SIM-013:** Apply hierarchical simulation to NPCs.
- **SIM-014:** Apply hierarchical simulation to creatures.
- **SIM-015:** Apply hierarchical simulation to ecology.
- **SIM-016:** Apply hierarchical simulation to weather.
- **SIM-017:** Apply hierarchical simulation to economic activities.
- **SIM-018:** Apply hierarchical simulation to applicable physical systems.
- **SIM-019:** Prevent visible state discontinuities.
- **SIM-020:** Do not simulate all 230,000 NPCs at full resolution simultaneously.

## 15. PERFORMANCE AND OPTIMISATION

- **OPT-001:** Establish target hardware specifications.
- **OPT-002:** Establish measurable client performance budgets.
- **OPT-003:** Establish measurable server performance budgets.
- **OPT-004:** Implement world chunking.
- **OPT-005:** Implement asynchronous loading.
- **OPT-006:** Implement navigation streaming.
- **OPT-007:** Implement hierarchical spatial indexing.
- **OPT-008:** Implement large-world coordinate precision management.
- **OPT-009:** Implement animation LOD.
- **OPT-010:** Implement simulation LOD.
- **OPT-011:** Implement object pooling where appropriate.
- **OPT-012:** Implement batching where appropriate.
- **OPT-013:** Implement caching where appropriate.
- **OPT-014:** Implement efficient entity data structures.
- **OPT-015:** Implement selective physics activation.
- **OPT-016:** Implement impostors where appropriate.
- **OPT-017:** Measure frame times.
- **OPT-018:** Measure CPU utilisation.
- **OPT-019:** Measure GPU utilisation.
- **OPT-020:** Measure memory usage.
- **OPT-021:** Measure VRAM usage.
- **OPT-022:** Measure loading times.
- **OPT-023:** Measure streaming latency.
- **OPT-024:** Measure draw calls.
- **OPT-025:** Measure active entity counts.
- **OPT-026:** Measure NPC simulation costs.
- **OPT-027:** Measure navigation costs.
- **OPT-028:** Measure network bandwidth.
- **OPT-029:** Measure server tick performance.
- **OPT-030:** Measure storage requirements.
- **OPT-031:** Identify performance bottlenecks.
- **OPT-032:** Correct performance bottlenecks.
- **OPT-033:** Execute regression tests after optimisation.
- **OPT-034:** Preserve required visual quality.
- **OPT-035:** Preserve required simulation continuity.
- **OPT-036:** Distinguish measured results from estimates.
- **OPT-037:** Do not report unmeasured performance values as measured results.

## 16. USER INTERFACE AND ACCESSIBILITY

- **UIX-001:** Implement character creation.
- **UIX-002:** Implement inventory interfaces.
- **UIX-003:** Implement equipment interfaces.
- **UIX-004:** Implement map interfaces.
- **UIX-005:** Implement navigation interfaces.
- **UIX-006:** Implement quest interfaces.
- **UIX-007:** Implement progression interfaces.
- **UIX-008:** Implement crafting interfaces where applicable.
- **UIX-009:** Implement social interfaces.
- **UIX-010:** Implement multiplayer interfaces.
- **UIX-011:** Implement settings interfaces.
- **UIX-012:** Implement accessibility settings.
- **UIX-013:** Support keyboard input.
- **UIX-014:** Support mouse input.
- **UIX-015:** Support controller input where required.
- **UIX-016:** Use consistent interface terminology.
- **UIX-017:** Use consistent interface behaviour.
- **UIX-018:** Use readable interface text.
- **UIX-019:** Remove redundant explanations.
- **UIX-020:** Remove unnecessary notifications.
- **UIX-021:** Remove internal development terminology.
- **UIX-022:** Remove unintended placeholder content.
- **UIX-023:** Remove unnecessary development controls from the production interface.
- **UIX-024:** Use environmental information instead of interface text where practical.

## 17. VERIFICATION REQUIREMENTS

### 17.1 General verification

- **VER-001:** Define a verification method for each mandatory requirement.
- **VER-002:** Use automated tests where appropriate.
- **VER-003:** Use integration tests where appropriate.
- **VER-004:** Use gameplay tests where appropriate.
- **VER-005:** Use visual inspection where appropriate.
- **VER-006:** Use performance measurements where appropriate.
- **VER-007:** Record the verification environment.
- **VER-008:** Record the tested commit.
- **VER-009:** Record the tested asset versions.
- **VER-010:** Record the verification result.
- **VER-011:** Record reproducible defects.
- **VER-012:** Correct failed mandatory requirements.
- **VER-013:** Repeat failed tests after correction.
- **VER-014:** Execute regression tests.
- **VER-015:** Do not assign VERIFIED status without evidence.

### 17.2 World continuity test

- **TST-WRL-001:** Select representative routes across world regions.
- **TST-WRL-002:** Traverse each selected route.
- **TST-WRL-003:** Verify terrain continuity.
- **TST-WRL-004:** Verify infrastructure continuity.
- **TST-WRL-005:** Verify world streaming.
- **TST-WRL-006:** Verify navigation.
- **TST-WRL-007:** Verify large-world coordinate precision.
- **TST-WRL-008:** Record unintended geographical discontinuities.

Acceptance criterion: No unresolved critical continuity defects on the tested routes.

### 17.3 Hydrology test

- **TST-HYD-001:** Select representative watercourses from different drainage basins.
- **TST-HYD-002:** Identify each watercourse origin.
- **TST-HYD-003:** Identify each watercourse destination.
- **TST-HYD-004:** Follow each selected watercourse.
- **TST-HYD-005:** Verify tributary connections.
- **TST-HYD-006:** Verify terrain relationships.
- **TST-HYD-007:** Verify continuity across world chunks.
- **TST-HYD-008:** Record unexplained origins and destinations.

Acceptance criterion: Each tested watercourse has a valid origin, connected route and valid destination.

### 17.4 Population test

- **TST-NPC-001:** Count unique persistent NPC identifiers.
- **TST-NPC-002:** Verify a minimum count of 230,000.
- **TST-NPC-003:** Identify duplicate identifiers.
- **TST-NPC-004:** Verify residential assignments.
- **TST-NPC-005:** Verify residential capacity.
- **TST-NPC-006:** Verify occupational assignments.
- **TST-NPC-007:** Verify workplace capacity.
- **TST-NPC-008:** Verify schedule validity.
- **TST-NPC-009:** Verify navigation accessibility.
- **TST-NPC-010:** Verify persistence after state restoration.

Acceptance criterion: At least 230,000 valid persistent NPC identities. No duplicate identifiers. No invalid mandatory residential assignments.

### 17.5 NPC observation test

- **TST-LIF-001:** Select representative NPCs from all major population groups.
- **TST-LIF-002:** Include different races.
- **TST-LIF-003:** Include different factions.
- **TST-LIF-004:** Include different occupations.
- **TST-LIF-005:** Include different age groups.
- **TST-LIF-006:** Include different geographical regions.
- **TST-LIF-007:** Follow each selected NPC for 24 continuous in-game hours.
- **TST-LIF-008:** Verify identity continuity.
- **TST-LIF-009:** Verify movement continuity.
- **TST-LIF-010:** Verify schedule continuity.
- **TST-LIF-011:** Verify valid destinations.
- **TST-LIF-012:** Verify occupational activities.
- **TST-LIF-013:** Verify residential activities.
- **TST-LIF-014:** Verify applicable social activities.
- **TST-LIF-015:** Verify simulation-level transitions.

Acceptance criterion: Each tested NPC completes a coherent 24-hour observation period without unintended identity changes, teleportation, disappearance or schedule reset.

### 17.6 Character asset test

- **TST-CHR-001:** Verify integration of all 213 base character models.
- **TST-CHR-002:** Verify model loading.
- **TST-CHR-003:** Verify material loading.
- **TST-CHR-004:** Verify skeleton compatibility.
- **TST-CHR-005:** Verify animation compatibility.
- **TST-CHR-006:** Verify applicable character physics.
- **TST-CHR-007:** Inspect facial appearance.
- **TST-CHR-008:** Inspect movement.
- **TST-CHR-009:** Inspect mesh deformation.
- **TST-CHR-010:** Inspect clothing interactions.
- **TST-CHR-011:** Inspect representative crowded scenes.
- **TST-CHR-012:** Identify excessive appearance repetition.
- **TST-CHR-013:** Identify excessive animation synchronisation.

Acceptance criterion: All 213 base models are integrated and pass applicable asset verification.

### 17.7 Architecture test

- **TST-ARC-001:** Select settlements from different climate regions.
- **TST-ARC-002:** Select settlements from different factions.
- **TST-ARC-003:** Select settlements with different population sizes.
- **TST-ARC-004:** Inspect street networks.
- **TST-ARC-005:** Inspect building arrangements.
- **TST-ARC-006:** Inspect historical architectural variation.
- **TST-ARC-007:** Inspect required interiors.
- **TST-ARC-008:** Inspect residential capacity.
- **TST-ARC-009:** Inspect occupational capacity.
- **TST-ARC-010:** Identify excessive procedural repetition.

Acceptance criterion: Tested settlements meet their functional capacity requirements and approved architectural design requirements.

### 17.8 Physical and chemical interaction test

- **TST-PHY-001:** Select representative materials.
- **TST-PHY-002:** Select representative objects.
- **TST-PHY-003:** Select representative characters.
- **TST-PHY-004:** Select representative creatures.
- **TST-PHY-005:** Execute applicable physical interactions.
- **TST-PHY-006:** Execute applicable chemical interactions.
- **TST-PHY-007:** Verify expected state changes.
- **TST-PHY-008:** Verify visual feedback.
- **TST-PHY-009:** Verify audible feedback where applicable.
- **TST-PHY-010:** Verify consistent results under equivalent conditions.

Acceptance criterion: Tested interactions produce the documented results within applicable tolerances.

### 17.9 Ecology test

- **TST-ECO-001:** Select representative ecosystems.
- **TST-ECO-002:** Verify species distribution.
- **TST-ECO-003:** Verify habitat validity.
- **TST-ECO-004:** Verify applicable food relationships.
- **TST-ECO-005:** Verify applicable water relationships.
- **TST-ECO-006:** Verify applicable predator and prey relationships.
- **TST-ECO-007:** Verify behaviour.
- **TST-ECO-008:** Verify simulation continuity.

Acceptance criterion: Tested ecosystems meet their documented ecological rules.

### 17.10 Onboarding test

- **TST-FAC-001:** Create a character for each faction.
- **TST-FAC-002:** Complete each starting experience.
- **TST-FAC-003:** Verify required foundational skills.
- **TST-FAC-004:** Verify navigation.
- **TST-FAC-005:** Verify quest progression.
- **TST-FAC-006:** Verify environmental interactions.
- **TST-FAC-007:** Verify cultural identity.
- **TST-FAC-008:** Identify unintended progression blockers.

Acceptance criterion: All four starting experiences are completable and introduce the required foundational skills.

### 17.11 Gameplay test

- **TST-GME-001:** Test ordinary combat encounters.
- **TST-GME-002:** Test hostile mobs.
- **TST-GME-003:** Test monsters.
- **TST-GME-004:** Test elite encounters.
- **TST-GME-005:** Test world bosses.
- **TST-GME-006:** Test dungeon bosses.
- **TST-GME-007:** Test raid bosses.
- **TST-GME-008:** Test quest completion.
- **TST-GME-009:** Test exploration rewards.
- **TST-GME-010:** Test character progression.
- **TST-GME-011:** Test mount acquisition.
- **TST-GME-012:** Test mounted movement.
- **TST-GME-013:** Test flight.
- **TST-GME-014:** Test physical and chemical gameplay interactions.

Acceptance criterion: All tested mandatory gameplay paths are completable without unresolved critical defects.

### 17.12 Visual verification

- **TST-VIS-001:** Capture actual gameplay images.
- **TST-VIS-002:** Capture actual gameplay video.
- **TST-VIS-003:** Use normal gameplay camera positions.
- **TST-VIS-004:** Inspect dense cities.
- **TST-VIS-005:** Inspect rural settlements.
- **TST-VIS-006:** Inspect forests.
- **TST-VIS-007:** Inspect mountains.
- **TST-VIS-008:** Inspect deserts.
- **TST-VIS-009:** Inspect wetlands.
- **TST-VIS-010:** Inspect coastal environments.
- **TST-VIS-011:** Inspect floating islands.
- **TST-VIS-012:** Inspect underground environments.
- **TST-VIS-013:** Inspect interiors.
- **TST-VIS-014:** Inspect daytime lighting.
- **TST-VIS-015:** Inspect night lighting.
- **TST-VIS-016:** Inspect golden-hour lighting.
- **TST-VIS-017:** Inspect adverse weather.
- **TST-VIS-018:** Inspect crowded NPC scenes.
- **TST-VIS-019:** Inspect combat scenes.
- **TST-VIS-020:** Compare the results with approved design references.
- **TST-VIS-021:** Record visual differences.
- **TST-VIS-022:** Correct unintended visual differences.
- **TST-VIS-023:** Do not use concept images as gameplay verification evidence.

Acceptance criterion: Actual gameplay meets the documented visual requirements. Record any subjective design differences that require human approval.

### 17.13 Multiplayer test

- **TST-NET-001:** Connect multiple test clients.
- **TST-NET-002:** Verify shared player state.
- **TST-NET-003:** Verify shared NPC state.
- **TST-NET-004:** Verify shared creature state.
- **TST-NET-005:** Verify shared environmental interactions.
- **TST-NET-006:** Verify combat synchronisation.
- **TST-NET-007:** Verify quest synchronisation where applicable.
- **TST-NET-008:** Disconnect a test client.
- **TST-NET-009:** Reconnect the test client.
- **TST-NET-010:** Verify state restoration.
- **TST-NET-011:** Measure network performance.

Acceptance criterion: Tested multiplayer sessions maintain consistent authoritative state and support required recovery operations.

### 17.14 Performance test

- **TST-OPT-001:** Test dense urban environments.
- **TST-OPT-002:** Test wilderness environments.
- **TST-OPT-003:** Test vertical settlements.
- **TST-OPT-004:** Test crowded interiors.
- **TST-OPT-005:** Test combat encounters.
- **TST-OPT-006:** Test adverse weather.
- **TST-OPT-007:** Test rapid movement.
- **TST-OPT-008:** Test airborne movement.
- **TST-OPT-009:** Test world streaming.
- **TST-OPT-010:** Measure client performance.
- **TST-OPT-011:** Measure server performance.
- **TST-OPT-012:** Compare measurements with approved performance budgets.

Acceptance criterion: Measured performance meets the established budgets on the specified target hardware.

### 17.15 Long-duration test

- **TST-LNG-001:** Execute extended simulation sessions.
- **TST-LNG-002:** Monitor memory usage.
- **TST-LNG-003:** Monitor entity counts.
- **TST-LNG-004:** Monitor population consistency.
- **TST-LNG-005:** Monitor schedule consistency.
- **TST-LNG-006:** Monitor navigation failures.
- **TST-LNG-007:** Monitor state synchronisation.
- **TST-LNG-008:** Monitor performance degradation.
- **TST-LNG-009:** Identify accumulating errors.
- **TST-LNG-010:** Verify state recovery after restart.

Acceptance criterion: No unresolved critical stability defects during the documented test duration.

## 18. RELEASE ACCEPTANCE

- **REL-001:** Complete all mandatory implementation requirements.
- **REL-002:** Verify all mandatory requirements.
- **REL-003:** Correct all critical defects.
- **REL-004:** Correct all release-blocking defects.
- **REL-005:** Record remaining non-blocking defects.
- **REL-006:** Complete integration tests.
- **REL-007:** Complete gameplay tests.
- **REL-008:** Complete multiplayer tests.
- **REL-009:** Complete performance tests.
- **REL-010:** Complete long-duration tests.
- **REL-011:** Verify persistent state.
- **REL-012:** Verify deployment procedures.
- **REL-013:** Verify recovery procedures.
- **REL-014:** Verify required asset licences.
- **REL-015:** Verify production configuration.
- **REL-016:** Remove unintended development placeholders.
- **REL-017:** Produce a verified release build.
- **REL-018:** Produce the final requirement verification record.
- **REL-019:** Produce the final performance report.
- **REL-020:** Produce actual gameplay evidence.
- **REL-021:** Record requirements that need human artistic approval.
- **REL-022:** Do not declare final acceptance while mandatory requirements remain unverified.

## 19. FINAL EXECUTION PROCEDURE

Execute the following procedure:

1. Inspect the repository.
2. Identify the current production state.
3. Read the approved design material.
4. Identify verified requirements.
5. Identify incomplete requirements.
6. Identify failed requirements.
7. Identify dependencies.
8. Establish the implementation order.
9. Implement the next required production batch.
10. Integrate the implementation.
11. Execute applicable tests.
12. Inspect actual gameplay.
13. Measure applicable performance.
14. Correct defects.
15. Execute regression tests.
16. Commit verified changes.
17. Update the production record.
18. Repeat the procedure.

Do not repeat verified work without a technical reason.

Do not stop production because one independent requirement is blocked.

Do not substitute documentation for implementation.

Do not substitute implementation for verification.

Do not substitute generated statistics for measured results.

Do not substitute promotional images for gameplay evidence.

Maintain the approved project scope.

Maintain the approved artistic direction.

Maintain the approved physical and chemical gameplay systems.

Maintain the approved geographical extent.

Maintain the required persistent population.

Maintain compatibility with the shared character production pipeline.

Continue until all mandatory requirements pass verification.

If an external dependency prevents further progress, record the dependency and the affected requirement identifiers.

Continue all unaffected production work.
