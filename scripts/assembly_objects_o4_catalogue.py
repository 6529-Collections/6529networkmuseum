"""Catalogue text for object batch O4 of lot 6529NM.2026.007.

One entry per work, keyed by schedule number.  The builder in
``assembly_objects_o4.py`` combines these entries with the chain, metadata and
media evidence to write the object, technical and rights records, the Work
entities and the object entries.

Each entry gives the facts the evidence cannot supply on its own: the creator
and their reserved ARTIST identity, the date and its source, the medium as
seen, the label, the alt text, what the condition check saw, and the outside
sources the label relies on.  Every date and every statement in a label comes
from the token metadata, the Wave decision, a source listed under ``sources``,
or the Museum's own looking.
"""

from __future__ import annotations

# Date tuples: (display, earliest, latest, status, basis).  ``basis`` names the
# source of the date and is repeated in the Work entity's evidence.
# An optional ``title_basis`` (note, sources) says where a title that is the
# token's own name comes from, where another source titles the work otherwise;
# the Work entity carries it as ``profile.title_basis``.
UNDATED = ("n.d.", None, None, "not_established", "No date in the token metadata or the cited sources.")

WORKS: dict[int, dict] = {
    4: {
        'creator': 'Pietro Paolini',
        'artist_line': 'Pietro Paolini (Italian, born 1981)',
        'artist_id': '6529NM-ART-0146',
        'date': ('2010', '2010-01-01', '2010-12-31', 'established', 'The token description dates the photograph to Bolivia, 2010.'),
        'series': 'Buscando a Bolívar',
        'medium': 'Colour photograph',
        'label': (
            'La Paz climbs a hillside under a high, broken cloud. Apartment towers line the ridge, and below them a'
            ' football pitch sits fenced and empty on an embankment of raw earth. Pietro Paolini made the '
            'photograph in 2010 on the journeys through Bolivia, Ecuador and Venezuela that became *Buscando a '
            'Bolívar* (2009–2014), years in which Evo Morales, Rafael Correa and Hugo Chávez led the three '
            'countries. The flat, even light gives the towers and the cut ground the same weight, and the city '
            'reads as a place still being built.'
        ),
        'alt': (
            'Colour photograph, a wide view of La Paz under a cloudy sky: high-rise towers along a ridge, brick '
            'buildings below, a fenced green football pitch on an earth embankment, and a road lined with parked '
            'cars in the foreground.'
        ),
        'observed': (
            'A wide colour view of La Paz: towers on the ridge, a fenced football pitch on an earth embankment, a '
            'road of parked cars in the foreground.'
        ),
        'sources': [
            ('PhMuseum, *Buscando a Bolívar* by Pietro Paolini', 'https://phmuseum.com/projects/buscando-a-bolivar-by-pietro-paolini', 'D'),
        ],
    },
    5: {
        'creator': 'Gregory Eddi Jones',
        'artist_line': 'Gregory Eddi Jones (born 1986)',
        'artist_id': '6529NM-ART-0182',
        'date': ('2023', '2023-01-01', '2023-12-31', 'established', "The token's metadata gives the years 1949 and 2023: a 1949 magazine page and a 2023 image."),
        'series': '49/23',
        'medium': 'Digital collage, an AI-generated image over a page from a 1949 photography magazine',
        'label': (
            'A rabbit in a black top hat and bow tie stares out from a black ground. Gregory Eddi Jones made the '
            'animal with an AI image generator in 2023 and, for *49/23*, laid it over page 7 of an August 1949 '
            'photography magazine, where an advertisement offers colour prints from a laboratory in Albany, New '
            'York. The old type shows through the fur. The advertisement promises faithful colour; the portrait '
            'above it shows an animal that never stood before a lens.'
        ),
        'alt': (
            'Digital collage: a white-and-black rabbit wearing a tall black top hat and a black bow tie, against '
            'black, laid over a printed 1949 magazine advertisement for colour prints whose text shows faintly '
            'through the image.'
        ),
        'observed': (
            'A generated rabbit in a top hat and bow tie on a black panel over an August 1949 magazine page (page '
            '7) advertising colour prints.'
        ),
        'sources': [],
    },
    6: {
        'creator': 'Gregory Eddi Jones',
        'artist_line': 'Gregory Eddi Jones (born 1986)',
        'artist_id': '6529NM-ART-0182',
        'date': ('2023', '2023-01-01', '2023-12-31', 'established', "The token's metadata gives the years 1949 and 2023: a 1949 magazine page and a 2023 image."),
        'series': '49/23',
        'medium': 'Digital collage, an AI-generated image over a page from a 1949 photography magazine',
        'label': (
            'A jointed robotic hand, white with black hinges, rises against a pale panel that shades from pink to '
            'blue. Behind it runs page 5 of a 1949 photography magazine: instructions for washing prints and the '
            'start of a chapter on trouble-shooting, with small example pictures captioned by cause and cure. '
            'Gregory Eddi Jones generated the hand with AI software and set it over the page for *49/23*, his 2023 '
            'series of collages on vintage photography magazines, and calls the figure the Hand of God.'
        ),
        'alt': (
            'Digital collage: a white robotic hand with black joints, fingers curled and index finger raised, on a '
            'translucent pink-to-blue panel over a 1949 printed page about washing photographic prints and '
            'correcting common errors.'
        ),
        'observed': (
            'A generated robotic hand on a pink-to-blue translucent panel over a 1949 magazine page (page 5) on '
            'print washing and trouble-shooting.'
        ),
        'sources': [],
    },
    7: {
        'creator': 'Gregory Eddi Jones',
        'artist_line': 'Gregory Eddi Jones (born 1986)',
        'artist_id': '6529NM-ART-0182',
        'date': ('2023', '2023-01-01', '2023-12-31', 'established', "The token's metadata gives the years 1949 and 2023: a 1949 magazine page and a 2023 image."),
        'series': '49/23',
        'medium': 'Digital collage, an AI-generated image over a page from a 1949 photography magazine',
        'label': (
            'A woman in a pale green dress walks along a shore toward the front of the picture, a stick in her '
            'right hand and a crown of yellow and silver on her head. Gregory Eddi Jones generated the figure with '
            'AI software and laid it over the contents page of a 1949 issue of *Popular Photography*, whose '
            'masthead and list of articles remain legible behind her. Jones calls her the Fisher Queen, and the '
            'page is the first in *49/23*. Her face carries the small distortions of a generated image.'
        ),
        'alt': (
            'Digital collage: a woman in a sleeveless pale green dress and a yellow crown walks on a beach holding '
            'a stick, overlaid on the contents page of a 1949 Popular Photography magazine whose masthead and '
            'article list show through.'
        ),
        'observed': (
            'A generated woman in a green dress and yellow crown on a shore, over the contents page of a 1949 issue'
            ' of Popular Photography (page 1).'
        ),
        'sources': [],
    },
    8: {
        'creator': 'Ella Barnes',
        'artist_id': '6529NM-ART-0166',
        'date': UNDATED,
        'series': 'Soul Shapes',
        'medium': 'Cyanotype on watercolour paper',
        'label': (
            'A pale dome rises from the bottom edge of the sheet to a single point, its white fading into Prussian '
            'blue. Ella Barnes made *Opening* as a cyanotype on watercolour paper, shaping the image with shadow '
            'and exposing it to sunlight; the token carries a digital image of that print, with the grain of the '
            'paper visible across the blue. The work belongs to *Soul Shapes*, her series of cyanotypes. The '
            "token's description mentions stillness and becoming translucent, and the dome's soft edges dissolve "
            'into the blue around it.'
        ),
        'alt': (
            'A cyanotype: a soft white pointed dome rising from the bottom of the sheet against a deep blue ground,'
            ' with the texture of watercolour paper visible.'
        ),
        'observed': (
            'A cyanotype: a white pointed dome rising from the lower edge into a blue ground; the paper texture is '
            'visible throughout.'
        ),
        'sources': [],
    },
    9: {
        'creator': 'Shane Lavalette',
        'artist_line': 'Shane Lavalette (American, born 1987)',
        'artist_id': '6529NM-ART-0191',
        'date': ('2010', '2010-01-01', '2010-12-31', 'established', 'The High Museum of Art, Atlanta, holds the same photograph as Kaylen Swinging (2012.27.18) and dates it 2010.'),
        'series': 'One Sun, One Shadow',
        'medium': 'Colour photograph',
        'label': (
            'A girl hangs backward from a rope swing, her hair falling to the grass and her body bent over a wooden'
            ' seat. Behind her lies a heap of brush and charred debris, and beyond it a wall of trees; a yellow '
            'rope trails across the lawn to the lower edge of the frame. Shane Lavalette made the photograph for '
            '*One Sun, One Shadow*, a series commissioned by the High Museum of Art in Atlanta for its exhibition '
            "*Picturing the South* and later published as a monograph. The token's description says Lavalette came "
            'to the American South through its traditional music, and the series looks for that music in the '
            'landscape. Here that landscape is a backyard.'
        ),
        'alt': (
            'Colour photograph: a girl with long brown hair hangs upside down from a rope swing with a wooden plank'
            ' seat in a grassy yard; a pile of brush and burned debris and a stand of trees are behind her, and a '
            'yellow rope lies across the grass.'
        ),
        'observed': (
            'A girl hanging backward from a rope swing in a yard, brush pile and woods behind, a yellow rope across'
            ' the grass.'
        ),
        'sources': [
            ('High Museum of Art, *Kaylen Swinging*, 2012.27.18', 'https://high.org/collection/kaylen-swinging/', 'D', 'a print of the same photograph, dated 2010'),
        ],
    },
    10: {
        'creator': 'Ahmet Sel',
        'attribution': (
            "The token names no photographer. Foundation's archived token page names the creator AhmetSel with the "
            "contract owner's address and links to ahmetsel.com (ARTIST record 6529NM-ART-0193)."
        ),
        'artist_line': 'Ahmet Sel (Turkish, born 1956)',
        'artist_id': '6529NM-ART-0193',
        'date': UNDATED,
        'series': 'Lost Diaries',
        'medium': 'Colour photograph',
        'label': (
            'A girl with wet hair bites at her fingers on a wooden landing while, at the left edge, a boy flips '
            'backward into the water. Across the pond a slag heap and the chimneys of a copper smelter send smoke '
            "into a white sky. Ahmet Sel's caption places the scene in Karabash, near Chelyabinsk in Russia's Ural "
            'region, a town it says United Nations pollution reports list among the most polluted places in the '
            'world. Fumes from unfiltered copper works and acid rain had loaded the pond with heavy metals, the '
            'caption continues, and the village children still swam there. The picture holds their play and the '
            'smelter in one frame.'
        ),
        'alt': (
            'Colour photograph: a girl with wet, tangled hair bites her fingers on a wooden plank by a pond; at '
            'left a boy in swimming trunks flips backward into the water; across the pond a dark slag heap and '
            'factory chimneys release smoke.'
        ),
        'observed': (
            "A girl with wet hair in the foreground, a boy diving backward at left, a smelter's slag heap and "
            'smoking chimneys across the pond.'
        ),
        'sources': [],
    },
    25: {
        'creator': 'Omar Z. Robles',
        'artist_id': '6529NM-ART-0185',
        'date': ('16 October 2021', '2021-10-16', '2021-10-16', 'established', 'The token description dates the photograph 16 October 2021.'),
        'series': 'City',
        'medium': 'Black-and-white photograph',
        'label': (
            'A young man rides a bicycle through a crosswalk, shirtless, a backpack on his shoulders and a '
            'basketball balanced on his head. He grins toward the camera. Behind him the pedestrian signal counts '
            'down from seven, and the people at the corner wait at the kerb. Omar Z. Robles made the photograph on '
            '16 October 2021 for *City*, a series in which, he writes, the street and the strangers on it hold his '
            'questions and supply his answers. Robles took the picture with seven seconds left on the signal and '
            "the ball still balanced on the rider's head."
        ),
        'alt': (
            'Black-and-white street photograph of a shirtless young man riding a bicycle across a crosswalk, '
            'balancing a basketball on his head and smiling; behind him a one-way sign, a pedestrian countdown '
            'signal showing 7 and people waiting at a corner shop.'
        ),
        'observed': (
            'A shirtless cyclist balancing a basketball on his head in a crosswalk; countdown signal at 7; '
            'pedestrians at a corner shop.'
        ),
        'sources': [],
    },
    26: {
        'creator': 'Joel Meyerowitz',
        'artist_line': 'Joel Meyerowitz (American, born 1938)',
        'artist_id': '6529NM-ART-0110',
        'date': ('3 September 1976', '1976-09-03', '1976-09-03', 'established', "The artist's note in the token description dates the negative 3 September 1976."),
        'series': 'Cape Light',
        'medium': 'Colour photograph from an 8 × 10 inch negative',
        'label': (
            'A woman lies asleep on a bed in afternoon light, one arm raised above her head. Joel Meyerowitz '
            'photographed her through a window screen, and its fine mesh lies over the whole picture, softening '
            "skin and sheet into one warm surface. In his note in the token's description, Meyerowitz calls the "
            'picture an odalisque and dates the negative 3 September 1976. That summer in Provincetown, on Cape '
            'Cod, he was learning to work with an 8 × 10 view camera and exposures of whole seconds, and, by his '
            'own account, light became his subject. The photograph is plate 34 of the first edition of *Cape '
            'Light*.'
        ),
        'alt': (
            'Colour photograph: a nude woman lies asleep on a bed with pale yellow sheets, one arm raised over her '
            'head, seen through the fine mesh of a window screen in warm afternoon light.'
        ),
        'observed': (
            'A sleeping nude woman on a bed seen through the mesh of a window screen in afternoon light; the screen'
            ' texture covers the frame.'
        ),
        'sources': [],
    },
    27: {
        'creator': 'Joel Meyerowitz',
        'artist_line': 'Joel Meyerowitz (American, born 1938)',
        'artist_id': '6529NM-ART-0110',
        'date': ('12 July 1976', '1976-07-12', '1976-07-12', 'established', "The artist's note in the token description is dated 12 July; the title and the token's metadata give the year as 1976."),
        'series': 'Cape Light',
        'medium': 'Colour photograph from an 8 × 10 inch negative',
        'label': (
            'Four cottages stand on sandy ground under a sky gone almost black before a storm. Sunlight still falls'
            ' on the clapboard, on a line of washing strung between two houses and on a silver car parked beside a '
            'red cottage. A small child waits in the doorway of the nearest house. Joel Meyerowitz made the '
            'photograph in Truro, on Cape Cod, on 12 July 1976, with an 8 × 10 view camera. It is plate 6 of *Cape '
            'Light* and appears in *Taking My Time* (Phaidon, 2012). The picture sets the colour of an ordinary '
            'summer day against the weather about to break over it.'
        ),
        'alt': (
            'Colour photograph: four small clapboard cottages, three grey-green and one red, on sandy ground under '
            'a dark storm sky; laundry hangs between two cottages, a small child is in a doorway, and a silver '
            '1970s car is parked at right in front of dune grass.'
        ),
        'observed': (
            'Four cottages on sand under a blue-black storm sky, laundry on a line, a child at a door, a silver car'
            ' at right, dune grass in front.'
        ),
        'sources': [],
    },
    60: {
        'creator': 'Eman Ali',
        'attribution': (
            "The token names no photographer. Foundation lists the contract's collection under Eman Ali, and the "
            "owner's profile links to emanali.com (ARTIST record 6529NM-ART-0195)."
        ),
        'artist_line': 'Eman Ali (Omani-Bahraini)',
        'artist_id': '6529NM-ART-0195',
        'date': UNDATED,
        'series': 'A Portrait Study of Hair',
        'medium': 'Colour photograph',
        'label': (
            'A woman sits on a draped stool, turned from the camera, her face in profile and in shadow. Her dark '
            'hair falls in one long wave past her shoulders and the seat, almost to the floor. The low studio light'
            ' catches the texture of the hair more than any feature of her face, and the grey ground leaves nothing'
            ' else to look at. Eman Ali issued *Luna* as part of *A Portrait Study of Hair*. The length of the hair'
            ' sets the composition, running the full height of the seated figure.'
        ),
        'alt': (
            'Colour photograph: a woman with very long, dark, wavy hair sits on a draped stool against a grey '
            'studio backdrop, turned away from the camera with her face in profile; her hair falls almost to the '
            'floor.'
        ),
        'observed': (
            'A seated woman seen from behind in profile against a grey backdrop, her dark wavy hair falling nearly '
            'to the floor.'
        ),
        'sources': [],
    },
    61: {
        'creator': 'Kristin-Lee Moolman',
        'artist_line': 'Kristin-Lee Moolman (South African)',
        'artist_id': '6529NM-ART-0126',
        'date': ('2020', '2020-01-01', '2020-12-31', 'established', 'The title gives Lamu, 2020.'),
        'series': '28 Hats for Lamu',
        'medium': 'Colour photograph',
        'label': (
            'Abubakar Ali stands on a barnacled rock at the edge of the sea, dressed in a pale checked suit and '
            'flip-flops. His head disappears inside a sculpture of shredded plastic bottles, a burst of translucent'
            ' blue and green studded with coloured caps. Rose Nakami made the hat from bottles found on the beach. '
            'Kristin-Lee Moolman photographed it on Lamu in 2020 for *28 Hats for Lamu*, with styling by Louise '
            'Ford. The suit and the sky are washed pale, so the plastic carries the colour of the picture.'
        ),
        'alt': (
            'Colour photograph: a man in a pale checked suit and flip-flops stands on a barnacle-covered rock on a '
            'beach, his head hidden by a large headpiece of shredded blue and green plastic bottles studded with '
            'coloured bottle caps; grey sea and overcast sky behind.'
        ),
        'observed': (
            'A man on a barnacled rock on a beach in a pale suit, his head hidden by a headpiece of shredded '
            'plastic bottles; white border.'
        ),
        'sources': [
            ('1 Granary, *28 Hats for Lamu*', 'https://1granary.com/fashion-image/28-hats-for-lamu-a-virtual-exhibition-about-environmental-empathy/', 'D'),
        ],
    },
    62: {
        'creator': 'Kristin-Lee Moolman',
        'artist_line': 'Kristin-Lee Moolman (South African)',
        'artist_id': '6529NM-ART-0126',
        'date': ('2020', '2020-01-01', '2020-12-31', 'established', 'The title gives Lamu, 2020.'),
        'series': '28 Hats for Lamu',
        'medium': 'Colour photograph',
        'label': (
            'Hassan Mohammed stands barefoot on a beach of sand and dark rock, in a T-shirt and a wrapped cloth '
            'with a red border. Where his head should be, a cardboard aeroplane points nose-down, its red wings '
            'spread wide and its two propellers set against the grey sky. The hat is modelled on a commercial '
            'aeroplane that flies locally. Kristin-Lee Moolman made the portrait on Lamu in 2020 for *28 Hats for '
            "Lamu*, styled by Louise Ford. The headpiece turns a familiar sight from the island's sky into "
            'something worn.'
        ),
        'alt': (
            'Colour photograph: a barefoot man in a dark T-shirt and a dark wrap with a red border stands on a '
            'beach among dark rocks; his head is hidden by a cardboard model aeroplane, white with red wings and '
            'two propellers, pointing nose-down.'
        ),
        'observed': (
            'A barefoot man on a rocky beach, his head hidden by a nose-down cardboard aeroplane with red wings; '
            'white border.'
        ),
        'sources': [
            ('1 Granary, *28 Hats for Lamu*', 'https://1granary.com/fashion-image/28-hats-for-lamu-a-virtual-exhibition-about-environmental-empathy/', 'D'),
        ],
    },
    63: {
        'creator': 'Kristin-Lee Moolman',
        'artist_line': 'Kristin-Lee Moolman (South African)',
        'artist_id': '6529NM-ART-0126',
        'date': ('2020', '2020-01-01', '2020-12-31', 'established', 'The title gives Lamu, 2020.'),
        'series': '28 Hats for Lamu',
        'medium': 'Colour photograph',
        'label': (
            'Maxwell Kiptoon stands bare-chested on white sand, grey trousers belted at the waist. His wig rises in'
            ' loops above his head and falls in long cords to the ground, where he gathers the ends in both hands. '
            'Each cord is a chain of plastic bottle tops in blue, green and orange, thousands of them, collected on'
            ' the beach over five months. Kristin-Lee Moolman photographed him on Lamu in 2020 for *28 Hats for '
            'Lamu*. Against the pale dunes the strands look like beadwork, and each bead is a cap from the shore.'
        ),
        'alt': (
            'Colour photograph: a bare-chested man in grey trousers stands on white sand before low green shrubs, '
            'wearing a tall wig of looped cords made from coloured plastic bottle tops; the cords fall to the '
            'ground and he holds bunches of them in both hands.'
        ),
        'observed': 'A bare-chested man on white sand wearing a wig of strung bottle tops that falls to the ground; white border.',
        'sources': [
            ('1 Granary, *28 Hats for Lamu*', 'https://1granary.com/fashion-image/28-hats-for-lamu-a-virtual-exhibition-about-environmental-empathy/', 'D'),
        ],
    },
    64: {
        'creator': 'Akosua Viktoria Adu-Sanyah',
        'artist_line': 'Akosua Viktoria Adu-Sanyah (German-Ghanaian, born 1990), published as Ava Silvery',
        'artist_id': '6529NM-ART-0165',
        'date': ('c. 2020', '2020-12-01', '2021-01-31', 'approximate', 'The token text was recorded in December 2020 in the Strait of Magellan; Behold The Ocean dates the expedition to December 2020 and January 2021.'),
        'series': 'Behold The Ocean',
        'medium': 'Colour photograph',
        'label': (
            'Gloved hands hold a sensor housing hauled from the sea, its metal frame crusted with mussels and '
            'barnacles. The instrument measures the acidity and the dissolved gases of seawater. Akosua Viktoria '
            'Adu-Sanyah, who published the project as Ava Silvery, pairs the photograph with the words of the '
            'scientist Maximiliano Javier Vergara Jara, recorded in the Strait of Magellan in December 2020: the '
            'sensor is a small laboratory that samples the water where no one can be every day. The shells on the '
            'casing record its time underwater.'
        ),
        'alt': (
            'Colour photograph, a close view of an oceanographic sensor package on a boat deck, its metal casing '
            'and mesh covered in mussels and barnacles; a hand in an orange glove holds it at right and a coil of '
            'rope lies behind.'
        ),
        'observed': 'A recovered sensor package crusted with mussels and barnacles on a deck, an orange-gloved hand at right.',
        'sources': [
            ('Behold The Ocean', 'https://beholdtheocean.com/', 'B'),
        ],
    },
    65: {
        'creator': 'Akosua Viktoria Adu-Sanyah',
        'artist_line': 'Akosua Viktoria Adu-Sanyah (German-Ghanaian, born 1990), published as Ava Silvery',
        'artist_id': '6529NM-ART-0165',
        'date': ('c. 2020', '2020-12-01', '2021-01-31', 'approximate', 'The token text was recorded in December 2020 in the Strait of Magellan; Behold The Ocean dates the expedition to December 2020 and January 2021.'),
        'series': 'Behold The Ocean',
        'medium': 'Colour photograph',
        'label': (
            'A small block of white ice rests in a fold of dark rock, the only bright thing in a field of black, '
            "grained stone. The rock's surface runs in long, smooth curves broken by cracks. Akosua Viktoria Adu-"
            'Sanyah titled the photograph *History* and gave it the words of the scientist Maximiliano Javier '
            'Vergara Jara, recorded in the Strait of Magellan, Chile, in December 2020: gaps in environmental '
            'monitoring around the world will weaken future climate models. Against so much rock, the fragment of '
            'ice looks like the last of something larger.'
        ),
        'alt': (
            'Colour photograph of dark, nearly black rock with smooth, curving folds and cracks filling the frame; '
            'a small piece of white ice sits in a crevice at the centre.'
        ),
        'observed': 'Folded dark rock filling the frame with a single fragment of white ice at the centre.',
        'sources': [
            ('Behold The Ocean', 'https://beholdtheocean.com/', 'B'),
        ],
    },
    66: {
        'creator': 'Akosua Viktoria Adu-Sanyah',
        'artist_line': 'Akosua Viktoria Adu-Sanyah (German-Ghanaian, born 1990), published as Ava Silvery',
        'artist_id': '6529NM-ART-0165',
        'date': ('c. 2020', '2020-12-01', '2021-01-31', 'approximate', 'Behold The Ocean dates the expedition to December 2020 and January 2021.'),
        'series': 'Behold The Ocean',
        'medium': 'Photomicrograph, black and white',
        'label': (
            'A circle of grey light holds a single cell drawn out into a long, thin horn, with smaller oval '
            'organisms in loose chains around it. Akosua Viktoria Adu-Sanyah photographed the sample through a '
            'microscope during the climate research she followed in southern Chile, in waters at 53° south. The '
            'cell is a dinoflagellate, one of the plankton that ocean acidification favours; some of these '
            'organisms release neurotoxins in harmful algal blooms. At this scale the organism behind a toxic bloom'
            ' is a delicate drawing in grey.'
        ),
        'alt': (
            'Black-and-white microscope view in a circular field: a single-celled organism with a long thin horn at'
            ' centre, with chains of small oval cells around it.'
        ),
        'observed': 'A circular microscope field with a horned single cell at centre and chains of small oval cells.',
        'sources': [
            ('Behold The Ocean', 'https://beholdtheocean.com/', 'B'),
        ],
    },
    71: {
        'creator': 'Robin Friend',
        'artist_line': 'Robin Friend (British-Australian, born 1983)',
        'artist_id': '6529NM-ART-0190',
        'date': UNDATED,
        'series': 'Apiary',
        'medium': 'Black-and-white photograph',
        'label': (
            'A full moon hangs at the centre of a black sky, ringed by drifting cloud. *Apiary #1* is the first '
            "picture in Robin Friend's series on Lewes, a small town in southern England known for its frenzied Guy"
            " Fawkes Night celebrations. Friend's statement asks whose side the viewer is on. The night marks a "
            'failed plot of more than four hundred years ago and, he writes, tests present-day ideas of democracy '
            'and belonging. The moon sets the hour for the pictures that follow it.'
        ),
        'alt': (
            'Black-and-white photograph of a full moon in the centre of a dark night sky, surrounded by thin, dark '
            'clouds.'
        ),
        'observed': 'A full moon at the centre of a black, clouded sky; square format.',
        'sources': [],
    },
    72: {
        'creator': 'Robin Friend',
        'artist_line': 'Robin Friend (British-Australian, born 1983)',
        'artist_id': '6529NM-ART-0190',
        'date': UNDATED,
        'series': 'Apiary',
        'medium': 'Black-and-white photograph',
        'label': (
            "A woman's face fills the square frame, cropped at the brow and the chin. She looks straight at the "
            'camera, a faint dark smudge on one cheek and a point of light in each eye. The photograph belongs to '
            "Robin Friend's *Apiary*, made in Lewes, in southern England, around the town's Guy Fawkes Night. At "
            'this distance the picture shows nothing of the crowd or the fire. The grain of the black-and-white '
            'image and her steady gaze carry it. The Collection also holds *Apiary #41*, a man photographed as '
            'close, his eyes lowered.'
        ),
        'alt': (
            "Black-and-white extreme close-up of a young woman's face, from eyebrows to chin, looking directly at "
            'the camera, with a faint dark smudge on one cheek.'
        ),
        'observed': "A black-and-white extreme close-up of a woman's face looking into the lens; square format.",
        'sources': [],
    },
    73: {
        'creator': 'Robin Friend',
        'artist_line': 'Robin Friend (British-Australian, born 1983)',
        'artist_id': '6529NM-ART-0190',
        'date': UNDATED,
        'series': 'Apiary',
        'medium': 'Black-and-white photograph',
        'label': (
            'Sheep run through a cloud of smoke at night, caught by a flash that turns their wool white and their '
            'eyes to points of light. The cloud billows above them in a rough dome, and the field below is black. '
            'Robin Friend made the photograph for *Apiary*, his series on Lewes, in southern England, and its Guy '
            'Fawkes Night. The flash and the smoke give the running flock the look of a procession, and no person '
            'appears in the picture.'
        ),
        'alt': (
            'Black-and-white night photograph of sheep running across a dark field through a large cloud of smoke '
            'or mist, lit by camera flash.'
        ),
        'observed': 'Sheep running through smoke at night, lit by flash; square format.',
        'sources': [],
    },
    74: {
        'creator': 'Robin Friend',
        'artist_line': 'Robin Friend (British-Australian, born 1983)',
        'artist_id': '6529NM-ART-0190',
        'date': UNDATED,
        'series': 'Apiary',
        'medium': 'Black-and-white photograph',
        'label': (
            'A man looks down with his eyes half closed, his face filling the frame from brow to chin. Stubble, '
            'pores and a faint crease at the mouth hold the light. Robin Friend made the portrait for *Apiary*, his'
            ' series on Lewes and its Guy Fawkes Night, and set faces seen this close beside the night scenes of '
            'the town. The Collection also holds *Apiary #12*, a woman photographed as close, who looks straight at'
            ' the camera.'
        ),
        'alt': (
            "Black-and-white extreme close-up of a man's face looking downward, eyes nearly closed, with stubble on"
            ' his jaw and upper lip.'
        ),
        'observed': "A black-and-white extreme close-up of a man's face looking down; square format.",
        'sources': [],
    },
    75: {
        'creator': 'Alec Soth',
        'artist_line': 'Alec Soth (American, born 1969)',
        'artist_id': '6529NM-ART-0112',
        'date': ('2003', '2003-01-01', '2003-12-31', 'established', 'Alec Soth dates Dog Days, Bogotá to 2003; the Art Institute of Chicago dates a print from the series 2003.'),
        'series': 'Dog Days, Bogotá',
        'medium': 'Colour photograph',
        'label': (
            'The walls of a roofless room stand open to a grey sky, plaster peeling from the brick and a panel of '
            'patterned tiles still fixed to one side. Through an empty window frame a shrub in red bloom fills the '
            'opening. Rubble covers the floor. Alec Soth made *Dog Days, Bogotá* in 2003, while he was in the '
            'Colombian capital to adopt his daughter. He took his lead from a note her birth mother had written to '
            'her, and set out to describe beauty in a hard place. In this ruin a garden in flower is framed by what'
            ' is left of a house.'
        ),
        'alt': (
            'Colour photograph: a roofless ruined room with peeling white plaster and exposed brick, a wall of '
            'patterned tiles at left, and a window opening at centre framing a shrub with red flowers; rubble '
            'covers the floor and trees rise against a grey sky.'
        ),
        'observed': (
            'A roofless ruin with peeling plaster, a tiled wall and a window opening onto a shrub in red flower; '
            'rubble on the floor; square format.'
        ),
        'sources': [
            ('Alec Soth, *Dog Days, Bogotá*', 'https://alecsoth.com/photography/projects/dog-days-bogota', 'B'),
            ('Art Institute of Chicago, *Untitled 26*, from *Dog Days, Bogotá*, 2003', 'https://www.artic.edu/artworks/198466', 'D'),
        ],
    },
    76: {
        'creator': 'Alec Soth',
        'artist_line': 'Alec Soth (American, born 1969)',
        'artist_id': '6529NM-ART-0112',
        'date': ('2003', '2003-02-08', '2003-12-31', 'established', 'Alec Soth dates Dog Days, Bogotá to 2003; the newspaper in the picture is dated Saturday 8 February 2003.'),
        'series': 'Dog Days, Bogotá',
        'medium': 'Colour photograph',
        'label': (
            'A bunch of black grapes lies on a folded newspaper on the red seat of a chrome stool. The page beneath'
            ' the fruit is from *El Espacio* of Saturday 8 February 2003, and its headline begins ¡Terror y; the '
            'report and its photographs of wounded people concern the car bomb at the Club El Nogal in Bogotá. The '
            'floor below is laid with patterned cement tiles. Alec Soth made the photograph for *Dog Days, Bogotá* '
            "while he was in the city to adopt his daughter. The still life sets the day's fruit on the day's news."
        ),
        'alt': (
            'Colour photograph: a bunch of black grapes on a folded Spanish-language newspaper showing photographs '
            'of injured people under the headline "¡Terror y", resting on a red chrome-legged stool on a red, grey '
            'and white patterned tile floor.'
        ),
        'observed': (
            'Black grapes on a newspaper (El Espacio, 8 February 2003, page 10) on a red stool over patterned floor'
            ' tiles; square format.'
        ),
        'sources': [
            ('Alec Soth, *Dog Days, Bogotá*', 'https://alecsoth.com/photography/projects/dog-days-bogota', 'B'),
            ('Art Institute of Chicago, *Untitled 26*, from *Dog Days, Bogotá*, 2003', 'https://www.artic.edu/artworks/198466', 'D'),
        ],
    },
    77: {
        'creator': 'Alec Soth',
        'artist_line': 'Alec Soth (American, born 1969)',
        'artist_id': '6529NM-ART-0112',
        'date': ('2003', '2003-01-01', '2003-12-31', 'established', 'Alec Soth dates Dog Days, Bogotá to 2003; the Art Institute of Chicago dates a print from the series 2003.'),
        'series': 'Dog Days, Bogotá',
        'medium': 'Colour photograph',
        'label': (
            'A young man in the green uniform of the Colombian national police plays the clarinet, his eyes lowered'
            ' behind thin wire glasses. He sits outdoors against a wall of brick and breeze block, with dark leaves'
            ' crowding in at the left and red flowers rising at the right. Alec Soth made the portrait in Bogotá in'
            ' 2003, while he was in the city to adopt his daughter, for *Dog Days, Bogotá*.'
        ),
        'alt': (
            'Colour photograph: a young man in a dark green police uniform with a Colombian flag patch plays a '
            'black clarinet, seated outdoors before a brick wall with green leaves at left and red flowers at '
            'right.'
        ),
        'observed': (
            'A young man in a Colombian police uniform playing a clarinet before a brick wall with plants and red '
            'flowers; square format.'
        ),
        'sources': [
            ('Alec Soth, *Dog Days, Bogotá*', 'https://alecsoth.com/photography/projects/dog-days-bogota', 'B'),
            ('Art Institute of Chicago, *Untitled 26*, from *Dog Days, Bogotá*, 2003', 'https://www.artic.edu/artworks/198466', 'D'),
        ],
    },
    78: {
        'creator': 'Alec Soth',
        'artist_line': 'Alec Soth (American, born 1969)',
        'artist_id': '6529NM-ART-0112',
        'date': ('2003', '2003-01-01', '2003-12-31', 'established', 'Alec Soth dates Dog Days, Bogotá to 2003; the Art Institute of Chicago dates a print from the series 2003.'),
        'series': 'Dog Days, Bogotá',
        'medium': 'Colour photograph',
        'label': (
            'Twenty-one studio portraits of small children hang in three rows of seven on the white wall of an '
            'empty room. A sheer curtain falls beside a tall window at left; a brown door stands at right, and a '
            'lamp and two sockets are the only other fittings. Alec Soth made the photograph in Bogotá in 2003, '
            'while he was in the city to adopt his daughter, and placed it in *Dog Days, Bogotá*. The room is given'
            ' over to pictures of children, and the camera keeps its distance from them.'
        ),
        'alt': (
            'Colour photograph: a white wall in a bare room hung with twenty-one framed studio portraits of young '
            'children in three rows; a sheer white curtain at a window on the left, a brown wooden door on the '
            'right and grey carpet below.'
        ),
        'observed': (
            'Twenty-one framed portraits of children in three rows on a white wall; curtain at left, door at right;'
            ' square format.'
        ),
        'sources': [
            ('Alec Soth, *Dog Days, Bogotá*', 'https://alecsoth.com/photography/projects/dog-days-bogota', 'B'),
            ('Art Institute of Chicago, *Untitled 26*, from *Dog Days, Bogotá*, 2003', 'https://www.artic.edu/artworks/198466', 'D'),
        ],
    },
    79: {
        'creator': 'Ryan Struck',
        'artist_id': '6529NM-ART-0186',
        'date': UNDATED,
        'series': 'TV Series',
        'medium': 'Colour photograph',
        'label': (
            'A small white house with red shutters stands behind new timber posts that hold up its porch roof. On '
            'the gravel in front sit a tyre and a small old television set, its screen facing the road. Ryan Struck'
            ' writes that he was driving through Pennsylvania when the tiny screen caught the edge of his vision. '
            'It is part of his *TV Series*. The television is the smallest thing in the frame, and Struck makes it '
            'the subject all the same.'
        ),
        'alt': (
            'Colour photograph: a single-storey white house with red shutters and a brown shingled roof behind raw '
            'wooden porch posts; a tyre and a small old television set sit on the gravel in front, with trees '
            'behind the house.'
        ),
        'observed': (
            'A white house with red shutters behind new timber posts; a tyre and a small television on the gravel '
            'in front.'
        ),
        'sources': [],
    },
    80: {
        'creator': 'Yatreda',
        'artist_line': 'Yatreda (Ethiopian family collective)',
        'artist_id': '6529NM-ART-0160',
        'date': ('2022', '2022-01-01', '2022-12-31', 'established', 'Yatreda dates Andromeda of Aethiopia to 2022; Volume II was released on 1 September 2022.'),
        'series': 'Andromeda of Aethiopia',
        'medium': 'Black-and-white video',
        'medium_full': 'Black-and-white video, 37 seconds (MP4, 2,160 × 3,840 px), with a still image (PNG, 2,160 × 3,840 px)',
        'edition': 'Edition of 75; this work is number 36',
        'label': (
            'A young man sits on the deck of a wooden boat with mangroves and open water behind him, a spear '
            'upright in his right hand and a round studded shield at his knee. A white wrap crosses one shoulder; a'
            ' collar of shells lies on his chest. A carved dark frame encloses the scene, with his name in Greek, '
            'Σαδαῖος, at its foot. Yatreda made *Andromeda of Aethiopia* in Lamu, Kenya, returning the Greek legend'
            ' of the Aethiopian princess to an African setting. Sadéos is one of four Warriors in the cast. The '
            'video holds him almost still for thirty-seven seconds while the light and the water move.'
        ),
        'alt': (
            'Black-and-white video portrait: a young man seated on a boat deck holds a tall spear and a round '
            'studded shield, a shell collar on his chest, mangroves behind; a carved dark frame surrounds him, with'
            ' the name Σαδαῖος at its foot.'
        ),
        'observed': (
            'A vertical black-and-white video: a seated warrior with spear and shield on a boat deck inside a '
            'carved frame; the scene moves slightly and loops.'
        ),
        'sources': [
            ('Yatreda, *Andromeda of Aethiopia*', 'https://yatreda.com/andromeda-of-aethiopia', 'B'),
        ],
    },
    81: {
        'creator': 'Pelle Cass',
        'artist_line': 'Pelle Cass (American, born 1954)',
        'artist_id': '6529NM-ART-0116',
        'date': UNDATED,
        'series': 'Selected People',
        'medium': 'Composite of colour photographs of one place taken over time',
        'label': (
            'Children splash across a wide, shallow pool while adults stream along the paths around it, birds wheel'
            ' through the air and a black dog strains at its lead in the foreground. Pelle Cass made *Frog Pond, '
            'Summer* for *Selected People*, composites of a single place photographed over time, in which he keeps '
            "or leaves out what passes and changes nothing in the scene. The picture gathers a summer afternoon's "
            'worth of people into a single, crowded instant.'
        ),
        'alt': (
            'Colour photograph of a crowded summer scene at a shallow public pool in a park: many children wade and'
            ' play in the water, adults and children walk on the surrounding paths, birds fly across the frame and '
            'a black dog on a leash walks in the foreground.'
        ),
        'observed': (
            'A dense composite of people at and around a shallow park pool, with birds in flight and a black dog in'
            ' the foreground.'
        ),
        'sources': [],
    },
    82: {
        'creator': 'Trevor Traynor',
        'artist_line': 'Trevor Traynor (American)',
        'artist_id': '6529NM-ART-0155',
        'date': ('2012', '2012-01-01', '2012-12-31', 'established', "The token's metadata gives the year as 2012."),
        'series': 'NEWSSTANDS',
        'medium': 'Colour photograph made with an iPhone 4S',
        'edition': 'Edition of 1',
        'label': (
            'A woman in a black jacket and white shirt sits on the counter of her kiosk in Barcelona, hands folded,'
            ' looking straight at the camera. Around her rise walls of magazines, chewing gum and Barcelona '
            "football souvenirs, and the day's newspapers lie at her feet. Trevor Traynor made the photograph in "
            '2012 with an iPhone 4S; it is number 68 of *NEWSSTANDS*, his collection of one hundred photographs of '
            'kiosks and the people who keep them. Square and frontal, each picture gives the vendor the place of a '
            'sitter in a portrait studio.'
        ),
        'alt': (
            'Colour photograph: a woman in glasses, a black jacket and a white shirt sits in a newspaper kiosk '
            'surrounded by shelves of magazines, gum and football souvenirs, with newspapers at her feet; square '
            'image with a dark vignette.'
        ),
        'observed': 'A kiosk vendor seated among magazines and souvenirs in Barcelona; square image with a dark border.',
        'sources': [
            ('NEWSSTANDS', 'https://newsstands.xyz/', 'B'),
        ],
    },
    93: {
        'creator': 'Bruce Gilden',
        'artist_line': 'Bruce Gilden (American, born 1946)',
        'artist_id': '6529NM-ART-0111',
        'date': ('1986', '1986-01-01', '1986-12-31', 'established', 'The title gives 1986.'),
        'series': 'Bruce Gilden New York',
        'medium': 'Black-and-white photograph',
        'label': (
            'A man in a dinner jacket strides straight at the camera across a New York crosswalk, a cigar clamped '
            'in his teeth and a white envelope in his pocket. The flash holds him sharp while the street behind him'
            ' streaks. At the left edge another pedestrian walks away, hands clasped behind his back. Bruce Gilden '
            'made the photograph in 1986 with a flash fired at close range. He describes his New York pictures as '
            'the energy, stress and speed of the city he comes from.'
        ),
        'alt': (
            'Black-and-white street photograph of a man in a tuxedo, ruffled shirt and bow tie with a cigar in his '
            'mouth, walking toward the camera across a street; another person walks away at left and the city '
            'behind is blurred.'
        ),
        'observed': (
            'A man in a tuxedo with a cigar striding toward the camera, lit by flash, the street blurred behind; '
            'black border.'
        ),
        'sources': [],
    },
    94: {
        'creator': 'Caitlin Cronenberg',
        'artist_line': 'Caitlin Cronenberg (born 1984)',
        'artist_id': '6529NM-ART-0156',
        'date': UNDATED,
        'series': 'The Endings',
        'medium': 'Colour photograph',
        'label': (
            'A young woman with tangled blonde hair sits on the edge of an unmade bed, a sheet bunched around her, '
            'her eyes lowered. Behind her two people lie asleep across the mattress. Daylight from a tall barred '
            'window falls on white walls and a bare wooden floor. Caitlin Cronenberg made the photograph for the '
            'story Stay High in *The Endings*, her book with the art director Jessica Ennis, in which actors '
            'perform stories of love and loss; this story stars Juno Temple. The frame holds the morning after as '
            'one scene, with a single figure awake among the sleepers.'
        ),
        'alt': (
            'Colour photograph: a young woman with curly blonde hair sits on the edge of a bed wrapped in a grey '
            'sheet, head bowed, while a woman and a man lie asleep on the bed behind her; a bright window with bars'
            ' is at right.'
        ),
        'observed': "A woman seated on a bed's edge, two sleepers behind her, a barred window at right.",
        'sources': [
            ('Library of Congress, *The Endings* catalogue record', 'https://www.loc.gov/item/2017055969/', 'D'),
        ],
    },
    95: {
        'creator': 'Guy Bourdin',
        'artist_line': 'Guy Bourdin (French, 1928–1991)',
        'artist_id': '6529NM-ART-0120',
        'date': ('1975', '1975-01-01', '1975-12-31', 'established', "The token's metadata gives the year as 1975."),
        # Where the title comes from: the token's own name (5 December 2026).
        'title_basis': (
            "The title is the token's own name in its metadata, \"Ad Campaign, 1975\". Louise Alexander Gallery's "
            "artwork page for token 47 titles it \"Ad Campaign, Charles Jourdan\", and the gallery's list of "
            "Portfolio #1, 2022 gives \"Ad Campaign, Charles Jourdan, Spring 1975\".",
            [
                ('Louise Alexander Gallery, *Ad Campaign, Charles Jourdan*',
                 'https://louise-alexander.com/artwork/0xd0b67acc0e5918192b158c1647dad5782e6f4fb5/47', 'B'),
                ('Louise Alexander Gallery, Guy Bourdin (Estate), *Portfolio #1, 2022*',
                 'https://louise-alexander.com/exhibition/guy-bourdin-portfolio-1-2022', 'B'),
            ],
        ),
        'series': None,
        'medium': 'Colour photograph',
        'edition': 'Edition of 1',
        'label': (
            'A dark blue sedan stands at a kerb at night. On the pavement beside it, a chalk outline marks where a '
            'body lay, pools of blood spread around it, and two pink high-heeled shoes lie where they fell. No '
            'person appears. Guy Bourdin made the photograph for an advertising campaign in 1975 and staged it as '
            'the scene of a crime: the shoes remain as evidence and the body is gone. Flash and saturated colour '
            'give the empty outline the gloss of a fashion page.'
        ),
        'alt': (
            'Colour photograph at night: a dark blue sedan parked at a kerb; on the pavement, a white chalk outline'
            ' of a body surrounded by dark pools and splashes of blood, and two pink high-heeled shoes lying apart.'
        ),
        'observed': 'A dark sedan at night beside a chalk body outline, blood pools and two pink shoes on the pavement.',
        'sources': [],
    },
    96: {
        # The token's name, which the issuing gallery's artwork page also gives.
        'creator': 'Guy Bourdin',
        'artist_line': 'Guy Bourdin (French, 1928–1991)',
        'artist_id': '6529NM-ART-0120',
        'date': ('1974', '1974-01-01', '1974-12-31', 'established',
                 "Louise Alexander Gallery's list of Portfolio #1, 2022 titles token 46 \"Charles Jourdan, Spring "
                 "Summer 1974\". The J. Paul Getty Museum dates its print of the same photograph (2011.67.1) 1978."),
        # Where the title comes from: the token's own name (5 December 2026).
        'title_basis': (
            "The title is the token's own name in its metadata, \"Guy Bourdin Archives\"; Louise Alexander "
            "Gallery's artwork page for token 46 uses the same title. The gallery's list of Portfolio #1, 2022 "
            "titles the token \"Charles Jourdan, Spring Summer 1974\".",
            [
                ('Louise Alexander Gallery, *Guy Bourdin Archives*',
                 'https://louise-alexander.com/artwork/0xd0b67acc0e5918192b158c1647dad5782e6f4fb5/46', 'B'),
                ('Louise Alexander Gallery, Guy Bourdin (Estate), *Portfolio #1, 2022*',
                 'https://louise-alexander.com/exhibition/guy-bourdin-portfolio-1-2022', 'B'),
            ],
        ),
        'series': None,
        'medium': 'Colour photograph',
        'edition': 'Edition of 1',
        'label': (
            'A woman lies on her back in long grass, dressed in mauve, a dark cloche hat on her head and blue heels'
            ' on her feet; she holds a single red shoe above her chest. Behind her a white football goal stands '
            'alone in an open field, framing a clump of trees on the horizon. Guy Bourdin built his pictures around '
            'improbable arrangements, and here the goalposts become a frame within the frame. He made the '
            'photograph for the shoe company Charles Jourdan. The list published with the release dates it to the '
            'spring and summer of 1974; the J. Paul Getty Museum, which holds a print, dates it 1978.'
        ),
        'alt': (
            'Colour photograph: a woman in a mauve dress, dark cloche hat and blue high heels lies on her back in '
            'tall grass holding a red high-heeled shoe; behind her a white football goal frame stands in an open '
            'field under a blue sky, with a clump of trees on the horizon.'
        ),
        'observed': (
            'A woman lying in long grass holding a red shoe, a white football goal behind her in an open field '
            'under blue sky.'
        ),
        'sources': [
            ('Louise Alexander Gallery, Guy Bourdin (Estate), *Portfolio #1, 2022*', 'https://louise-alexander.com/exhibition/guy-bourdin-portfolio-1-2022', 'B'),
            ('J. Paul Getty Museum, Guy Bourdin, *Charles Jourdan advertisement*, 1978, 2011.67.1', 'https://www.getty.edu/art/collection/object/109HRW', 'D'),
        ],
    },
    97: {
        'creator': 'Ben Zank',
        'artist_line': 'Ben Zank (American, born 1991)',
        'artist_id': '6529NM-ART-0103',
        'date': ('21 November 2015', '2015-11-21', '2015-11-21', 'established', "The token description reads Elena, New Zealand, 2015, and the token's metadata gives the date as 21 November 2015."),
        'series': 'Bethells',
        'medium': 'Colour photograph',
        'edition': 'Edition of 101; this work is number 56',
        'label': (
            "A woman's head rises from a plain of dark grey sand, eyes closed, red hair spread around her face; the"
            ' rest of her body is buried. The sand fills the frame to the top edge, with no horizon and no sky. Ben'
            ' Zank made the photograph in New Zealand on 21 November 2015; the sitter is Elena. Zank stages the '
            'picture with nothing but sand and a single figure.'
        ),
        'alt': (
            "Colour photograph: a woman's head with long red hair emerges from dark grey sand, her eyes closed and "
            'her face turned to one side; the rest of her body is buried and the sand fills the whole frame.'
        ),
        'observed': "A woman's head emerging from dark sand, eyes closed, red hair spread; no horizon.",
        'sources': [],
    },
    103: {
        'creator': 'Maria Lax',
        'artist_line': 'Maria Lax (Finnish, born 1987)',
        'artist_id': '6529NM-ART-0106',
        'date': UNDATED,
        'series': 'Some Kind of Heavenly Fire',
        'medium': 'Colour photograph',
        'label': (
            'A red car stands in the dark with snow heaped on its roof and packed against the rear window. Through '
            'the fogged glass, lit a cold teal from inside, a young man bows his head. Maria Lax made the '
            'photograph for *Some Kind of Heavenly Fire*, her work on the small town in northern Finland where she '
            'grew up, a place of reported UFO sightings in the 1960s and of hard years as people left the '
            'countryside for the cities. In the glow behind the glass, an ordinary night takes on the colour of '
            'those stories.'
        ),
        'alt': (
            'Colour photograph at night: a red car with snow on its roof and in its rear window; through the fogged'
            ' side window, a young man lit in teal light bows his head.'
        ),
        'observed': 'A snow-covered red car at night with a figure lit teal behind fogged glass; square format.',
        'sources': [],
    },
    104: {
        'creator': 'Caitlin Cronenberg',
        'artist_line': 'Caitlin Cronenberg (born 1984)',
        'artist_id': '6529NM-ART-0156',
        'date': ('2022', '2022-08-20', '2022-08-20', 'established', "Blockscout's transfer index records the mint of token 431 on 20 August 2022; the printed book appeared in 2018."),
        'series': 'The Endings',
        'medium': 'Photobook in HTML',
        'medium_full': (
            'Photobook in HTML, one page that loads 635 image and video files (614 JPEG, 13 MP4, 8 PNG); cover '
            'image (JPEG), 4,000 × 2,964 px'
        ),
        'edition': 'Edition of 500; this work is number 431',
        'label': (
            '*The Endings 431* is a photobook made to be read in a web browser, a page turning at each click. Its '
            'cover shows a red-haired woman in a black lace dress seated on a bed, her hands at the back of her '
            'head and her head bowed, with the title in gold above her and a gold seal numbered 431/500. Caitlin '
            'Cronenberg and the art director Jessica Ennis made *The Endings* as staged stories of love and loss, '
            'performed by actors and first published by Chronicle Books in 2018. This edition adds behind-the-'
            'scenes pages and a linked table of contents, and it assembles the book from 635 pictures, page images '
            'and films stored on IPFS. The page and every file are addressed through one gateway, which refused '
            'requests on 29 November 2026, so the book does not open from its own links. The Museum retrieved all '
            '635 files through another gateway the same day.'
        ),
        'alt': (
            'Cover of a photobook: a red-haired woman in a black lace dress sits on a bed, her hands at the back of'
            ' her head, below the gold title THE ENDINGS; a gold seal reads 431/500, and the credit reads By '
            'Caitlin Cronenberg and Jessica Ennis.'
        ),
        'observed': (
            'The cover shows a red-haired woman on a bed, her hands at the back of her head, under the title THE '
            'ENDINGS with a gold seal 431/500; the HTML book names 635 page, image and video files.'
        ),
        'sources': [
            ('Library of Congress, *The Endings* catalogue record', 'https://www.loc.gov/item/2017055969/', 'D'),
            ('Blockscout, *The Endings* token 431', 'https://eth.blockscout.com/token/0xea232fa18ec871df1caa0a7068d7b5127942f86e/instance/431', 'D'),
        ],
    },
    105: {
        'creator': 'Simon Roberts',
        'artist_line': 'Simon Roberts (British, born 1974)',
        'artist_id': '6529NM-ART-0135',
        'date': ('January 2005', '2005-01-01', '2005-01-31', 'established', "Simon Roberts's plate list for Polyarnye Nochi gives this image as Untitled 10, Kola Bay, Russia, January 2005."),
        'series': 'Polyarnye Nochi',
        'medium': 'Colour photograph',
        'label': (
            'An abandoned truck stands axle-deep in snow, its grille, headlamps and windscreen furred with frost. '
            'Behind it a boxy steel body rises into the fog, and further back the dark hull of a ship fades into '
            "the same blue air. Simon Roberts made the photograph at Kola Bay, in Russia's far north-west, in "
            'January 2005, during the polar night, when the sun stays below the horizon. *Polyarnye Nochi*, polar '
            'nights, photographs the ports and towns of the Kola Peninsula in that twilight. The truck has become '
            'part of the winter that holds it.'
        ),
        'alt': (
            'Colour photograph: a frost-covered truck sunk in snow in blue twilight, with a box body behind its '
            'cab; in the fog behind it a large ship lies at a shore, and a trailer and scrap metal stand in the '
            'snow.'
        ),
        'observed': 'A frosted truck in snow before a ship in fog, in blue twilight.',
        'sources': [
            ('Simon Roberts, *Polyarnye Nochi* plate list', 'https://www.simoncroberts.com/wp-content/uploads/2018/03/Polyarnye-Nochi-Plates-1.pdf', 'B'),
        ],
    },
    106: {
        'creator': 'Yatreda',
        'artist_line': 'Yatreda (Ethiopian family collective)',
        'artist_id': '6529NM-ART-0160',
        'date': ('2022', '2022-01-01', '2022-12-31', 'established', 'Yatreda dates Strong Hair to 2022.'),
        'series': 'Strong Hair',
        'medium': 'Black-and-white video',
        'medium_full': (
            'Black-and-white video, 32 seconds, looping, filmed from a camera arm turning through 360° (MP4, 2,880 '
            '× 2,160 px)'
        ),
        'edition': 'Edition of 1',
        'label': (
            'A seated man rests his chin on his hand while the camera circles him. His hair is braided in tight '
            'rows that run back from the forehead and end in small twists at the nape, in the Banna style. Over '
            'thirty-two seconds the view turns from his profile to the back of his head and round again. Yatreda '
            'made the portrait for *Strong Hair*, one hundred looping portraits of hairstyles from across Ethiopia,'
            ' filmed from a camera arm that turns through 360 degrees. The number 089 appears in the title twice, '
            'in Arabic and in Ethiopic numerals.'
        ),
        'alt': (
            'Black-and-white video of a man in a checked shirt seated with his chin on his hand; the camera circles'
            ' him, showing his hair braided in tight parallel rows from forehead to nape.'
        ),
        'observed': 'A black-and-white video circling a seated man to show his braided hair from profile to back; it loops.',
        'sources': [
            ('Yatreda, *Strong Hair*', 'https://yatreda.com/strong-hair', 'B'),
        ],
    },
    107: {
        'creator': 'Amanda Lopez',
        'artist_line': 'Amanda Lopez (Mexican American)',
        'artist_id': '6529NM-ART-0125',
        'date': UNDATED,
        'series': 'Guadalupe',
        'medium': 'Black-and-white film photograph made with a Contax T3',
        'edition': 'Edition of 60',
        'label': (
            'Medallions of the Virgin of Guadalupe hang on layered chains across an open white shirt, five of them '
            'at different lengths, catching the sun against the skin. Amanda Lopez made the self-portrait with a '
            "Contax T3 camera on black-and-white film for *Guadalupe*, a personal project on what Mexico's patron "
            'saint has meant in her life. She issued the image in an edition of sixty. Each medal repeats the same '
            'image at a different size, and the title, *Pasado, Presente, Futuro*, gives the chains a span of time.'
        ),
        'alt': (
            'Black-and-white close-up of a chest in an open white shirt hung with several chains carrying '
            'medallions of the Virgin of Guadalupe of different sizes.'
        ),
        'observed': (
            'A black-and-white close-up of layered chains with Virgin of Guadalupe medallions over an open white '
            "shirt (from OpenSea's stored copy)."
        ),
        'sources': [
            ('Amanda Lopez', 'https://www.amandalopezphoto.com/', 'B'),
        ],
    },
    160: {
        'creator': 'Stephan Gladieu',
        'artist_line': 'Stephan Gladieu (born 1969)',
        'artist_id': '6529NM-ART-0136',
        'date': ('2017', '2017-01-01', '2017-12-31', 'established', 'The token metadata gives Pyongyang, 2017.'),
        'series': 'North Korea',
        'medium': 'Colour photograph',
        'edition': 'Edition of 1',
        'label': (
            'Five schoolchildren in white shirts and red neckerchiefs face the camera beside a full-size white '
            'model of a fighter jet in a circular hall. Three stand to the left of its red nose cone, two sit on '
            'the steps at right, and a sixth child waves from the open cockpit. Stephan Gladieu made the photograph'
            ' in Pyongyang in 2017 at the Sci-Tech Complex, for his series of North Koreans posed in the places '
            "where they study and work. Gladieu's caption calls the hall a playground, and the children pose as for"
            ' a class photograph.'
        ),
        'alt': (
            'Colour photograph: five North Korean schoolchildren in white shirts, dark skirts or trousers and red '
            'neckerchiefs pose beside a large white model fighter jet with a red nose cone in a round hall with a '
            'teal ceiling; a sixth child waves from the cockpit.'
        ),
        'observed': (
            'Schoolchildren in red neckerchiefs posed around a white model fighter jet in a round hall; one waves '
            'from the cockpit.'
        ),
        'sources': [
            ('Stephan Gladieu, North Koreans portraits', 'https://www.stephangladieu.fr/article-08-fr/', 'B'),
        ],
    },
}


# How the Assembly harvest identified each artist (artists.json basis codes, 29 November 2026).
CREDIT_BASIS: dict[int, str] = {
    4: "The artist's published project matches the work; the token description names the artist or is the artist's own statement.",
    5: "The contract's name names the artist; the token metadata names the artist.",
    6: "The contract's name names the artist; the token metadata names the artist.",
    7: "The contract's name names the artist; the token metadata names the artist.",
    8: "The contract owner's ENS name is the artist's; the artist's published project matches the work.",
    9: "The token description names the artist or is the artist's own statement; the contract owner's ENS name is the artist's.",
    25: "The contract owner's ENS name is the artist's; the contract's symbol abbreviates the artist and series.",
    26: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    27: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    61: "The token description names the artist or is the artist's own statement; the artist's published project matches the work.",
    62: "The token description names the artist or is the artist's own statement; the artist's published project matches the work.",
    63: "The token description names the artist or is the artist's own statement; the artist's published project matches the work.",
    64: "The token metadata names the artist; the contract's name names the artist; the contract owner's ENS name is the artist's.",
    65: "The token metadata names the artist; the contract's name names the artist; the contract owner's ENS name is the artist's.",
    66: "The token metadata names the artist; the contract's name names the artist; the contract owner's ENS name is the artist's.",
    71: "The contract owner's ENS name is the artist's; Wave proposal 1623969 names the artist for this work; the same wallet created the artist's other attributed work.",
    72: "The contract owner's ENS name is the artist's; Wave proposal 1623969 names the artist for this work; the same wallet created the artist's other attributed work.",
    73: "The contract owner's ENS name is the artist's; Wave proposal 1623969 names the artist for this work; the same wallet created the artist's other attributed work.",
    74: "The contract owner's ENS name is the artist's; Wave proposal 1623969 names the artist for this work; the same wallet created the artist's other attributed work.",
    75: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    76: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    77: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    78: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    79: "The token metadata names the artist; the token description names the artist or is the artist's own statement.",
    80: "The contract's name names the artist; the token description names the artist or is the artist's own statement; Wave proposal 1623969 names the artist for this work.",
    81: "Wave proposal 1623969 names the artist for this work; the contract is named for the artist's series.",
    82: "The token description names the artist or is the artist's own statement; the contract owner's ENS name is the artist's.",
    93: "The contract's name names the artist; the token description names the artist or is the artist's own statement; Wave proposal 1623969 names the artist for this work.",
    94: "The token description names the artist or is the artist's own statement; the contract owner's ENS name is the artist's.",
    95: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    96: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    97: "The token metadata names the artist; the contract's name names the artist; Wave proposal 1623969 names the artist for this work.",
    103: "Wave proposal 1623969 names the artist for this work; the token description names the artist or is the artist's own statement; the contract is named for the artist's series.",
    104: "The token description names the artist or is the artist's own statement; the contract owner's ENS name is the artist's.",
    105: "The artist's published project matches the work; the contract's symbol abbreviates the artist and series.",
    106: "The contract's name names the artist; the token description names the artist or is the artist's own statement; Wave proposal 1623969 names the artist for this work.",
    107: "The token metadata names the artist; the contract's name names the artist.",
    160: "The contract's name names the artist; the gift schedule names the artist.",
}
