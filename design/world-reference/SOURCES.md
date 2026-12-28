# Sources and measurement notes

[Study guide](README.md) · [Plate index](INDEX.md) · [Field study](MEASUREMENTS.pdf) · [Catalogue](catalog.json)

This is a visual study for design review, assembled on 28 December 2026. Image IDs are stable within this edition. The catalogue lists the stored file, dimensions, SHA-256 digest, source, observation and design reading. The images belong to their respective rights holders. World of Warcraft material is credited to Blizzard Entertainment and The Legend of Zelda material to Nintendo. Follow individual file pages for any additional credits. No licence to reuse the art in a game or in marketing is implied. Keep this directory separate from the runtime, asset imports and release bundles.

## W001–W110 · World of Warcraft, The Burning Crusade

[The starting view](<https://noclip.website/#WorldOfWarcraftBC/Silvermoon%20City,%20Eversong%20Woods-828395;ShareData=Aua9iW,m21VWTFtWg%287Qh=>) is W001. The Silvermoon scene label stays in its URL even though the camera is beneath Duskwither Spire. The browser renders multiple places on one outdoor map. The scene name in a saved link selects the initial loading area. The saved pose determines the view.

The survey covers all twelve default landings on the linked 828395 map in the [noclip scene list](https://github.com/magcius/noclip.website/blob/main/src/WorldOfWarcraft/scenes.ts), plus approaches, overhead views, reverse views and views from below. It samples three geographically separate regions. It does not cover every map tile, interior, instance, other continent or expansion.

| Region | Default landing views | Additional coverage |
|---|---|---|
| [Quel’Thalas](notes/quel-thalas.md) | [Sunspire](notes/quel-thalas.md#w008), [Silvermoon City](notes/quel-thalas.md#w014), [Tranquillien](notes/quel-thalas.md#w037) | Duskwither Spire, Fairbreeze, the Dead Scar, the Ghostlands boundary, the coast and Quel’Danas |
| [Azuremist Isles](notes/azuremist.md) | [Ammen Vale](notes/azuremist.md#w044), [The Exodar](notes/azuremist.md#w052), [Blood Watch](notes/azuremist.md#w058) | Ammen Ford, Azure Watch, Fairbridge Strand, Kessel’s Crossing |
| [Outland](notes/outland.md) | [The Dark Portal](notes/outland.md#w061), [Cenarion Refuge](notes/outland.md#w074), [Shattrath](notes/outland.md#w077), [Telaar](notes/outland.md#w085), [Area 52](notes/outland.md#w105), [Black Temple](notes/outland.md#w110) | Hellfire Peninsula, Zangarmarsh, Terokkar Forest, Nagrand, Blade’s Edge Mountains, Netherstorm and Shadowmoon Valley |

### Camera and terrain

- Images are 1440 × 810 captures of the [noclip.website](https://noclip.website/) WebGL canvas. The interface is excluded. Vertical field of view is 60°. Daylight was held at viewer time 1500 for the survey. Lighting, object animation, fog and streamed tiles can differ on reopening. Wait for the landscape to load. A blank far edge may be a loading boundary.
- The [saved viewer poses](https://github.com/magcius/noclip.website/blob/main/src/SaveState.ts) are available through **Reopen camera** under each W image. The [AzerothCore location list](https://github.com/azerothcore/azerothcore-wotlk/blob/master/data/sql/base/db_world/game_tele.sql) helped locate named sites. The screen evidence and measurements come from the linked viewer.
- XYZ are camera coordinates in map units. X increases north, Y west, Z upwards. Bearings are clockwise from north. Positive pitch looks up. Downward views use north at the top. They retain perspective. A tall roof appears larger than the ground underneath.
- The offline compare tool reports horizontal camera separation as the length of the XY displacement and signed change in elevation from the first camera to the second. It makes no claim about walking distance between pictured objects. Comparisons across separated lands have no travel meaning.
- The viewer has a free camera. It cannot establish character clearance, collision, quest order, NPC behaviour, mount speed or the live client’s draw distance. Keep all W units distinct from Veyr metres.

### Measuring a span

Take two downward pictures at equal height and orientation, translated 10 map units east. A point on a horizontal plane shifts left by *d* pixels. If a length on that same plane spans *p* pixels, its estimate is **10 × p / d**. The focal length cancels. Use the local shift for each surface. A raised bridge deck changes the scale between the approach and the crown.

| Evidence | Endpoints or scan line in the first frame | Span in px | Shift in px | Approximate map units |
|---|---|---:|---:|---:|
| [W017](notes/quel-thalas.md#w017) / [W018](notes/quel-thalas.md#w018) · paving | x 655–794 at y 165 | 139 | 130.4 | 10.7 ± 0.3 |
| Same · lower cobbles | x 624–789 at y 540 | 165 | 130–131 | 12.6 ± 1.0 |
| Same · planting centres | (414,690) to (1042,695) | 628 | 132–133 | 47.4 ± 1.5 |
| [W035](notes/quel-thalas.md#w035) / [W036](notes/quel-thalas.md#w036) · north end | x 665–806 at y 99 | 141 | 152.2 | 9.3 ± 0.3 |
| Same · middle of deck | x 657–761 at y 420 | 104 | 169 | 6.2 ± 0.2 |
| Same · end to end in plan | (737,82) to (681,798) | 718 | about 150 at the ends | 47.9 ± 0.7 |

Pixel origins are at top left. The middle of the deck shifts to x 488–592 in W036. The ± values are approximate reading allowances for edge selection, material transitions and uncertain centres. They are not statistical confidence intervals. The length uses similar end heights and excludes the extra distance over the arch. The planting measurement is centre to centre. Neither quantity is unobstructed floor width.

### Measuring an approach

[W010–W013](notes/quel-thalas.md#w010) face north with +3° pitch and camera elevations 26, 22, 20 and 24. [W062–W065](notes/outland.md#w062) face east with +4° pitch at elevation 95 throughout. Each set advances 50 horizontal units per step. Only the second holds elevation constant. Varying ground elevation, scene scale and framing preclude a controlled comparison of the two environments.

At image row 330, the green aperture spans roughly x 634–801, 623–812, 602–824 and 580–839. Divide those widths by 1440 to obtain **11.6%, 13.1%, 15.4% and 18.0%**. The luminous edge is soft. This is a one-dimensional screen measure. It says nothing about percent of target area exposed or the first moment someone recognises the portal.

### Cutting through Halaa

[W090](notes/outland.md#w090) is centred at X −1563, Y 7945. [The 136 terrain samples](halaa.csv) follow a north–south line at Y 7945 from X −1220 to −1895 inclusive, at five-unit intervals. Each sample records the height of the nearest loaded terrain vertex in plan, rounded to two decimals. The horizontal coordinates are the sample requests. The highest value is −3.51 and the lowest −108.35. **104.84 units** is their range, including submerged ground. Water surfaces, houses, bridges and other objects are excluded. The profile in the field study stretches the vertical axis for readability. It cannot establish a walkable slope or a fall distance.

## Z001–Z287 · The Legend of Zelda, Breath of the Wild

The [Zelda Wiki gallery](https://zeldawiki.wiki/wiki/Gallery:Breath_of_the_Wild) supplied **287 image entries** in gallery order. All are represented, including repeats of a composition, box variants, logos, exhibits and other non-landscape subjects. This snapshot covers the images on that page. It does not recurse through links to separate galleries, file revision histories or videos.

| Range | Entries | What the source can support |
|---|---:|---|
| Z001–Z044 | 44 | Packaging and editions. Compare framing, typography and visual hierarchy. |
| Z045–Z089 | 45 | Illustrations, people, enemies and equipment. Study silhouettes, proportions and contact points. |
| Z090–Z153 | 64 | Concept art. Trace proposed spaces and alternatives. A sketch can differ from built terrain. |
| Z154–Z169 | 16 | Logos and expansion artwork. Test legibility at reduced sizes. |
| Z170–Z271 | 102 | The gallery’s screenshots section, including early demonstrations, promotional footage and social posts. Compare body, sightline and terrain in the same frame. |
| Z272–Z287 | 16 | Exhibits and other material. A photographed installation has its own physical scale. |

Each entry links to its individual wiki file page and full source image. Stored WebP reference copies use quality 86 with a maximum long edge of 1280 px, reduced to 800 px for Z001–Z044 and Z154–Z169. Smaller images retain their dimensions. No promotional scene has a calibrated world scale here. Avoid converting the pixel height of a distant door into metres from a nearby figure. A useful comparison requires both to be at roughly the same depth and the feet and threshold to share a surface.

## Project baseline

The [cart road](../../karna/src/varld/foundry.rs), [destination](../../karna/src/varld.rs), [load](../../klient/src/modeller/spill.rs) and [movement constants](../../karna/src/kropp.rs) are read at revision [46b29a9](https://github.com/Jtensetti/breating-in-the-open/commit/46b29a9492553f59b76cebecd7ea9549aab04795). The design vocabulary is used as an analytical framework. The visibility experiments in the [guide](README.md) are proposals for Veyr. No claim about Nintendo’s or Blizzard’s internal authoring tools, design intent or playtest results follows from a still image.
