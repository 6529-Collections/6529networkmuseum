"""Catalogue text for Assembly objects .011-.024 (Foundation) and .028-.044 (Quantum Art).

Each entry gives the catalogue title, the series where the source names one,
the creation date where a source states it, the medium, the label and the
alt text.  Every label begins with what the picture shows, as seen on the
retained originals on 29 November 2026, and then gives the context its sources
support.  ``sources`` names the documents behind each label beyond the token
metadata, which every entry cites.

Titles: Quantum Art metadata separates ``collection_name`` from the work title,
so the catalogue title is the part after "<collection> - " and the collection
is the series.  Foundation metadata has no collection field, so the catalogue
title is the token name; the Unicode mathematical letters of .019 are given in
plain letters, as the gift proposal writes them.
"""

from __future__ import annotations

PROPOSAL_ARTISTS = "records/proposed-gifts/6529NM-PG-2026-004/public/wave-storm/02-artists-and-groups.md"
PROPOSAL_MOVING_IMAGES = "records/proposed-gifts/6529NM-PG-2026-004/public/wave-storm/03-documentary-archives-and-moving-images.md"

# Foundation account 0x269d94e3eae94b5845971d1e2699e8e7b7bd55a7, which issued
# .011, .012 and .017, is Amy Woodward's: her Foundation profile names that
# account (archived 9 June 2023), and her post of 15 October 2021 quotes it.
# Her own site gives her birth in country Victoria and her home on the Sunshine
# Coast, Australia; the Foundation profile calls her a photographic artist
# from Australia.
WOODWARD_SITE = "https://www.amywoodward.com.au/info"
WOODWARD_SOURCES = [
    "https://web.archive.org/web/20230609182633/https://foundation.app/0x269D94E3EaE94b5845971d1e2699E8e7b7BD55a7",
    "https://web.archive.org/web/20211015024112/https://twitter.com/amy___woodward/status/1448841338565238786",
]


def _date(display: str | None, earliest: str | None = None, latest: str | None = None, basis: str | None = None, status: str = "established") -> dict[str, object]:
    if display is None:
        return {"display": "n.d.", "status": "not_established", "earliest": None, "latest": None, "basis": None}
    return {"display": display, "status": status, "earliest": earliest, "latest": latest, "basis": basis}


WORKS: dict[int, dict[str, object]] = {
    11: {
        "artist_key": "amy-woodward",
        "title": "Nymphaeaceae #1",
        "series": None,
        "date": _date(None),
        "medium": "Photograph; JPEG",
        "label": (
            "Water lilies float on a dark pond. Their broad pads, green mottled with rust, crowd the lower left of "
            "the frame, and a single closed bud, white streaked with orange, rises among them. The rest of the "
            "picture is water, black and still, holding broken reflections of the trees above. The title names the "
            "water-lily family. Woodward, a photographer from Australia, issued it on Foundation as a single edition. "
            "*J in the shower #2* and *Tani and her daughters*, also hers, came to the Museum with it in the Assembly "
            "Collection."
        ),
        "alt": (
            "Colour photograph of green lily pads mottled with rust floating on dark water in the lower left, with "
            "one closed white-and-orange bud among them; the upper part of the frame is black water with faint "
            "reflections of trees."
        ),
        "sources": [("Amy Woodward, Info and CV", WOODWARD_SITE), ("Amy Woodward's Foundation profile, archived 9 June 2023", WOODWARD_SOURCES[0])],
    },
    12: {
        "artist_key": "amy-woodward",
        "title": "J in the shower #2",
        "series": None,
        "date": _date(None),
        "medium": "Photograph; JPEG",
        "label": (
            "A nude figure stands behind the hammered glass of a shower door. The glass breaks the body into soft, "
            "pebbled patches of pink and tan; dark curls frame the head, and a spot of red marks the mouth. Posture "
            "and the warmth of skin come through the glass while every detail dissolves. The title gives the sitter "
            "only an initial. Woodward issued the photograph on Foundation in November 2021 as a single edition, and "
            "her *Nymphaeaceae #1* and *Tani and her daughters* came to the Museum with it."
        ),
        "alt": (
            "Colour photograph of a nude figure with dark curly hair seen through textured shower glass, which breaks "
            "the body into blurred pink and tan patches; a touch of red marks the lips."
        ),
        "sources": [("Amy Woodward, Info and CV", WOODWARD_SITE), ("Amy Woodward's Foundation profile, archived 9 June 2023", WOODWARD_SOURCES[0])],
    },
    13: {
        "artist_key": "summer-wagner",
        "title": "Druid's Prayer #1",
        "series": None,
        "date": _date("2021", "2021-09-01", "2021-09-30", "The token's description: shot in September 2021."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "Two nude women kneel at the foot of an old tree, heads bowed toward each other and hands pressed to the "
            "earth. The trunk rises behind them in folds of grey bark, and its roots spread across the ground like "
            "the limbs of another body. Warm gold light gives skin and bark one palette. Wagner's caption places the "
            "pair \"in-between the infinite soil and mutable flesh\" and dates the photograph to September 2021. She "
            "issued it on Foundation on 11 October 2021, the same day as *Druid's Prayer #2*, which came to the "
            "Museum with it."
        ),
        "alt": (
            "Colour photograph of two nude women kneeling face to face with heads bowed and hands on the soil, at the "
            "base of a huge tree whose roots spread across the ground, in warm golden light."
        ),
        "sources": [],
    },
    14: {
        "artist_key": "summer-wagner",
        "title": "Druid's Prayer #2",
        "series": None,
        "date": _date("2021", "2021-09-01", "2021-09-30", "The token's description: shot in September 2021."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "A woman kneels in shallow brown water and bends forward until her wet curls touch the surface. Her hands "
            "reach under it, rings of ripples spread from her arms, and the water doubles her body in a darker "
            "reflection. Small tattoos mark her side and forearms. The pale, washed light turns the pond into a "
            "mirror. Wagner made the photograph in September 2021 with *Druid's Prayer #1* and gave both the same "
            "caption, \"in-between the infinite soil and mutable flesh.\" Here the soil of the first picture becomes "
            "water."
        ),
        "alt": (
            "Colour photograph of a nude woman with wet curly hair kneeling in shallow brown water, bent forward with "
            "her hands under the surface; ripples spread around her and her reflection lies below her."
        ),
        "sources": [],
    },
    15: {
        "artist_key": "chadwick-tyler",
        "title": "God's People 0075",
        "series": "God's People",
        "date": _date("2021", "2021-01-01", "2021-12-31", "The token's title gives 2021."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "Late sun strikes a pale cinder-block wall and throws the shadow of a pine across it. A young person sits "
            "on a metal chair against the wall, looking toward the street, while cups and bottles litter the pavement "
            "around the tree and two birds walk by a chain-link fence. The figure is small in the frame; the light "
            "and the long shadow carry the picture. Tyler made it in 2021 for *God's People*, a series begun in 2013. "
            "Mark Reddy, writing on the series, calls it a testament to \"the unnoticed and banal moments of "
            "everyday life in the South.\""
        ),
        "alt": (
            "Colour photograph of a person on a metal chair against a pale cinder-block wall in low sunlight, beside "
            "a pine tree whose shadow falls across the wall; cups and bottles litter the sidewalk."
        ),
        "sources": [],
    },
    16: {
        "artist_key": "chadwick-tyler",
        "title": "God's People 0072",
        "series": "God's People",
        "date": _date("2021", "2021-01-01", "2021-12-31", "The token's title gives 2021."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "A young person stands on the cracked concrete forecourt of a service station and faces the camera, "
            "wearing a pink sports top, blue running shorts and flip-flops, a pendant at the throat and a plastic bag "
            "in one hand. Behind, the station canopy shades stacked tyres, and palms and power lines fill the gap "
            "beyond. Low sun models the figure from the left. Tyler made the portrait in 2021 for *God's People*, his "
            "series on everyday life in the South, begun in 2013. The plain, frontal pose answers Mark Reddy's "
            "description of pictures with \"no gloss or overblown technique.\""
        ),
        "alt": (
            "Colour photograph of a young person in a pink sports top, blue shorts and flip-flops standing on cracked "
            "concrete in low sun, holding a plastic bag, with a service-station canopy and stacked tyres behind."
        ),
        "sources": [],
    },
    17: {
        "artist_key": "amy-woodward",
        "title": "Tani and her daughters",
        "series": None,
        "date": _date(None),
        "medium": "Photograph; JPEG",
        "label": (
            "In a dark garden, a woman in a loose white blouse sits on a chair with her daughters wrapped around her. "
            "A curly-haired child on her lap presses close, another girl leans in from behind, and their hair hides "
            "every face. Sunlight falls through the leaves in patches, and orange cosmos flowers rise on long stems "
            "in the foreground. Woodward's caption reads \"Tani and her daughters, in the flowers,\" and her statement "
            "says her work often attends to \"the early motherhood experience and the whirring visual hum of "
            "domesticity.\""
        ),
        "alt": (
            "Colour photograph of a woman in a white blouse in a shaded garden, holding two young girls whose faces "
            "are hidden in each other's hair; the younger sits on her lap, and orange flowers rise in the foreground."
        ),
        "sources": [("Amy Woodward, Info and CV", WOODWARD_SITE), ("Amy Woodward's Foundation profile, archived 9 June 2023", WOODWARD_SOURCES[0])],
    },
    18: {
        "artist_key": "chadwick-tyler",
        "title": "God's People 0067",
        "series": "God's People",
        "date": _date("2015", "2015-01-01", "2015-12-31", "The token's title gives 2015."),
        "medium": "Digital photograph, black and white; JPEG",
        "label": (
            "Three children, streaked and caked with mud, clamber over a large black rubber tube. One hugs it with "
            "both arms and looks down, a second climbs higher, and a third has turned away from the camera. In black "
            "and white, mud on skin and mud on rubber become one grey texture. Tyler made the photograph in 2015 for "
            "*God's People*, the series he began in 2013. Mark Reddy's text for the series says Tyler traces his "
            "\"cultural, political and personal roots\" through a candid record of portraits, landscapes and still "
            "life."
        ),
        "alt": (
            "Black-and-white photograph of three mud-covered children climbing over a large black rubber tube; one in "
            "the centre hugs the tube and looks down."
        ),
        "sources": [],
    },
    19: {
        "artist_key": "diana-sinclair",
        "title": "Reimagining Black Gold",
        "series": None,
        "date": _date(None),
        "medium": "Photography and generative animation, colour, silent, 10 seconds; MP4 (H.264)",
        "label": (
            "A figure stands shoulder-deep in dark water, head bowed beneath a mass of curls and both hands raised to "
            "the head. Skin and fingers shine gold against the green-black water, which moves in slow ripples for the "
            "ten seconds of the work. Sinclair's note calls it a return to \"the series that i first began with, "
            "reimagining the artwork as i am now,\" and names its means as photography and generative work. She adds "
            "that \"stepping into the depths was a risk, but it submerged me in purpose.\""
        ),
        "alt": (
            "Ten-second silent video of a figure with a mass of curly hair standing shoulder-deep in dark rippling "
            "water, head bowed and both hands raised to the head, the skin and hands shining gold."
        ),
        "sources": [],
    },
    20: {
        "artist_key": "chadwick-tyler",
        "title": "God's People 0034",
        "series": "God's People",
        "date": _date("2018", "2018-01-01", "2018-12-31", "The token's title gives 2018."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "A girl in a red-and-white majorette costume walks down a parade route, her braided hair gathered in a "
            "bun and her gaze turned aside. Behind her, girls in matching costumes carry batons along the double "
            "yellow line, and spectators crowd the kerb. The others smile toward the crowd; she looks away, and she "
            "is the one figure in sharp focus. Tyler took the photograph in 2018, five years into *God's People*, his "
            "series on everyday life in the South."
        ),
        "alt": (
            "Colour photograph of a young girl in a red-and-white majorette costume walking in a street parade and "
            "looking to one side; behind her, girls in costume carry batons along a yellow centre line past "
            "spectators."
        ),
        "sources": [],
    },
    21: {
        "artist_key": "robin-friend",
        "title": "Bastard Countryside #13 Skull",
        "series": "Bastard Countryside",
        "date": _date(None),
        "medium": "Photograph from 5 × 4 inch film; JPEG",
        "label": (
            "An old tyre leans against the trunk of a silver birch on charred, bare ground, and an animal skull rests "
            "on top of the tyre. The birch's pale bark and exposed roots stand out against the dark earth. Friend "
            "made *Bastard Countryside* in the United Kingdom on 5 × 4 inch large-format film, fifty photographs over "
            "fifteen years from 2003, and describes it as \"the struggle between humanity and nature.\" This picture "
            "compresses that struggle into one patch of ground. The Assembly Collection also holds four works from "
            "his series *APIARY*."
        ),
        "alt": (
            "Colour photograph of an old tyre leaning against the base of a silver birch on dark, burnt ground, with "
            "a small animal skull resting on the tyre and pale roots spreading out."
        ),
        "sources": [],
    },
    22: {
        "artist_key": "claudia-pawlak",
        "title": "Impulse - Self Portrait",
        "series": None,
        "date": _date(None),
        "medium": "Four photographs on medium-format colour film, scanned; JPEG",
        "label": (
            "Four square frames show the artist on a lawn before dark spruce trees, in an orange print dress, holding "
            "a bunch of lily of the valley. A garden hose sprays her from the side, and in each frame she laughs as "
            "the water arcs in. Her other hand grips the cable release that fires the camera. Pawlak calls the work "
            "\"a performance about trust and submitting to the art form,\" made on a Hasselblad 503CX with Kodak Portra "
            "400 film. Each frame is the instant she pressed the release."
        ),
        "alt": (
            "A grid of four square photographs of a woman in an orange dress holding lily of the valley on a lawn in "
            "front of spruce trees, laughing as a garden hose sprays water across her; she holds a cable release."
        ),
        "sources": [],
    },
    23: {
        "artist_key": "misha-de-ridder",
        "title": "water makes us wet",
        "series": None,
        "date": _date("2020", "2020-06-01", "2020-09-30", "The token's description: shot in Italy in the summer of 2020."),
        "medium": "Video, colour, sound, 60 seconds; QuickTime (H.264)",
        "label": (
            "The video opens on a wooded mountainside in hard sunlight, crossed by a shaft of light edged with faint "
            "spectral colour. The camera tilts down over rock and then, for most of the minute, holds close on clear, "
            "shallow water running over stones, where the ripples throw a moving net of light and the sun glints on "
            "the surface. Near the end, for about two seconds, a person in a blue checked shirt lowers their face into "
            "a stone basin beneath a thin falling stream. De Ridder made "
            "the video in Italy in the summer of 2020 for The One Minutes series *Imagine the Earth Is Your Lover*, "
            "curated by Annie Sprinkle and Beth Stephens. He pledged half of the token's sale to the two artists' "
            "nonprofit, E.A.R.T.H. Lab, in support of their ecosex movement."
        ),
        "alt": (
            "One-minute colour video with sound: a sunlit wooded mountainside crossed by a shaft of light, then clear "
            "shallow water running over stones and glinting in the sun; near the end a person lowers their face into "
            "a stone basin."
        ),
        "sources": [],
    },
    24: {
        "artist_key": "devendra-banhart",
        "title": "Crystal Scum",
        "series": None,
        "date": _date(None),
        "medium": "Photograph animated with a sound score, colour, 30 seconds; MP4 (H.264)",
        "label": (
            "A mat of yellow-green algae fills the frame, thick and folded like a relief map, and shifts slightly "
            "over thirty seconds while a sound score plays. Banhart's text tells how the work began: driving up the "
            "California coast with an app called Scum Finder, he found \"the big one I had always been searching for,\" "
            "dropped a contact microphone into it and recorded what came out. The token's description names the "
            "work's two parts: \"Photograph\" and \"Animated with Score.\""
        ),
        "alt": (
            "Thirty-second colour video with sound: a thick, folded mat of yellow-green algae fills the whole frame "
            "and shifts slightly."
        ),
        "sources": [],
    },
    28: {
        "artist_key": "amanda-lopez",
        "title": "Sacred Crown",
        "series": "Guadalupe",
        "date": _date("2019", "2019-01-01", "2019-12-31", "The token's description: Date 2019."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "Seen from behind against a cloudless blue sky, a head is wrapped in a teal durag printed with the "
            "Louis Vuitton monogram, its ties knotted at the nape and its tail falling over dark shoulders. The "
            "silk catches the light along each fold. Lopez's *Guadalupe* (2019) reinterprets the symbols of Our Lady "
            "of Guadalupe, Mexico's patron saint, and asks \"what does it mean to be divine?\" Here the teal cloth "
            "with its scattered stars and flowers recalls the Virgin's mantle, and the title calls the head it covers "
            "a crown."
        ),
        "alt": (
            "Colour photograph of the back of a head wrapped in a teal durag printed with the Louis Vuitton monogram, "
            "tied at the nape, against a clear blue sky."
        ),
        "sources": [],
    },
    29: {
        "artist_key": "laurent-chevalier",
        "title": "Enough #71",
        "series": None,
        "date": _date(None),
        "medium": "Photograph from 35 mm black-and-white negative; JPEG",
        "label": (
            "On a New York sidewalk, a girl with a paper bag on her hip reaches into the front pocket of a tall man "
            "in a Calvin Klein T-shirt. The frame cuts off his face, so the exchange plays out between her reaching "
            "hand and the shadow of his arm across his jeans. A boy waits in a doorway behind them. Chevalier's "
            "*Enough* follows Black life in New York over five years on 35 mm black-and-white film, with poems by "
            "Jamila Lysicott; the token's description names Roy DeCarava among the observers before him."
        ),
        "alt": (
            "Black-and-white street photograph: a girl holding a paper bag reaches into the pocket of a tall man in a "
            "Calvin Klein T-shirt whose face is cut off by the frame; a boy stands in a doorway behind them."
        ),
        "sources": [],
    },
    30: {
        "artist_key": "delphine-diallo",
        "title": "Samsara",
        "series": "Divine",
        "date": _date("2018", "2018-01-01", "2018-12-31", "The token's description: Date 2018."),
        "medium": "Photograph with collage; JPEG",
        "label": (
            "A young woman looks down, her braided hair built up into coils and loops studded with white beads. "
            "Around this black-and-white portrait Diallo lays a border of cut-out photographs and painted line: "
            "carved masks, temple gateways, a tiger, an elephant, a skull, studio portraits of women. The border "
            "gathers images from many places and periods around one sitter. The work belongs to *Divine*, Diallo's "
            "series of portraits of women, made with body painters and mask makers. The token's description quotes "
            "her: \"I am not taking pictures, I am giving pictures.\""
        ),
        "alt": (
            "Black-and-white portrait of a young woman looking down, her braided hair sculpted into large coils with "
            "white beads, framed by a collage border of cut-out photographs of masks, temples, animals and portraits."
        ),
        "sources": [],
    },
    31: {
        "artist_key": "delphine-diallo",
        "title": "Live and Love No. 2",
        "series": "Divine",
        "date": _date("2021", "2021-01-01", "2021-12-31", "The token's description: Date 2021."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "In close profile against a grey ground, a young woman looks past the camera. Her locs are gathered high "
            "above shaved sides, a ring passes through her nostril, and a single white painted line runs from her ear "
            "along the jaw and down the neck. The line is the only mark on the skin; it follows the profile like a "
            "contour drawn over the photograph. The portrait belongs to Diallo's *Divine*, made with body painters. "
            "The token's description says she spends more time speaking with her sitters than photographing them."
        ),
        "alt": (
            "Profile portrait of a young woman with locs gathered high and shaved sides, a nose ring, and a thin white "
            "painted line running from her ear along her jaw and down her neck, against a grey background."
        ),
        "sources": [],
    },
    32: {
        "artist_key": "delphine-diallo",
        "title": "Malick Sidibe's Camera",
        "series": "Divine",
        "date": _date("2015", "2015-01-01", "2015-12-31", "The token's description: Date 2015."),
        "medium": "Photograph with collage; JPEG",
        "label": (
            "Three twin-lens reflex cameras stand side by side on a wooden board: a Rolleiflex, a Lubitel 166 marked "
            "in Cyrillic, and a Yashica-Mat 124. Diallo surrounds the photograph with a collage of contact strips, "
            "cut-out portraits, a starfish, a shell and a feather, over strokes of black and gold paint. The title "
            "names the photographer Malick Sidibé. Among the portraits of women in *Divine*, the series this work "
            "belongs to, it turns to the tools of the studio portrait and to the photographers who used them."
        ),
        "alt": (
            "Colour photograph with collage: three old twin-lens reflex cameras, a Rolleiflex, a Lubitel 166 and a "
            "Yashica, on a wooden board, framed by contact strips, portraits, a starfish, a shell and a feather."
        ),
        "sources": [],
    },
    33: {
        "artist_key": "kiliii-yuyan",
        "title": "Captive Gyrfalcon, Nome, Alaska",
        "series": "Rumors of Arctic Belonging",
        "date": _date(None),
        "medium": "Digital photograph; JPEG",
        "label": (
            "A gyrfalcon perches on a small wooden shelf fixed to a weathered plank wall, its grey-and-white plumage "
            "barred and speckled and a leather jess hanging from one leg. The bird turns its head to the left, and "
            "the board above frames it like a sitter in a portrait. The title places it in captivity at Nome, Alaska. "
            "Yuyan made the photograph for *Rumors of Arctic Belonging*, his picture of a \"multi-chromatic Far "
            "North.\" Of Native Siberian ancestry, he writes that he experiences the Arctic \"both as an insider and an "
            "outsider.\""
        ),
        "alt": (
            "Colour photograph of a grey-and-white speckled gyrfalcon perched on a small wooden shelf against a "
            "weathered plank wall, with a leather strap hanging from its leg."
        ),
        "sources": [],
    },
    34: {
        "artist_key": "mona-kuhn",
        "title": "Succulents #32",
        "series": "Bushes and Succulents",
        "date": _date(None),
        "medium": "Colour photograph; JPEG",
        "label": (
            "A rosette of narrow silver-green leaves fills the frame. Each leaf is ribbed with a pale midline and "
            "covered in fine hairs, and at the centre new growth curls inward in loose tendrils. With the plant "
            "filling the frame, nothing shows its size. The token's description compares *Bushes and Succulents* to "
            "Georgia O'Keeffe's flower paintings and describes Kuhn's return to the darkroom for the series. *Bushes "
            "#32*, a solarized nude from the same series, came to the Museum with this work."
        ),
        "alt": (
            "Colour photograph, from above, of a plant rosette with narrow, hairy silver-green leaves radiating from "
            "a centre of curling new growth."
        ),
        "sources": [],
    },
    35: {
        "artist_key": "mona-kuhn",
        "title": "Bushes #32",
        "series": "Bushes and Succulents",
        "date": _date(None),
        "medium": "Solarized photograph; JPEG",
        "label": (
            "A nude woman with a shaved head crouches on one knee, her elbow resting on the raised knee and her eyes "
            "lowered. Solarization reverses part of the tonal scale, so a bright line outlines the body and the skin "
            "takes on a metallic sheen against the grey ground. Kuhn returned to the darkroom for *Bushes and "
            "Succulents* and made it with women of many ages and body shapes. The token's description calls "
            "solarization a darkroom process that \"unites photography with sketching.\" *Succulents #32*, a plant "
            "study from the same series, came to the Museum with this work."
        ),
        "alt": (
            "Solarized black-and-white photograph of a nude woman with a shaved head crouching on one knee, elbow on "
            "her raised knee, eyes lowered; bright edges outline her body against a grey ground."
        ),
        "sources": [],
    },
    36: {
        "artist_key": "richard-renaldi",
        "title": "Jane, Teressa, Robert, and Thomas",
        "series": "Touching Strangers",
        "date": _date(None),
        "medium": "Photograph made with an 8 × 10 inch view camera; JPEG",
        "label": (
            "Four people stand in a row on a grassy verge beside bare trees: an older woman in a green jacket, a "
            "woman in a pink cap who holds her arm, a bearded man in a navy fleece with his arm around them, and a "
            "boy whose hand he holds. They look like a family. For *Touching Strangers*, Renaldi asked strangers "
            "across the United States to pose together, touching, before his 8 × 10 inch view camera."
        ),
        "alt": (
            "Colour photograph of four people standing close in a row on grass beside bare trees: an older woman in a "
            "green jacket, a woman in a pink cap, a bearded man in a navy fleece, and a boy holding the man's hand."
        ),
        "sources": [],
    },
    37: {
        "artist_key": "julie-blackmon",
        "title": "Night Windows",
        "series": "Homegrown",
        "date": _date(None),
        "medium": "Photograph; JPEG",
        "label": (
            "Three lit windows in the bay of a grey clapboard house look into three rooms at dusk. On the left a "
            "white curtain blows outward. In the centre a man in a flat cap leans over a side table and puts his hand "
            "to a wine bottle, beside a glass and a red-shaded lamp, while a woman's bare legs stretch across the floor "
            "below him. On the right a "
            "Siamese cat lies on a blue settee beneath a portrait of a woman. Blackmon stages her photographs in her "
            "hometown of Springfield, Missouri, and the lit windows here recall Edward Hopper, one of the painters "
            "her pictures quote."
        ),
        "alt": (
            "Colour photograph at night of a grey clapboard house with three lit windows: a curtain blowing out on "
            "the left, a man by a red lamp with a woman's bare legs on the floor in the centre, a Siamese cat on a "
            "blue settee on the right."
        ),
        "sources": [],
    },
    38: {
        "artist_key": "julie-blackmon",
        "title": "Weeds",
        "series": "Homegrown",
        "date": _date(None),
        "medium": "Digital photograph; JPEG",
        "label": (
            "Children sprawl on a fringed teal blanket in a weedy summer field. A shirtless boy in a flat cap sits "
            "cross-legged on a stool and blows smoke rings into the air; a girl in a floral dress lies on cushions "
            "with her eyes closed, a small boy lies beside a sports drink, and a girl looks up at the rings and "
            "laughs. A slice of watermelon and a red flag on a pole complete the scene. As elsewhere in *Homegrown*, "
            "no adult is in sight, and the idyll carries a hint of danger."
        ),
        "alt": (
            "Colour photograph of four children on a teal blanket in a weedy field: a shirtless boy in a flat cap on "
            "a stool blowing smoke rings, two children lying on cushions, and a girl looking up and laughing."
        ),
        "sources": [],
    },
    39: {
        "artist_key": "joey-l",
        "title": "Ahemed at Dallol",
        "series": "Ethiopia",
        "date": _date(None),
        "medium": "Digital photograph; JPEG",
        "label": (
            "A man wrapped in a white cotton shawl and a patterned sarong walks away from the camera across Dallol. "
            "Yellow sulphur crusts and green pools give way to rust-red ground and a hazy horizon, where a plume of "
            "vapour rises on the right. Joey L's caption names him Ahemed: he and his father before him worked as "
            "navigators at Dallol, the hydrothermal springs of Ethiopia's Afar Region. The photograph belongs to "
            "*Ethiopia*, which Joey L, also known as Joey Lawrence, made over thirteen years. The walking figure "
            "gives the strange ground its human scale."
        ),
        "alt": (
            "Colour photograph of a man in a white shawl and patterned sarong walking away across a field of yellow "
            "sulphur crusts, green pools and red mineral ground under a hazy sky."
        ),
        "sources": [],
    },
    40: {
        "artist_key": "sally-davies",
        "title": "Charlie Romanofski",
        "series": "New Yorkers",
        "date": _date("15 July 2015", "2015-07-15", "2015-07-15", "The token's description: photographed at his apartment in the East Village on July 15, 2015."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "Charlie Romanofski sits in an office chair in his East Village apartment, one hand at his chin, "
            "looking to one side. A plaid shirt hangs open over a grey T-shirt. Behind him a map of the "
            "United States is pinned to dark green, textured walls beside a cast-iron radiator, and a coffee cup "
            "stands on the table in front. Davies, who has photographed the streets of Manhattan for some thirty "
            "years, made the portrait there on 15 July 2015 for *New Yorkers*, her series of people at home."
        ),
        "alt": (
            "Colour photograph of an older man in a black cap and open plaid shirt sitting in an office chair with "
            "his hand at his chin, in a small room with dark green walls, a map of the United States and a radiator."
        ),
        "sources": [],
    },
    41: {
        "artist_key": "kris-graves",
        "title": "The Arm of Stonewall Jackson",
        "series": "Privileged Mediocrity",
        "date": _date("2020", "2020-01-01", "2020-12-31", "The token's description: Locust Grove, Virginia, 2020."),
        "medium": "Digital photograph; JPEG",
        "label": (
            "A granite marker stands in mown grass on a rise above green fields and woods, lit by low sun. Its "
            "inscription reads \"Arm of Stonewall Jackson, May 3, 1863.\" Graves photographed it at Locust Grove, "
            "Virginia, in 2020 for *Privileged Mediocrity*, his study of systemic unfairness in the United States as "
            "it shows in the built environment and in public space. A carefully kept stone for one limb of a "
            "Confederate general carries that subject without a figure in the frame."
        ),
        "alt": (
            "Colour photograph of a weathered granite marker inscribed \"Arm of Stonewall Jackson, May 3, 1863\" in "
            "mown grass, with green fields, trees and a split-rail fence beyond under a clear sky."
        ),
        "sources": [],
    },
    42: {
        "artist_key": "alberto-rizzo",
        "title": "Eye Shadow",
        "series": None,
        "date": _date(None),
        "medium": "Photograph and drawing combined in the darkroom; JPEG",
        "label": (
            "A woman's face is drawn in flat tan with a few black outlines for the brow, the nose, the jaw and a red "
            "mouth. Into this drawing Rizzo set one photographed blue eye, shadowed with pale green, so the face "
            "looks back with a single living eye. Rizzo made *Eye Shadow* for a Harper's Bazaar beauty editorial: "
            "after photographing the model, he drew her face and dropped her eye into it in the darkroom. His work "
            "moved from fashion photography to shadow studies and cut paper over nearly forty years."
        ),
        "alt": (
            "Photograph and drawing: a stylized face in flat tan with black outlines and red lips, with one "
            "photographed blue eye with lashes and pale green eye shadow; the other eye is a curved line."
        ),
        "sources": [],
    },
    43: {
        "artist_key": "amy-elkins",
        "title": "2021_0113",
        "series": "Anxious Pleasures",
        "date": _date("2020–21", "2020-03-30", "2021-04-10", "The artist's statement: the series ran from 30 March 2020 to 10 April 2021.", status="approximate"),
        "medium": "Cyanotype on cotton; JPEG reproduction",
        "label": (
            "In a blue cyanotype, a woman raises one arm across her face and spreads her hand against the pale ground "
            "above her head, while a trailing vine of round leaves hangs over her shoulder. The raised arm hides the "
            "face. Elkins made a self-portrait every day for 377 days, from 30 March 2020 to 10 April 2021, the day "
            "of her second vaccination. She printed each as a cyanotype in whatever sunlight she could find, with "
            "what she had at hand: a budget printer, transparency film and cotton sheets pretreated with cyanotype "
            "chemicals."
        ),
        "alt": (
            "Blue cyanotype self-portrait of a woman with one arm raised across her face and her hand spread above "
            "her head, a trailing vine with round leaves over her shoulder."
        ),
        "sources": [],
    },
    44: {
        "artist_key": "amy-elkins",
        "title": "2021_0221",
        "series": "Anxious Pleasures",
        "date": _date("2020–21", "2020-03-30", "2021-04-10", "The artist's statement: the series ran from 30 March 2020 to 10 April 2021.", status="approximate"),
        "medium": "Cyanotype on cotton; JPEG reproduction",
        "label": (
            "In profile against a white wall, a woman with long dark hair lowers her eyes and holds her forearms "
            "crossed before her, in a robe printed with flowers and birds. Small notches mark the corners of the blue "
            "border. Elkins writes that the daily self-portraits of *Anxious "
            "Pleasures* began as armour against fear of the virus and turned, as isolation went on, toward boredom "
            "and grief. She printed each one as a cyanotype on cotton, rinsed in water until the blues appeared."
        ),
        "alt": (
            "Blue cyanotype self-portrait in profile of a woman with long dark hair and lowered eyes, wearing a robe "
            "printed with flowers and birds, forearms crossed in front of her, against a pale wall."
        ),
        "sources": [],
    },
}


# The tombstone's artist line: nationality and dates only where a source states
# them. Julie Blackmon and Delphine Diallo from their tokens' descriptions; Amy
# Woodward from her Foundation profile; the others from the artist-practice
# studies of batches B01-B10 (records/accessions/6529NM.2026.007/public/artists/).
ARTIST_LINES: dict[str, str] = {
    "amy-woodward": "Amy Woodward, Australian",
    "summer-wagner": "Summer Wagner, born 1996",
    "chadwick-tyler": "Chadwick Tyler",
    "diana-sinclair": "Diana Sinclair, born 2004",
    "robin-friend": "Robin Friend, British Australian, born 1983",
    "claudia-pawlak": "Claudia Pawlak",
    "misha-de-ridder": "Misha de Ridder, born 1971",
    "devendra-banhart": "Devendra Banhart, born 1981",
    "amanda-lopez": "Amanda Lopez, Mexican American",
    "laurent-chevalier": "Laurent Chevalier",
    "delphine-diallo": "Delphine Diallo, French-Senegalese, born 1977",
    "kiliii-yuyan": "Kiliii Yuyan, born 1979",
    "mona-kuhn": "Mona Kuhn, born 1969",
    "richard-renaldi": "Richard Renaldi, born 1968",
    "julie-blackmon": "Julie Blackmon, American, born 1966",
    "joey-l": "Joey L, Canadian, born 1989",
    "sally-davies": "Sally Davies",
    "kris-graves": "Kris Graves, born 1982",
    "alberto-rizzo": "Alberto Rizzo, Italian, 1931–2004",
    "amy-elkins": "Amy Elkins, born 1979",
}


# Artist-practice studies of batches B01-B10, by artist key.
STUDIES = {
    key: f"records/accessions/6529NM.2026.007/public/artists/{key}-artist-practice.md"
    for key in (
        "summer-wagner", "chadwick-tyler", "diana-sinclair", "robin-friend", "misha-de-ridder",
        "devendra-banhart", "amanda-lopez", "laurent-chevalier", "delphine-diallo", "kiliii-yuyan",
        "mona-kuhn", "richard-renaldi", "julie-blackmon", "joey-l", "sally-davies", "kris-graves",
        "alberto-rizzo", "amy-elkins", "amy-woodward", "claudia-pawlak",
    )
}


ARTISTS: dict[str, dict[str, str | None]] = {
    "amy-woodward": {"name": "Amy Woodward", "id_map_key": "amy-woodward"},
    "summer-wagner": {"name": "Summer Wagner", "id_map_key": "summer-wagner"},
    "chadwick-tyler": {"name": "Chadwick Tyler", "id_map_key": "chadwick-tyler"},
    "diana-sinclair": {"name": "Diana Sinclair", "id_map_key": "diana-sinclair"},
    "robin-friend": {"name": "Robin Friend", "id_map_key": "robin-friend"},
    "claudia-pawlak": {"name": "Claudia Pawlak", "id_map_key": "claudia-pawlak"},
    "misha-de-ridder": {"name": "Misha de Ridder", "id_map_key": "misha-de-ridder"},
    "devendra-banhart": {"name": "Devendra Banhart", "id_map_key": "devendra-banhart"},
    "amanda-lopez": {"name": "Amanda Lopez", "id_map_key": "amanda-lopez"},
    "laurent-chevalier": {"name": "Laurent Chevalier", "id_map_key": "laurent-chevalier"},
    "delphine-diallo": {"name": "Delphine Diallo", "id_map_key": "delphine-diallo"},
    "kiliii-yuyan": {"name": "Kiliii Yuyan", "id_map_key": "kiliii-yuyan"},
    "mona-kuhn": {"name": "Mona Kuhn", "id_map_key": "mona-kuhn"},
    "richard-renaldi": {"name": "Richard Renaldi", "id_map_key": "richard-renaldi"},
    "julie-blackmon": {"name": "Julie Blackmon", "id_map_key": "julie-blackmon"},
    "joey-l": {"name": "Joey L", "id_map_key": "joey-l"},
    "sally-davies": {"name": "Sally Davies", "id_map_key": "sally-davies"},
    "kris-graves": {"name": "Kris Graves", "id_map_key": "kris-graves"},
    "alberto-rizzo": {"name": "Alberto Rizzo", "id_map_key": "alberto-rizzo"},
    "amy-elkins": {"name": "Amy Elkins", "id_map_key": "amy-elkins"},
}
