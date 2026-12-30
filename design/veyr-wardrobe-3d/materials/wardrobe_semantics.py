"""Refine ONLY known opaque dye sections in the Veyr wardrobe.

Names identify an artistic response family, not a physical composition claim.
A section can mix several pigments or components. Explicit, ambiguous mixed
sections remain in the queue until face masks exist. The package's exact
SHA-checked overrides still take precedence over every rule in this module.
"""
import re

# Same field order as build_library.SPECS. Reuse existing packed maps.
EXTRA_SPECS = {
    # Trim is not the anatomy of its wearer. See src/v210.py, v212.py, v425.py.
    "fur_trim": ("fur", .87, 0, .74, .26, .70, .29, .81, .78, 0, .62, .68, "fur", .084),
    # horn_garden.crown uses radial leaf blades and separately modeled bark stems.
    "foliage": ("skin", .53, 0, .17, .12, .16, .69, .41, .67, 0, .68, .47, "soft", .13),
    # Non-metal parts of equipment such as shell inserts, molded cases, and guards.
    "hard_shell": ("ceramic", .52, 0, .29, .11, .04, .72, .46, .06, 0, 0, .45, "hard", .12),
    "jewel": ("ceramic", .27, 0, .09, .06, 0, .65, .34, 0, 0, 0, .25, "hard", .08),
    "cordage": ("weave", .79, 0, .46, .17, .65, .28, .61, .8, 0, .46, .65, "cloth", .052),
    "embroidery": ("silk", .57, 0, .36, .12, .46, .41, .52, .69, 0, .41, .59, "cloth", .062),
}

# Exact labels after removing only a leading body side and indexing digits.
# This intentionally does not match arbitrary substrings: "earring" is not
# an ear, "ivory" can be a shirt colour, and a "tail" can be a garment.
_RULES = {}


def _assign(family, labels):
    for line in labels.strip().splitlines():
        for label in line.split('|'):
            label = label.strip()
            if label:
                if label in _RULES:
                    raise ValueError(f"Conflicting material rules for {label!r}")
                _RULES[label] = family


_assign('hair', """
copper fall|dark ringlets|platinum bob|copper crop|ringlets|peppered chin
swept dreadlocks|split whiskers|mane|blonde bob|close ivory curls|curled crown
""")
_assign('skin', """
torso and clavicles|clavicles and abdomen|sternum and abdomen|clavicles and back
freckled elbow|breastbone and abdomen|old diagonal scars|mycelium markings|speckled torso
violet torso|stardust|reed tattoos|healed brow cut|scar|cheek paint|freckles
""")
_assign('scale', """
nuchal knobs|speckled breast and belly|granite spots and nuchal knobs|scaled foot
scaled shank|splayed foot|speckled coil|port spiral|quay spiral
""")
_assign('feather', """
ostrich plume|blue race plume|russet plumes|blue plume|white plume|riding feathers|feather fan|ankle down
""")
_assign('fur_trim', """
fur brim|fur tips|ermine|ermine tips|fur border|fur seal|shearling brace
""")
_assign('foliage', """
inner leaves|outer leaves|autumn foliage|autumn shoots|seasonal leaves|autumn leaves
green shoots and buds|sepals|mycelium and fruiting bodies
""")
_assign('wood', """
upright rods|woven rim|woven roots|berry stems|living antler|alder antler|toggle peg #
""")
_assign('cordage', """
hip cord|rope coil|loose cord|line coil|woven y|knotted rope ends|keeper cord
rope fall|shoulder ropes|lariat|climbing coil|reef knot|hemp rope coil|double rope belt
cross lashings|lacing|knotted laces|shoe laces|running laces|side laces|woven belt
braided chin cord|plaited rope sandal|hip knot and woven ends
""")
_assign('canvas', """
woven crown and band|wide woven brim|perforated straw crown|turned straw brim|wound end
canvas line satchel|woven petticoat|moss binding|runner patch|saffron waist|folded ochre
notched waist
cropped oilskin|oilskin|rain shingle|knee patch|rear kit|side kit|field case|rescue case
reinforced seat|back load tab|front buckle and breast tab|swab bag
web belt|ivory apron|patchwork|patched knee|darned knee|knee repair|elbow darn
""")
_assign('leather', """
foot binding|wrist bands|temple strings|garter|side cinches|wing roots|wing hinges
reinforced wing apertures|ferry bag|hip return|elbow gusset|round knee guard|reinforced crossing
red girth|riveted vambrace|knee shell|side closures|coach braces
suspenders|purse|map case|seat reinforcement|knee reinforcement
toe cap|visor strap|pointed hide apron|deerskin breeches|bell slipper|dance slipper
embroidered slipper|sole|sea green cinch|front buckles
""")
_assign('linen', """
diagonal overlap|pale knot|shoulder join|hip knot|crimson ends|loop fastenings
facing|cream hip cloth|cream hip panel|gathered band|olive top|gathered hip|black overskirt
pleated brim|folded shoulder|shoulder fall|bolero|ochre brim|waist cord|zip tape
olive smock|cream blouse|claret underskirt|knotted kerchief|striped back panel|side gather
clove seat|deep turn-up|seat and shoulders|gathers|brim|turban|cross fastening
scalloped edge|scallops|pleats|button loops|button stand|piping|round trim|rib fasteners
bound edges|diagonal binding|saffron underskirt|wind-curled brim|calf bindings
cream underblouse|petticoat|clasped shoulder fall|replacement seat|vented stock
teal knot|gathered petticoat|harvest knot|green pleats|apricot pleats|flounce
pale stock|hip frogs|crossed frog closures|gathered waist and fly|open jerkin
cross bindings|side darning|crimson chevron band|swept brim|winter spire
crossed and lifted overskirt|long striped underskirt|folded kerchief|laurel selvage
leaf edged shoulder panel|offset facing|pier knot|lapped panel|overlapping front
pointed front overlap|side gusset|turquoise shoulder|back tab|diagonal closure
inner folds|kneeband|plum back|plum front|tan bow|charcoal gathers|bow|peplum
inner indigo|folded back|west fall|dark underlayer|raised ridges|red gathered seat
ochre work blouse|split forepart|standing undercollar|vent panel|flowered kerchief
copper ticking|first winter return|gathered undersleeve|overlapping hip pleats
violet leaf facings|leaf binding|centre back facing|cross grain overskirt|waist knot
crossed kilt|hip panel|diagonal facing|racing panel|rolled riding brim|curved green brim
five frogs|knee panel|tilted race brim|bottom checked fold|middle checked fold|top checked fold
channel stays|rear checked loops|thick offcut|bindings|hip kerchief|turned fold|upper bindings
spoon cloth #|flounces|long right fall|falling waves|copper flounces|cream scallops
green swags|winter column|lined torso|raised overskirt|rolled knicker|lower brim
upper brim|seat facing|pointed front|raised shoulder|back tuck|open cherry fold
gathered chemise|split back and cream binding|crossover fly|four knotted frogs
pale underskirt|side panels|ochre gores|gusset and buttons|pleated ventilation gusset
split undercoat|red loop closures|short peak|side knot|blue kerchief|open gusset
cross fold|rear opening|side insert|yellow gusset|wedding frogs
joined seat and gathered legs|seat and gathered legs|double bow and tails|fringed tails
front tails|checked tail|square tail|knotted neckerchief|muslin neckline|gathered neckline
pleated ruff|lace collar|lace cuff|pointed lace|top lace|ankle binding|hair ribbon
ivory shirt|ivory bib|ivory sash|ivory folds|ivory crossing fold|crossed throat cloth
cloth belt|pleated belt|jacquard belt|saddle breeches|cream saddle breeches
laced bodice|laced breeches|laced placket|shirt and laced waistcoat|fringed front
hip fringe|hip knot and fringed ends|hip knot and lozenge fringe|individual kerchief fringes
knot and fringed ends|two fringed falls|gathered side knot and tails|sash knot and tails
""")
_assign('silk', """
swags|midnight bow|waterfall|midnight cascade|half stole|outer fall|damask|gold cords
burgundy gathering bows|slit piping|heart knot|wrist gold|ivory tassel|ivory edging
ivory piping|sapphire fringe|gold tassel #|sheer piping
""")
_assign('embroidery', """
rearing horse|poppy at vent|embroidered wrist|embroidered point|back emblem|gold vines
embroidered poppies|mirror sprays|rear piping|fern scroll|front wheat
canal vine|vine border|company ship|lovebirds|twin fish|brow stars|funnel trim|lotus
winter star|flower spray|wrist flower|thigh inlay|floral point
embroidered swallow|galloping foal|red star|wheat spray|pale branch|chevrons
gold tree|gold scrolls|boughs|gold waves|gold repairs|gold sunset and embroidered peaks
front sprig|shoulder piping|embroidered pony|gold grain on fir|pale ash tree on centre back
track stripes|topstitching|floral stripe|pale branches|racing cord|panel shoots
summer wheat|mounted scrolls|petal piping|golden sprig|reversible blue vine|flower border
soot and back flowers|insignia #|embroidered tree of kharoven|paired sailor leaves
hop cones and leaves|raised cornflowers|red horse|gold flowers|apple and sprig
cream magnolias in relief|panel of the two stallions|moon half|birds and posy
gold stems|embroidered birds|slipper vine|leg sprays|leg threads|arm threads
body piping|armhole piping|sleeve leaves|piping #|braided brim band and tassel
""")
_assign('jewel', """
lake stone|green stone|long pearls|torque and stone|jade clasp|garnets|channel pendant
ruby pin|front pearls|rear pearls|pearls|inner pearls|outside pearls|beads
jewel pin|pendant|pearl drops|turquoise drops|sunburst clasp|slipper settings|pearl closures
ruby drop|long drops|jade hoop|ear drops|earring|earrings|ear drop
necklace|paired drop earrings|leg jewels|pearl crown|ruby crown
""")
_assign('glass', """
smoke glasses|inlaid lenses|azure sockets|amber vial|glacier spectacles
brass sight|sight strip
""")
_assign('ceramic', """
carved mask|shell mask|pearl mask with raised brow|brow ridges|tactile ridges|five carved bars
pauldron #|singing mandible|oval mask with two tactile crests
""")
_assign('rubber', """
visor gasket|coolant|tube ribs|wrist joint|lead coil|carbon socket
""")
_assign('hard_shell', """
outer pad|inner pad|knee guard|battery|air tank|pressure dial|thigh plate|fixed grille
vent bezel|elbow plate|greave|greaves|power coil|signal blaze|shin shell|battery vent
back battery|orange hinge plates|elbow guard|knee shield|forearm plate|ear receiver
earpiece|ankle armour|platform guard|knee plate|elbow pivot|altimeter
""")

# Plate-specific choices based on the actual authoring modules. Unprefixed
# labels remain exact words or phrases, not subsequences in unrelated labels.
_BY_PLATE = {}


def _plate(codes, family, labels):
    for code in codes.split():
        for label in labels.split('|'):
            key = code, label
            if key in _BY_PLATE:
                raise ValueError(f"Duplicate plate material rule {key}")
            _BY_PLATE[key] = family


# Hornfolk and forest guardians. Source horn_garden.py branches in BARK,
# not metallic forks; upper garment layers in horn_women.trunk can expose
# skin through their central split. Plate V425 is fully covered.
_plate('V117 V217 V317 V417 V122 V222 V322 V422','wood','forks|antler')
_plate('931','wood','antler')
_plate('V425','linen','fitted torso')
_plate('V125 V225 V325 V405','composite','fitted torso')
_plate('V322','wood','between ribs')
_plate('V213','leather','brace|brace disc')
_plate('V313','skin','foot')
_plate('V105','linen','upper')
_plate('V217','linen','open green crown')
_plate('V222','fur_trim','fur seal')
_plate('511','skin','broad torso')
_plate('311','skin','torso')
_plate('332','skin','orchard worker torso')
_plate('522','skin','wrist')
_plate('521','linen','woven petticoat')
_plate('122','wool','diagonal overlap')
_plate('411','leather','riveted knee shell')
_plate('412','leather','front brace|y back brace')
_plate('413','canvas','elbow darn|knee repair')
_plate('422','leather','crimson chevron band|swept brim')
_plate('V221','leather','brace|wound roll')
_plate('V116','ceramic','guarded gauntlet|pauldron #')
_plate('V116','composite','lamellar row #|vambrace|amber visor')
_plate('812','leather','map case')
_plate('813','leather','brace|rear brace')
_plate('832','leather','three breast buckles')
_plate('713','leather','suspenders')
_plate('721','fur_fox','copper mask and whisker pads|red brush with ivory tip')
_plate('733','fur_fox','fox cub')
_plate('743','fur_fox','cub mask')
_plate('V307','fur_fox','bare treadle paw')
_plate('V407','fur_trim','fur border')
# Knytling faces, hands, knees and tails. Arms on 212,222,232 use the same
# reed/lime palette as their scalps. V121 has one mechanical palm.
_plate('212','scale','grip')
_plate('222','scale','grip|palm|curl')
_plate('232','scale','grip|shin')
_plate('233','scale','curl')
_plate('221','scale','saddler portrait')
_plate('231','linen','shoulder')
_plate('212','canvas','front brace|rear brace')
_plate('213','wood','diamond slides|four hole fastener')
_plate('V102','leather','guard|thigh case')
_plate('V123','hard_shell','guard')
_plate('V210','fur_trim','russet cap|earflap')
_plate('V310','ceramic','sample #')
_plate('V302','scale','wrist')
_plate('V121','skin','shoulder')
_plate('V121','leather','reinforced crossing')
_plate('V101','leather','temple strings|wrist bands')
_plate('V109','leather','riser')
_plate('V218','silk','fan leaves|navy fan')
_plate('V214','canvas','open crown')
_plate('643','scale','web')
_plate('613','canvas','blue braces')
_plate('613','scale','shank')
_plate('V214','scale','tarsus')
_plate('313 323 333 343','leather','bound slot')
_plate('311 331','leather','wing sockets')
_plate('342','leather','reinforced wing apertures')
_plate('322','leather','wing hinges')
_plate('321','hard_shell','gold wing apertures')
_plate('V403','silk','midnight bow')
_plate('S101','canvas','yellow tabs')
_plate('V112','linen','swab bag')
_plate('V209 V309 V409 V202 V402 V102 V104 V404','linen','leg')
_plate('V109 V302','composite','leg')


# Ornament responses cover surface decoration, not underlying garments.
# Sources include v209, v223, v302, v309, v320, v324, v424, m721 and m831.
_assign('embroidery', """
rosette|back sprays|lilies|shoulder flowers|stem border|peonies|canal trunk|canal branches
flower on back|tulips|brim flowers|climbers|scarlet shoots|flowers|apple blossoms
pear spray|front lilies|shoulder roses|shoulder flower|tulip|poppy|blue flax spray
scarlet feather grass|tool flower|gilt rosette|sprays|gilt sprig|setting sun|stirrup braid
removable ankle braid|toe flower|fan spray|chest tree|boot lilies|boot thistle|boot wheat
boot vine|boot fern|boot stitching|boot piping|saddle lilies|shoe flower|shoe leaves
""")
_assign('jewel', """
ferry brooch|canal brooch|bough brooch|tide brooch|side medallions|long medallion
short medallion|hip clasp|bell pendant|sunburst pin|violet clasp|moon clasp|pilot clasp
sun pin|circlet|seed drops|sun wheel pin|low shell clasp|brass rose
river pin|compass clasp|star compass|gilt leaves|round flower buckle|waist oval
dorsal beads|bun pins|hair brooch|nape clasp|plait clasp|shoe clasp
""")
_assign('hard_shell', 'shoulder plate|foil insert|thermal camera|vent|forearm guard')
_assign('cordage', 'nape cords|nape ropes|crossed laces|laces')
_plate('V213 V313 V413','skin','torso')
_plate('V117 V217','leather','fastenings')
_plate('V317 V417','cordage','fastenings')
_plate('V120','linen','point #')
_plate('V205','linen','feather ferrule')
_plate('V301','foliage','berry wreath|cherry #')
_plate('V110','composite','twin inspection lenses')
_plate('V210','hard_shell','bell #')
_plate('V221','leather','ridge pins')
_plate('V212 V122 V424 331','linen','shoulder')
_plate('512 531 931','linen','shoulder piece')
_plate('V101','hard_shell','index|middle|ring|little|thumb')
_plate('V102','leather','angular binding')
_plate('S107','hard_shell','front case|rear case|side case')
_plate('V112','leather','back zip|front zip')
_plate('V121','skin','palm')
_plate('S401','hair','nape knot')
_plate('831','linen','nape knot')
_plate('841','silk','offset front and chest')
_plate('841','jewel','five paw-wide clasps')
_plate('713','canvas','tail vent button tab')
_plate('442','linen','chest knot')
_plate('S101 V118','linen','leg zip')
_plate('V219','silk','sun fan')
_plate('V223','silk','fan')
_plate('V316','silk','green fan')
_plate('V407','silk','winter fan')
_plate('V413','silk','shoulder fan')
_plate('V201','jewel','brim leaves|teal choker')
_plate('V303','linen','floral headband')
_plate('V308','foliage','ear wreath')
_plate('V305','linen','strip #')
_plate('V112','ceramic','red sweep')
_plate('V202','jewel','gold clasps')
_plate('V223','embroidery','gold edges')
_plate('V122','linen','suspension')
_plate('S301','linen','bell')
_plate('S402','embroidery','rose')
_plate('V302','hard_shell','button row')
_plate('313','leather','side fasteners')
_plate('322','leather','side fastenings')
_plate('323','hard_shell','domed buttons')
_plate('333','hard_shell','centre buttons')
_plate('V107','leather','hinge tab')
_plate('V307','cordage','six hooked clasps')


# work_v311.py and work_v411.py separate trim, containers, and pearls.
_plate('V311','canvas','hop bag')
_plate('V311','embroidery','hops')
_plate('V411','hair','wave')
_plate('V411','jewel','bars|order')
_plate('V319','silk','pale cascade')
_plate('V423','jewel','choker')
_plate('V423','hard_shell','rigid rim')
_plate('V118','leather','patent dress|patent collar|patent overlap|smoke insert')
_plate('V206','embroidery','signal yellow')
_plate('V214','hard_shell','finial #')
_plate('332','cordage','press toggles')


def refine(code, name, mat, people, family, policy):
    """Return family + review status for one close primitive, before overrides."""
    if mat.get('name') != 'Dyed surfaces' or policy == 'mixed-review':
        return family, policy
    # elf_women k=0 has exactly one mechanical hand.
    if code == 'V101' and name == 'Left hand':
        return 'hard_shell', 'semantic'
    label = re.sub(r'^(left |right )', '', name.casefold())
    label = re.sub(r'\b[0-9]+\b', '#', label)
    choice = _BY_PLATE.get((code, label))
    if choice is None:
        if label == 'crown' and people in ('Wingfolk', 'Elves'):
            choice = 'hair'
        elif people == 'Wingfolk' and label in ('wing sockets', 'wing socket'):
            # wing_cuts.finish / orchard_flight: opaque sockets, distinct from
            # transparent, separately authored wing membranes.
            choice = 'hard_shell'
        elif people == 'Wingfolk' and label in ('pollen', 'four antennae', 'sensory antennae',
                                                 'inner antenna', 'outer antenna'):
            choice = 'skin'
        elif people == 'Shadowfolk' and label in ('crescent', 'moon inlay'):
            choice = 'jewel'
        elif people == 'Shadowfolk' and label in ('mask seat', 'violet mask seat', 'dark mask seat'):
            choice = 'hard_shell'
        elif label in ('joined legs and scaled ankles', 'joined chest and wing roots'):
            choice = 'composite'
        elif label in ('joined seat and gathered legs', 'seat and gathered legs'):
            choice = 'linen'
        elif label in ('profile', 'portrait') and people in ('Hornfolk', 'Wingfolk'):
            choice = 'composite'
        elif label == 'leg' and people == 'Knytlings' and code in ('S402','V210','V410'):
            choice = 'linen'
        elif re.fullmatch(r'(?:upper|middle|lower|toggle) loop(?: #)?',label):
            choice = 'cordage'
        elif label in ('lower toggle', 'upper toggle', 'middle toggle'):
            choice = 'wood'
        elif label in ('sash', 'hat band', 'soft shoe'):
            # No change. Matching here only with an exact predicate prevents
            # future generic rules from treating footwear as a soft body part.
            return family, policy
        elif re.search(r'\b(embroidered|embroidery|topstitching|piping|selvage)\b',label) and policy == 'unresolved-review':
            choice = 'embroidery'
        else:
            choice = _RULES.get(label)
    if choice is None:
        return family, policy
    if choice == 'composite':
        return choice, 'mixed-review'
    return choice, 'semantic'
