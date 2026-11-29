"""Catalogue text for the 52 Assembly works on the OpenSea Shared Storefront (6529NM.2026.007.108-.159).

Each entry holds what a cataloguer wrote after looking at the retained original and reading the sources:
title, creator, date, medium, label, alt text and the sources behind them. Facts about the token, its
metadata and its media come from the technical evidence and are added by the builder, not written here.

Dates: ``status`` follows the WORK creation-date vocabulary. ``basis`` names the source of the date.
"""

from __future__ import annotations

# Sources cited by more than one entry.
ASSEMBLY_VERSE = ("Assembly Curated on Verse", "https://verse.works/assembly-curated")
CARTAGENA_EASTMAN = ("George Eastman Museum, Alejandro Cartagena: Photo Structure", "https://www.eastman.org/alejandro-cartagena-photo-structure-foto-estructura")
MICKEY_SMITH_EVENTS = ("Mickey Smith, Library of Obsolescence NFT collection", "https://www.mickeysmith.com/events/6lpog8noiombscdpqmdx1vsqitilsv")
GRAVES_FSTOP = ("F-Stop Magazine, review of Privileged Mediocrity (2024)", "https://fstopmagazine.com/blog/2024/book-review-privileged-mediocrity-by-kris-graves")
MCB_ONDAS = ("Michael Christopher Brown, Ondas (Waves)", "https://www.michaelchristopherbrown.com/cuba/ondas")
OPENSEA_LASONDAS = ("OpenSea, LAS ONDAS, collection page with 35, 12 and 19, archived 20 March 2023", "https://web.archive.org/web/20230320012010/https://opensea.io/collection/lasondas")
GRAVES_NATGEO = ("National Geographic, Toppling statues is a first step toward ending Confederate myths, 2 July 2020", "https://www.nationalgeographic.com/history/article/toppling-statues-is-first-step-toward-ending-confederate-myths")
BRAGA_LEME = ("Galeria Leme, Luiz Braga", "https://galerialeme.com/en/artist/luiz-braga/")
GORDON_VERSE = ("Portrait Studio by Daniel Gordon on Verse", "https://verse.works/series/portrait-studio-by-daniel-gordon")
GORDON_WIKI = ("Daniel Gordon (artist), Wikipedia", "https://en.wikipedia.org/wiki/Daniel_Gordon_(artist)")
PAWLAK_PHMUSEUM = ("Claudia Pawlak, Most Importantly, Love Your Mother, PhMuseum", "https://phmuseum.com/projects/most-importantly-love-your-mother")
VILJOEN_NOTE = None

NOT_ESTABLISHED = {"display": "n.d.", "status": "not_established", "earliest": None, "latest": None, "basis": "The token metadata and the sources consulted give no date for this photograph."}
TWENTIETH_CENTURY = {
    "display": "20th century",
    "status": "approximate",
    "earliest": "1901-01-01",
    "latest": "2000-12-31",
    "basis": "The token describes a found print from Mexico in The Alejandro Cartagena Archive.",
}


def cartagena(n, title, category_text, label, alt, date=None):
    return {
        "n": n,
        "title": title,
        "artist": "alejandro-cartagena",
        "creator": "Alejandro Cartagena",
        "photographer": "Unidentified",
        "series": "PRJ-0205",
        "series_name": "The Alejandro Cartagena Archive",
        "date": date or TWENTIETH_CENTURY,
        "medium": "Found gelatin silver print, digitized; digital image (PNG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": label,
        "alt": alt,
        "sources": [CARTAGENA_EASTMAN] if "landfill" in label else [],
        "documentation": "amber",
        "category": category_text,
    }


WORKS = [
    {
        "n": 108,
        "title": "The Heights #21",
        "artist": "matthew-porter",
        "creator": "Matthew Porter",
        "series_name": "The Heights",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A Mercury Cougar hangs in the evening sky above a Los Angeles street, level with the streetlights and the wires strung from a wooden pole. Low sun warms the houses and palms at left, and beside the pole a yellow sign warns of a stop ahead. Matthew Porter makes the pictures in *The Heights* by suspending model cars on strings in the studio and photographing hilly streets at sunset as backdrops. The car takes the same warm light as the houses below it. Aperture published *The Heights* as a book in 2019."
        ),
        "alt": (
            "Colour photograph of a dark red Mercury Cougar floating in a pale evening sky above a sloping street. Below it stand a wooden utility pole with two streetlights and a yellow stop-ahead sign, and palms and houses lit orange by the low sun."
        ),
        "sources": [
            ("Ecurie, The art of Matthew Porter", "https://ecurie.co.uk/blog/2019/11/27/the-art-of-matthew-porter"),
            ("Aperture, Matthew Porter: The Heights", "https://store.aperture.org/products/matthew-porter-the-heights"),
            ("The Heights by Matthew Porter on Verse", "https://verse.works/series/the-heights-by-matthew-porter"),
        ],
        "documentation": "amber",
    },
    {
        "n": 109,
        "title": "COMMUNICATION BREAKDOWN",
        "artist": "samedixs",
        "creator": "Yener Torun",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "The top of a brick building fills the lower half of an almost square frame against a flat blue sky. Its upper storey is clad in diagonal stripes of orange, blue, red, yellow, white and navy, and the six square windows below are framed in white, red, blue and orange. A white utility pole rises through the middle of the facade, and wires run from its crossarm up and out of the frame, thin dark lines against the painted stripes. Yener Torun, trained as an architect and based in Istanbul, isolates facades against the sky until only line and colour remain. He released the photograph in 2021 in *Color Block Party*, thirty pictures of buildings issued on OpenSea through Samedixs, a project that brought several artists' work to the platform; the account samedixs.eth issued the token."
        ),
        "alt": (
            "Colour photograph of the top of a red brick building against a bright blue sky, its upper storey painted in diagonal stripes of orange, blue, red, yellow, white and navy. Six windows below have coloured frames; a white utility pole stands in front."
        ),
        "sources": [],
        "documentation": "amber",
    },
    {
        "n": 110,
        "title": "Urban Anomalies #68",
        "artist": "ben-zank",
        "creator": "Ben Zank",
        "series_name": "Urban Anomalies",
        "date": {"display": "2021", "status": "established", "earliest": "2021-01-01", "latest": "2021-12-31", "basis": "The token metadata titles the photograph Growth Plan, 2021."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A figure in a tweed jacket stands in a sidewalk tree pit, wrapped in the broad leaves of a plant topped with red flowers. A strip of forehead shows between the leaves, and a red sock shows above one shoe. A tan brick wall with two windows runs flat behind. Ben Zank stages his photographs as small performances in ordinary streets; *Urban Anomalies* gathers about a decade of them, the earliest from 2013. The token names this one *Urban Anomalies #68*. Zank's own title is *Growth Plan*, 2021, and his caption reads: “I have a plan. I'm just not telling you what it is.”"
        ),
        "alt": (
            "Colour photograph of a person in a tweed jacket standing in a square of earth on a city sidewalk, hidden inside a large green plant with red flowers except for part of the forehead. Behind is a tan brick wall with two windows."
        ),
        "sources": [
            ("Feature Shoot, A Decade of Surrealist Photos Released As NFTs, 18 April 2022", "https://featureshoot.com/?p=148098"),
            ("Creative Boom, Ben Zank", "https://www.creativeboom.com/work/photographer-ben-zank-question-norms-through-hyper-staged-compositions-and-performance-art/"),
        ],
        "documentation": "green",
    },
    cartagena(
        111, "Siblings #14", "found photos of siblings in Mexico",
        "Two girls in long white robes and veils stand side by side before a stone wall, hands folded in front of them. Alejandro Cartagena finds discarded photographs like this gelatin silver print at open-air flea markets and street markets in Mexico City, and he files this one with his photographs of siblings. A pale vertical band crosses the right side of the print and cuts the wall in two. The younger girl looks straight at the camera; her taller sister turns her eyes down.",
        "Black-and-white photograph with a deckled border of two young girls in long white robes and white veils standing close together in front of a stone building. A pale vertical streak runs down the right side of the image.",
    ),
    cartagena(
        112, "Group of friends #79", "found portraits of groups of friends in Mexico",
        "Four young women sit together in the shade of a stone arcade, with flowers massed beside them. Cartagena collects photographs like this one at flea markets and street markets in Mexico City, and groups of friends are one of his archive's recurring subjects. One woman wears a beaded cap and an embroidered blouse, another a pale shawl, a third a flat cap and a heavy knitted jacket; the fourth, in a ribbon headband, turns away. A hand at the right edge holds the neck of a stringed instrument.",
        "Faded black-and-white photograph of four young women seated close together under a stone arcade, one in a beaded cap, one in a white shawl, one in a flat cap and sweater, and one in a ribbon headband. Flowers stand at the left.",
    ),
    cartagena(
        113, "Group of friends #61", "found portraits of groups of friends in Mexico",
        "A man in a fedora and a double-breasted suit stands between two women in long dark coats with fur collars and cuffs. Cartagena, whose practice in photography began in an archive, writes that found prints like this one tie present-day Mexico to its historical origins. The three pose on a wide paved square crossed by tram rails; behind them rise lamp standards and the columned front of a neoclassical building. All three face the camera squarely.",
        "Sepia photograph of a man in a hat and suit standing between two women in long dark coats with fur collars on a paved city square. A neoclassical building with columns and ornate street lamps is behind them.",
    ),
    cartagena(
        114, "Group of friends #59", "found portraits of groups of friends in Mexico",
        "Two women stand before the carved stone doorway of a church, in a picture Cartagena keeps with his groups of friends. The woman at left smiles and holds a baby wrapped in a white knitted hood and coat. The woman at right, her hair raised in a tall beehive, wears a striped cardigan over a sweater patterned with running horses and holds a handbag at her waist. Passers-by cross the plaza behind them.",
        "Black-and-white photograph of two women standing in front of a carved church doorway. The woman on the left holds a baby in a white knitted hood; the woman on the right has a tall beehive hairstyle, a striped cardigan and a handbag.",
    ),
    cartagena(
        115, "Group of friends #58", "found portraits of groups of friends in Mexico",
        "Adults and children crowd around a table under a woven image of the Last Supper, and tall gladioli rise at the right. Cartagena sorts the found photographs of his archive into kinds of picture, from studio portraits to gatherings like this one. The print has yellowed and its corners are worn. Most faces turn to the camera, and near the front a girl with a bandage over one eye looks straight into it.",
        "Yellowed photograph of a large group of adults and children gathered close together at a table. A tapestry of the Last Supper hangs on the wall behind them, and tall flowers stand at the right.",
    ),
    cartagena(
        116, "Group of friends #52", "found portraits of groups of friends in Mexico",
        "A young man and two women lean on a parapet high above a town, its flat roofs and low hills spread out behind them. Cartagena describes his archive as a way of tying the social and political realities of present-day Mexico to their historical origins; this deckle-edged print is one of its groups of friends. The wind lifts a scarf from the shoulders of the woman in the middle, and the woman at right wears a dress printed with large pale leaves. She and the young man smile into strong sun.",
        "Black-and-white photograph with a deckled edge of a smiling young man and two women leaning on a rooftop railing, with low buildings and hills behind them. The middle woman's scarf blows in the wind.",
    ),
    cartagena(
        117, "Portraits of Women #81", "found portraits of 20th century women in Mexico",
        "A middle-aged woman with dark, waved hair looks out from a soft, mottled studio background. Cartagena finds prints like this at flea markets and street markets in Mexico City and keeps them as found portraits of twentieth-century women in Mexico. The focus holds on her face and falls away at the shoulders of her dark dress, where a brooch catches the light. The print is cracked at the corners and trimmed unevenly along the top.",
        "Sepia studio portrait of a middle-aged woman with dark wavy hair and a dark dress with a brooch, against a blurred mottled background. The print is creased at the corners and cut unevenly at the top.",
    ),
    cartagena(
        118, "Portraits of Women #75", "found portraits of 20th century women in Mexico",
        "A woman with bobbed dark hair and small drop earrings faces the camera squarely. Cartagena searches open-air markets in Mexico City for discarded photographs like this one and keeps it with his portraits of women. Her dark blouse carries a bold pattern of pale chevrons that fan out from the neckline. The lighting is even and frontal, close to that of an identity photograph, and her mouth is set straight.",
        "Black-and-white head-and-shoulders portrait of a woman with short dark hair and earrings, facing the camera, wearing a dark blouse with a large pale zigzag pattern around the neckline.",
    ),
    cartagena(
        119, "Portraits of Women #68", "found portraits of 20th century women in Mexico",
        "A woman in a dark dress and a long pearl necklace sits in a high-backed wicker chair whose scrolls spread behind her like a fan. One arm rests on the chair, the other in her lap. A painted landscape backdrop and a bare floor complete the studio. The photograph is mounted on a card cut with an ornamental crest along its top edge; the print was digitized with its mount, so the crest is part of the picture.",
        "Black-and-white full-length studio portrait of a woman in a dark dress and pearl necklace seated in an ornate wicker chair, mounted on a grey card with a decorative cut-out crest at the top.",
    ),
    cartagena(
        120, "Portraits of Women #56", "found portraits of 20th century women in Mexico",
        "A young woman with long dark hair swept back from her face smiles and looks off to the right. Cartagena describes his archive as a rescue of images like this one. Her hair rises high at the crown and falls loose behind her shoulders, and a small pendant hangs at the neckline of her dark V-neck dress. The studio has given her an even grey background and soft light that models the face.",
        "Black-and-white studio portrait of a smiling young woman with long dark hair swept back, wearing a dark V-neck dress and a pendant necklace, looking to the right against a grey background.",
    ),
    cartagena(
        121, "Portraits of Men #61", "found portraits of men in Mexico",
        "A man in a dark fedora and overcoat looks past the camera, his face lit hard from one side. Cartagena collects prints like this at flea markets and street markets in Mexico City and keeps this one with the found portraits of men in his archive. Below the collar the image fades into the cream of the paper, a vignette printed into the photograph, and the print is trimmed at a slight angle.",
        "Sepia head-and-shoulders portrait of a man in a dark fedora, overcoat and tie, looking to the side, his face strongly lit from the left. The image fades out into the cream paper at the bottom.",
    ),
    cartagena(
        122, "Portraits of Men #60", "found portraits of men in Mexico",
        "A boy in a double-breasted suit and a patterned bow tie sits for a studio portrait, hands in his lap. A painted backdrop with a Greek key border stands behind him. The print is set in an embossed card mount with a wave pattern; pink stains spread across its lower corners, and a crack runs through the upper right. Cartagena placed the boy, dressed in a man's suit, among his portraits of men.",
        "Sepia studio portrait of a boy in a double-breasted suit and bow tie, set in a cream embossed card mount with pink stains at the lower corners.",
    ),
    cartagena(
        123, "Group of friends #42", "found portraits of groups of friends in Mexico",
        "Ten men and boys pose on a broad stretch of sand and stones, five boys crouching in front and five men standing behind, two of them in wide-brimmed hats. Cartagena keeps the photograph with his groups of friends. A line of trees closes the horizon. The group is small in the frame, and most of the creased and cracked print is given to the open ground around them.",
        "Faded black-and-white photograph of five men standing and five boys crouching on a wide expanse of sand and stones, small in the frame, with a line of trees on the horizon.",
    ),
    cartagena(
        124, "Group of friends #39", "found portraits of groups of friends in Mexico",
        "Five young men in uniform, three of them in caps, stand behind four young women seated at a table covered with a cloth. Cartagena collects photographs like this one at street markets in Mexico City. One man raises a cigarette to his mouth; another grins. The room is plain and the flash is strong, and on the wall hang calendars for the insurer Protección Mutua, one showing a woman on a swing.",
        "Black-and-white photograph of five young men in uniform standing behind four young women seated at a table with a white cloth. Calendars advertising Protección Mutua hang on the wall behind them.",
    ),
    cartagena(
        125, "Group of friends #30", "found portraits of groups of friends in Mexico",
        "Five people rest on a steep ridge high above ranges of mountains that fade into haze; Cartagena keeps the photograph with his groups of friends. A man stands at left above a crouching companion; three more sit against a dark outcrop at right, one in a pale headscarf. The people keep to the lower half of the frame, and the ranges and sky fill the upper half. Pale patches streak the slope, and the farthest peaks almost dissolve into the sky.",
        "Black-and-white photograph of five people on a steep rocky mountain ridge, one man standing, one crouching and three seated against a rock, with hazy ranges of mountains stretching into the distance.",
    ),
    cartagena(
        126, "Group of friends #26", "found portraits of groups of friends in Mexico",
        "A roomful of men in suits sit on a sofa and chairs around a glass table set with flowers and glasses; a ceramic panther lies on the shelf beneath. Cartagena finds photographs of ordinary gatherings like this one at flea markets and street markets in Mexico City. A crack runs down the print at left. Several of the men are laughing and some hold papers, and behind them a gilt mantel clock stands against wallpaper patterned with blossoming branches.",
        "Black-and-white photograph of a group of men in suits seated and standing around a glass coffee table with flowers in a living room with branch-patterned wallpaper. A ceramic panther lies under the table.",
    ),
    cartagena(
        127, "Group of friends #24", "found portraits of groups of friends in Mexico",
        "Four men share a small table crowded with bottles and food wrapped in paper, under potted plants in a courtyard. Cartagena writes that rescuing photographs like this one is central to his relationship with the medium. The print has faded to a warm sepia, and its white border is deckled. The man at left, in a white shirt and a chain bracelet, smiles at the camera; beside him sits a man in a suit and tie, and at right two older men in hats.",
        "Faded sepia photograph with a deckled white border of four men around a small table of bottles and food among potted plants. One man in a white shirt smiles at the camera.",
    ),
    cartagena(
        128, "Group of friends #22", "found portraits of groups of friends in Mexico",
        "A small group of friends has climbed onto a boulder above a waterfall, the water blurred white as it pours past the rock. The figures sit and stand among trees near the top of the frame, tiny against the stone. The print has a cool blue-green tone, and the date 1-14-37 is written in ink along its upper margin. The figures are too small for their faces to read.",
        "Blue-toned photograph of a small group of people sitting and standing on top of a large rock beside a waterfall, surrounded by trees. A handwritten date, 1-14-37, is inked on the top margin.",
        date={"display": "1937", "status": "approximate", "earliest": "1937-01-01", "latest": "1937-12-31", "basis": "The print is inscribed 1-14-37 in ink on its upper margin; the inscription is read from the retained original."},
    ),
    cartagena(
        129, "Portraits of Men #34", "found portraits of men in Mexico",
        "A young man with short dark hair looks directly at the camera in an oval head-and-shoulders portrait. Cartagena keeps the print with his found portraits of men in Mexico. The young man wears a dark jacket, a striped shirt and a patterned tie. The print is cut to the oval, the fine, regular texture of its paper shows across his face, and a few dark spots mark the forehead and the top of the oval.",
        "Oval black-and-white portrait of a young man with short dark hair, a dark jacket, striped shirt and patterned tie, looking straight at the camera. The paper has a fine dotted texture.",
    ),
    cartagena(
        130, "Babies #9", "found photos of babies in Mexico",
        "A baby with dark curls laughs, mouth open, eyes turned to something at the left of the camera. Cartagena gathers such pictures in his archive as found photographs of babies in Mexico. The studio has vignetted the image so that the head and shoulders float on cream paper, in the upper half of a broad, plain sheet crossed by fine scratches.",
        "Sepia vignetted studio portrait of a laughing baby with dark curly hair, looking to the left, fading into a large area of cream paper.",
    ),
    cartagena(
        131, "Landscapes #5", "found photos of landscapes in Mexico",
        "Steep cliffs close a mountain valley under a clouded sky, the slopes below dark with scrub. The cliffs rise in layered bands of pale rock. Cloud fills the upper third of the frame. The foreground is out of focus, and the print's edges are torn away at the corners. Cartagena files it among his found photographs of landscapes in Mexico. The valley is empty of people and buildings.",
        "Black-and-white photograph of a mountain valley with steep rocky cliffs under a cloudy sky, on paper with torn, ragged corners.",
    ),
    cartagena(
        132, "Religion #3", "found photos depicting religious rituals from Mexico",
        "A girl in a white dress and veil, with flowers in her hair, kneels at a prie-dieu, hands joined in prayer, beside a long candle tied with a ribbon. The painted backdrop shows Christ holding a chalice and offering her the host, so that the studio stages her First Communion as a meeting with him. A water stain on the print leaves a brown ring at right. Cartagena gathers photographs of religious rituals in Mexico under the title *Religion*.",
        "Sepia studio photograph of a girl in a white dress, veil and flower crown kneeling at a prayer stool with her hands joined. A painted backdrop behind her shows Christ holding a chalice and offering her the communion wafer.",
    ),
    cartagena(
        133, "Portraits of Women #23", "found portraits of 20th century women in Mexico",
        "A young woman with long dark curls parted at the centre looks out with a steady, unsmiling gaze. Cartagena keeps the portrait with his found portraits of twentieth-century women. Light falls evenly across her face; a high-necked blouse with small embroidered dots rises to her chin. Her dark hair falls past her shoulders and fills both edges of the frame, and a small tear breaks the right edge of the print.",
        "Black-and-white portrait of a young woman with long dark curly hair parted in the middle and a high-necked dotted blouse, looking straight at the camera. A small tear marks the right edge.",
    ),
    cartagena(
        134, "Portraits of Women #44", "found portraits of 20th century women in Mexico",
        "A woman with elaborately pinned curls, pearl earrings and a thick knotted necklace looks straight out from a studio portrait. Her striped blouse is cut in bold diagonals. Damage has spread along the right side of the print: the emulsion has flaked and stained into patches of rust and white from the shoulder to the top edge. The flaking stops at the edge of her face, which stays clear.",
        "Black-and-white portrait of a woman with pinned-up curls, pearl earrings, a knotted necklace and a striped blouse. The right side of the print is badly damaged, with flaking, rust-coloured stains and white losses.",
    ),
    cartagena(
        135, "Portraits of Women #17", "found portraits of 20th century women in Mexico",
        "A young woman wears a dark shawl drawn over her head and closed under the chin, so that only her face and a little hair show. Cartagena collects such prints at markets in Mexico City and keeps this one with his found portraits of twentieth-century women. The studio has vignetted the portrait into a soft sepia oval on a large cream card, and from its centre she looks directly at the camera.",
        "Sepia vignetted portrait of a young woman wearing a dark shawl over her head, looking at the camera, set in the middle of a large cream card.",
    ),
    {
        "n": 136,
        "title": "Centralia #7",
        "artist": "poulomi-basu",
        "creator": "Poulomi Basu",
        "series_name": "Centralia",
        "date": {"display": "2010–2020", "status": "approximate", "earliest": "2010-01-01", "latest": "2020-12-31", "basis": "Photoworks dates the Centralia project 2010–2020; the token gives no date for this photograph."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A ridge of broken earth and rock rises into a sky thick with brown haze. Smoke drifts from its slopes, and a dirt road curves through the cut ground below. Poulomi Basu made *Centralia* in India between 2010 and 2020. The series follows a hidden war between a guerrilla army, an Indigenous people and the Indian state, and it moves between documentary and fiction. Here the subject is the ground itself, stripped and smoking. Dewi Lewis Publishing issued *Centralia* as a book in 2020, and Assembly released it as NFTs in January 2022."
        ),
        "alt": (
            "Colour photograph of a barren ridge of broken grey and brown earth with smoke rising from its slopes under a hazy brown sky. A dirt road winds through the excavated landscape below."
        ),
        "sources": [
            ("Photoworks, Centralia 2010–2020", "https://photoworks.org.uk/loc/centralia-2010-2020"),
            ("Dewi Lewis Publishing, Centralia", "https://www.dewilewis.com/products/centralia"),
            ("Poulomi Basu, About", "https://www.poulomibasu.com/about"),
            ("Centralia by Poulomi Basu on Verse", "https://verse.works/series/centralia-by-poulomi-basu"),
        ],
        "documentation": "green",
    },
    {
        "n": 137,
        "title": "SK876_02",
        "artist": "grayson-lauffenburger",
        "creator": "Grayson Lauffenburger",
        "series_name": "SK876",
        "date": NOT_ESTABLISHED,
        "medium": "Black-and-white photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A boy holds a skateboard behind his head with both hands, its wheels sticking out on either side like the ends of a yoke. The photograph belongs to *SK876*, Grayson Lauffenburger's series on skateboarding in Kingston, Jamaica; the title joins SK to 876, Jamaica's telephone area code. The deck graphic reads Jamaica, and the boy's T-shirt reads Eastern Division Champions. The square black-and-white frame sets him against a white ground inside a thick black border, and he looks straight into the lens."
        ),
        "alt": (
            "Square black-and-white photograph of a boy holding a skateboard horizontally behind his head with both hands, looking directly at the camera, against a white background inside a thick black border. His T-shirt reads Eastern Division Champions."
        ),
        "sources": [("Grayson Lauffenburger, SK876", "https://www.graysonlauffenburger.com/sk876")],
        "documentation": "amber",
    },
    {
        "n": 138,
        "title": "From The Other Side #13",
        "artist": "michelle-viljoen",
        "creator": "Michelle Viljoen",
        "series_name": "From The Other Side",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Late sun throws leaf shadows across a pair of carved wooden doors. A notice behind the glass gives the hours of a civil court and its small claims sitting. In the left panel a carved bearded figure hauls on a rope; at the centre, behind the glass, two hands grip the brass bars of the door from inside. Of the person inside, only the hands and dark sleeves show. Michelle Viljoen photographs people through windows and glass doors, and *From The Other Side* gathers five years of such pictures from Cape Town, New York City, London and Japan."
        ),
        "alt": (
            "Colour photograph of red-brown carved wooden doors with glass panels in dappled sunlight. A court notice is taped inside the glass, a carved figure hauling a rope decorates the left panel, and two hands hold the brass door bars from inside."
        ),
        "sources": [],
        "documentation": "amber",
    },
    {
        "n": 139,
        "title": "From The Other Side #12",
        "artist": "michelle-viljoen",
        "creator": "Michelle Viljoen",
        "series_name": "From The Other Side",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "An older man in a plaid shirt sits with his back to the street, reading papers at a shop window. The glass carries reflections of parked cars and part of the shop's lettering, and a takeaway cup stands on the ledge outside. The photographer stands on the street side, and the window stays between viewer and sitter. Michelle Viljoen released *From The Other Side* as thirty photographs drawn from five years of work in Cape Town, New York City, London and Japan."
        ),
        "alt": (
            "Dark colour photograph taken through a shop window of a grey-haired man in a plaid shirt seen from behind, reading papers at a counter. Reflections of cars and window lettering cross the glass, and a paper coffee cup sits on the ledge outside."
        ),
        "sources": [],
        "documentation": "amber",
    },
    {
        "n": 140,
        "title": "Serce Matki #8",
        "artist": "claudia-pawlak",
        "creator": "Claudia Pawlak",
        "series": "PRJ-0212",
        "series_name": "Serce Matki",
        "date": {"display": "2019", "status": "established", "earliest": "2019-01-01", "latest": "2019-12-31", "basis": "The token metadata dates the Serce Matki body of work to 2019."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A Polish workplace identity card issued in Ostróda in January 1990 lies open on green and cream ceramic tiles, its photograph showing a young woman with permed hair. Beside it is a handwritten English exercise in which “very happy” is turned into negatives and questions. Claudia Pawlak made *Serce Matki* (*Mother's Heart*) in 2019 from the letters and documents of her mother's life in Poland, and from portraits of the women of the family. The title comes from a Polish children's rhyme that puts a mother's heart above roses and pansies."
        ),
        "alt": (
            "Square colour photograph, from above, of an open Polish identity card with a photograph of a young woman and red stamps, and a handwritten English grammar exercise on white paper, laid on green and cream patterned tiles."
        ),
        "sources": [PAWLAK_PHMUSEUM],
        "documentation": "green",
    },
    {
        "n": 141,
        "title": "Serce Matki #5",
        "artist": "claudia-pawlak",
        "creator": "Claudia Pawlak",
        "series": "PRJ-0212",
        "series_name": "Serce Matki",
        "date": {"display": "2019", "status": "established", "earliest": "2019-01-01", "latest": "2019-12-31", "basis": "The token metadata dates the Serce Matki body of work to 2019."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A photo-lab envelope lies on a brown carpet. Tucked into it is a wedding card printed MŁODEJ PARZE, to the young couple, showing a bride and groom about to kiss; laid over the couple is an instant photograph of a woman posing in a polka-dot swimsuit beside a potted palm. Claudia Pawlak built *Serce Matki* from her mother's archive of letters, photographs and documents from Poland, looking for her mother's life outside motherhood. Here a wedding card and a snapshot of a woman at ease share one envelope."
        ),
        "alt": (
            "Square colour photograph, from above, of a white photo envelope on brown carpet holding a wedding card of a bride and groom with the words Młodej Parze, and an instant photo of a woman in a polka-dot swimsuit laid on top."
        ),
        "sources": [PAWLAK_PHMUSEUM],
        "documentation": "green",
    },
    {
        "n": 142,
        "title": "Serce Matki #4",
        "artist": "claudia-pawlak",
        "creator": "Claudia Pawlak",
        "series": "PRJ-0212",
        "series_name": "Serce Matki",
        "date": {"display": "2019", "status": "established", "earliest": "2019-01-01", "latest": "2019-12-31", "basis": "The token metadata dates the Serce Matki body of work to 2019."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A woman sits against a stone wall in low sun, eyes closed, in a metallic rose-gold jacket and a flowered scarf. The shadow of a hand falls across her forehead and eyes. Dry grass fills the slope behind her. *Serce Matki* includes portraits of Claudia Pawlak, her mother and her sister, made in 2019, and follows a mother and a daughter as they move from dependence to separate lives. The sun makes the rose-gold jacket shine like foil."
        ),
        "alt": (
            "Square colour photograph of a woman with shoulder-length brown hair sitting against a stone wall in sunlight, eyes closed, in a shiny rose-gold jacket and a floral scarf. The shadow of a hand falls across her eyes; dry grass is behind her."
        ),
        "sources": [PAWLAK_PHMUSEUM],
        "documentation": "green",
    },
    {
        "n": 143,
        "title": "EBONY #1",
        "artist": "mickey-smith",
        "creator": "Mickey Smith",
        "series": "PRJ-0207",
        "series_name": "Library of Obsolescence",
        "date": {"display": "2008", "status": "established", "earliest": "2008-01-01", "latest": "2008-12-31", "basis": "The token metadata records the photograph as made at Carleton College Gould Library in 2008."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Two bound volumes of *EBONY* stand on a library shelf against black, their cloth spines lettered in white. The nearer spine is sharp; the one behind falls out of focus. Mickey Smith photographed them in 2008 at the Gould Library of Carleton College in Northfield, Minnesota, untouched and lit as she found them. For nearly two decades she has photographed bound periodicals in libraries as the volumes are withdrawn. *EBONY #1* is the first of the three images of her *EBONY* triptych in *Library of Obsolescence*, her NFT collection of 2021; the Museum holds all three."
        ),
        "alt": (
            "Colour photograph of two black cloth book spines lettered EBONY in white, against a black background. The spine on the right is in focus; the one on the left is blurred."
        ),
        "sources": [MICKEY_SMITH_EVENTS],
        "documentation": "green",
    },
    {
        "n": 144,
        "title": "EBONY #2",
        "artist": "mickey-smith",
        "creator": "Mickey Smith",
        "series": "PRJ-0207",
        "series_name": "Library of Obsolescence",
        "date": {"display": "2008", "status": "established", "earliest": "2008-01-01", "latest": "2008-12-31", "basis": "The token metadata records the photograph as made at Carleton College Gould Library in 2008."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Four volumes of *EBONY* stand side by side, their black cloth spines lettered in white at slightly different heights. Mickey Smith made the photograph in 2008 at Carleton College's Gould Library in Northfield, Minnesota, as the second image of the *EBONY* triptych in *Library of Obsolescence*. She photographs the stacks as the last reader left them, with no added light, and calls the spines of withdrawn periodicals “mantras of particular moments in our history.” *EBONY*, published since 1945, appears here as a run of bound years."
        ),
        "alt": (
            "Colour photograph of four black cloth book spines in a row, each lettered EBONY in white at a slightly different height, against a black background."
        ),
        "sources": [MICKEY_SMITH_EVENTS],
        "documentation": "green",
    },
    {
        "n": 145,
        "title": "EBONY #3",
        "artist": "mickey-smith",
        "creator": "Mickey Smith",
        "series": "PRJ-0207",
        "series_name": "Library of Obsolescence",
        "date": {"display": "2008", "status": "established", "earliest": "2008-01-01", "latest": "2008-12-31", "basis": "The token metadata records the photograph as made at Carleton College Gould Library in 2008."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Two spines fill the frame. The left one carries *EBONY* high and large; the right, darker and taller, carries it lower and smaller, its cloth worn along the top. Mickey Smith photographed the volumes in 2008 at the Gould Library of Carleton College in Minnesota. *EBONY #3* completes her *EBONY* triptych in *Library of Obsolescence*, her NFT collection of 2021. Smith issued the triptych as three tokens to be scattered and brought together again; the Museum holds all three."
        ),
        "alt": (
            "Colour photograph of two black cloth book spines against black. The left spine has EBONY lettered large and high; the right spine, worn at the top, has EBONY lettered smaller and lower."
        ),
        "sources": [MICKEY_SMITH_EVENTS],
        "documentation": "green",
    },
    {
        "n": 146,
        "title": "LOOK #1",
        "artist": "mickey-smith",
        "creator": "Mickey Smith",
        "series": "PRJ-0207",
        "series_name": "Library of Obsolescence",
        "date": {"display": "2008", "status": "established", "earliest": "2008-01-01", "latest": "2008-12-31", "basis": "The token metadata records the photograph as made at the Miller Nichols Library, Kansas City, in 2008."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Five bound volumes of *LOOK* stand in a row, the cloth of their spines worn to maroon and tan. Mickey Smith photographed them in 2008 at the Miller Nichols Library in Kansas City, Missouri; she photographs such volumes as libraries withdraw them from their stacks. *LOOK #1* opens the *LOOK* triptych in *Library of Obsolescence*. The magazine appeared from 1937 to 1971, and here its title is lettered in white at a different size and height on each spine, the leftmost cut by the frame to its last two letters."
        ),
        "alt": (
            "Colour photograph of five worn maroon and brown cloth book spines in a row against a black background, each lettered LOOK in white at a different size and height."
        ),
        "sources": [MICKEY_SMITH_EVENTS],
        "documentation": "green",
    },
    {
        "n": 147,
        "title": "LOOK #2",
        "artist": "mickey-smith",
        "creator": "Mickey Smith",
        "series": "PRJ-0207",
        "series_name": "Library of Obsolescence",
        "date": {"display": "2008", "status": "established", "earliest": "2008-01-01", "latest": "2008-12-31", "basis": "The token metadata records the photograph as made at the Miller Nichols Library, Kansas City, in 2008."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Three maroon spines stand close together. Mickey Smith made the photograph in 2008 at the Miller Nichols Library in Kansas City, Missouri, without touching the books or adding light; it is the second image of the *LOOK* triptych in *Library of Obsolescence*, her first NFT collection, from 2021. *LOOK* ran from 1937 to 1971, and its bound volumes now leave library shelves as collections are thinned. Two of these spines carry the title in gold, one in white, and the cloth at their heads has buckled and frayed with use."
        ),
        "alt": (
            "Colour photograph of three worn maroon cloth book spines against black, two lettered LOOK in gold and one lettered LOOK in white."
        ),
        "sources": [MICKEY_SMITH_EVENTS],
        "documentation": "green",
    },
    {
        "n": 148,
        "title": "LOOK #3",
        "artist": "mickey-smith",
        "creator": "Mickey Smith",
        "series": "PRJ-0207",
        "series_name": "Library of Obsolescence",
        "date": {"display": "2008", "status": "established", "earliest": "2008-01-01", "latest": "2008-12-31", "basis": "The token metadata records the photograph as made at the Miller Nichols Library, Kansas City, in 2008."},
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Four maroon volumes of *LOOK*, lettered in white at nearly the same height, line up beside a lighter brown spine at left that shows only the last letters of the title. The cloth is worn at the edges and dented at the tops. Mickey Smith photographed the row in 2008 at the Miller Nichols Library in Kansas City, Missouri. With *LOOK #1* and *LOOK #2* it completes a triptych, which Smith wrote would be scattered and brought together again on the blockchain, as bound volumes move once libraries let them go. The Museum holds all three."
        ),
        "alt": (
            "Colour photograph of four maroon cloth book spines lettered LOOK in white and a lighter brown spine at the left, against a black background."
        ),
        "sources": [MICKEY_SMITH_EVENTS],
        "documentation": "green",
    },
    {
        "n": 149,
        "title": "35",
        "artist": "michael-christopher-brown",
        "creator": "Michael Christopher Brown",
        "series": "PRJ-0259",
        "series_name": "Ondas",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A shirtless young man with his hair in a bun leans into a young woman in a narrow kitchen and kisses her; she closes her eyes and holds a hand to her hair. A louvred window and a wall painted bright blue frame them, and the counter behind is crowded with bottles and jugs. Michael Christopher Brown titled the photograph *35* and captioned it with one word, Party. Another guest's bare shoulder and red hair at the right edge put the camera inside the party."
        ),
        "alt": (
            "Colour photograph of a shirtless young man with his hair in a bun kissing a woman in a small kitchen with a louvred window, a bright blue wall and a counter full of bottles. Another person's shoulder and red hair are at the right edge."
        ),
        "sources": [MCB_ONDAS, OPENSEA_LASONDAS],
        "documentation": "amber",
    },
    {
        "n": 150,
        "title": "12",
        "artist": "michael-christopher-brown",
        "creator": "Michael Christopher Brown",
        "series": "PRJ-0259",
        "series_name": "Ondas",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "At night the sea and sky are the same deep blue. On the horizon a tall sailing ship glows with deck lights, its reflection a faint streak on the water; the rest of the frame is empty. Michael Christopher Brown titled the photograph *12* and captioned it with the place: the Straits of Florida, the stretch of sea between Florida and Cuba. The ship's lights are the only warm colour in the frame."
        ),
        "alt": (
            "Colour photograph of a dark blue night sea and sky with a small brightly lit sailing ship with several masts on the horizon, its lights reflected faintly in the water."
        ),
        "sources": [MCB_ONDAS, OPENSEA_LASONDAS],
        "documentation": "amber",
    },
    {
        "n": 151,
        "title": "19",
        "artist": "michael-christopher-brown",
        "creator": "Michael Christopher Brown",
        "series": "PRJ-0259",
        "series_name": "Ondas",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "At dusk, rough stone walls rise on both sides of a sandy ditch. A nude woman with red hair stands on the rocks at the foot of the right-hand wall, her face turned to the stone; far off, another figure crosses the sand. The walls take up most of the frame and the woman is small against them. Michael Christopher Brown titled the photograph *19* and captioned it El Morro. Above the far wall the sky still holds a band of pale orange."
        ),
        "alt": (
            "Colour photograph at dusk of tall, rough stone fortress walls on either side of a sandy ditch. A small nude woman with red hair stands on the rocks at the base of the right-hand wall, and a distant figure walks on the sand."
        ),
        "sources": [MCB_ONDAS, OPENSEA_LASONDAS],
        "documentation": "amber",
    },
    {
        "n": 152,
        "title": "Bikes of Burden #1. Chicken and Ducks",
        "artist": "hans-kemp",
        "creator": "Hans Kemp",
        "series_name": "Bikes of Burden",
        "date": {"display": "2003 or 2010–2011", "status": "approximate", "earliest": "2003-01-01", "latest": "2011-12-31", "basis": "The token metadata states that the Bikes of Burden photographs were taken in Vietnam in 2003 and in 2010–2011."},
        "medium": "Scanned positive film; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A woman in a conical hat and a red face scarf rides a motorbike through Ho Chi Minh City, the bike hung on both sides with live chickens and white ducks. The camera pans with her, so the grass verge behind her streaks while she stays sharp. Hans Kemp made the *Bikes of Burden* photographs of loads carried by motorbike in Vietnam in 2003 and in 2010 and 2011, and published them in a book of the same name. He chose this picture for its cover."
        ),
        "alt": (
            "Colour photograph of a woman in a conical hat and red scarf riding a motorbike loaded on both sides with dozens of live brown chickens and white ducks, panned so the grass verge behind her is streaked."
        ),
        "sources": [("Hans Kemp", "https://www.hanskemp.com/")],
        "documentation": "green",
    },
    {
        "n": 153,
        "title": "Amazon Facades #31",
        "artist": "luiz-braga",
        "creator": "Luiz Braga",
        "series_name": "Amazon Facades",
        "date": NOT_ESTABLISHED,
        "medium": "Digital photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A two-storey wooden house painted lime green stands between weathered neighbours, its balcony arches and posts picked out in orange-red. Laundry hangs in the upper rooms and satellite dishes sit on the roof. Below, a silver car is parked behind a railing of crossed bars. Luiz Braga, born in Belém in 1956 and trained as an architect, has photographed the city and the Amazon riverside since the 1970s, taking his colour from painted houses and boats. He photographs this house straight on from the street, so its painted front fills the centre of the frame."
        ),
        "alt": (
            "Colour photograph of a two-storey wooden house painted lime green with orange-red trim and arched balcony openings, between older weathered wooden houses. Satellite dishes are on the roof and a silver car is parked underneath behind a patterned railing."
        ),
        "sources": [BRAGA_LEME],
        "documentation": "amber",
    },
    {
        "n": 154,
        "title": "Amazon Facades #23",
        "artist": "luiz-braga",
        "creator": "Luiz Braga",
        "series_name": "Amazon Facades",
        "date": NOT_ESTABLISHED,
        "medium": "Digital photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A small wooden porch is painted terracotta, with two green doors outlined in white and red and a balustrade of cut white boards tipped in orange. Wooden benches face each other on the boards of the porch, and even daylight falls across it. Luiz Braga, a photographer from Belém, takes his colour from the painted houses and boats of the Amazon riverside. Above the scalloped tile eave, two satellite dishes tilt to the sky."
        ),
        "alt": (
            "Colour photograph of a small wooden porch painted terracotta with green panelled doors, a white and orange cut-board balustrade, a scalloped tiled eave and wooden benches on either side. Satellite dishes rise above the roof."
        ),
        "sources": [BRAGA_LEME],
        "documentation": "amber",
    },
    {
        "n": 155,
        "title": "Southern Horror #139",
        "artist": "kris-graves",
        "creator": "Kris Graves",
        "series": "PRJ-0211",
        "series_name": "A Southern Horror",
        "date": {"display": "2020", "status": "established", "earliest": "2020-01-01", "latest": "2020-12-31", "basis": "F-Stop Magazine dates A Southern Horror, part of Privileged Mediocrity, to 2020."},
        "medium": "Black-and-white photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Grey sheeting covers tall upright forms and low stone plinths in a paved plaza outside the Retirement Systems of Alabama on Dexter Avenue in Montgomery. A worker in a hard hat and reflective vest walks among the covered shapes, and lettering cut into the wall behind is half hidden. Kris Graves made the photograph in 2020 on a journey of some 4,000 miles across eight southern states with Marshall Scheuttle. National Geographic had commissioned him to photograph the memorials and monuments of the antebellum South."
        ),
        "alt": (
            "Black-and-white photograph of tall upright shapes and low stone plinths wrapped in grey sheeting in a paved plaza. A worker in a hard hat and reflective vest walks among them, and an inscribed stone wall and trees are behind."
        ),
        "sources": [GRAVES_FSTOP, GRAVES_NATGEO],
        "documentation": "green",
    },
    {
        "n": 156,
        "title": "Southern Horror #94",
        "artist": "kris-graves",
        "creator": "Kris Graves",
        "series": "PRJ-0211",
        "series_name": "A Southern Horror",
        "date": {"display": "2020", "status": "established", "earliest": "2020-01-01", "latest": "2020-12-31", "basis": "F-Stop Magazine dates A Southern Horror, part of Privileged Mediocrity, to 2020."},
        "medium": "Black-and-white photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A small white obelisk numbered 13 stands on a mown lawn in front of a rounded shrub, a saltire emblem carved below the number. It is one of twenty-five concrete markers that the Jefferson County Camp of the United Confederate Veterans placed in 1910 at the sites of Civil War skirmishes and battles; this one stands in Summit Point, West Virginia. Graves photographs it head on, in black and white, small at the centre of a quiet frame. In *A Southern Horror* he records Confederate memorials across the South, most of them still in place."
        ),
        "alt": (
            "Black-and-white photograph of a small white concrete obelisk marked 13 with a carved X-shaped emblem, standing on a lawn in front of a large rounded bush with trees behind."
        ),
        "sources": [GRAVES_FSTOP],
        "documentation": "green",
    },
    {
        "n": 157,
        "title": "Southern Horror #78",
        "artist": "kris-graves",
        "creator": "Kris Graves",
        "series": "PRJ-0211",
        "series_name": "A Southern Horror",
        "date": {"display": "2020", "status": "established", "earliest": "2020-01-01", "latest": "2020-12-31", "basis": "F-Stop Magazine dates A Southern Horror, part of Privileged Mediocrity, to 2020; the monument was dedicated in August 2020."},
        "medium": "Black-and-white photograph; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "Five bronze women in long skirts and brimmed hats walk together carrying banners, the trees of a park behind them. The figures form the Tennessee Woman Suffrage Monument in Centennial Park, dedicated in August 2020. Kris Graves photographed it that year, on the drive through eight southern states that produced *A Southern Horror*. Among the Confederate markers and statues of the series, this new monument honours the campaign for women's right to vote."
        ),
        "alt": (
            "Black-and-white photograph of a bronze sculpture of five women in early twentieth-century dress and hats walking together and carrying banners, with trees behind."
        ),
        "sources": [GRAVES_FSTOP],
        "documentation": "green",
    },
    {
        "n": 158,
        "title": "Portrait Studio #28",
        "artist": "daniel-gordon",
        "creator": "Daniel Gordon",
        "series_name": "Portrait Studio",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph of a constructed paper sculpture; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A figure lies across a red wooden floor, its face built from cut-out photographs: one eye rimmed in red, another lower down, glossy lips, and long black hair that frays into loose wisps. An older hand, cut from another picture, rests on the chest. A band of rainbow colour runs along the top of the frame. Daniel Gordon builds temporary sculptures from printed images found online and photographs them. *Portrait Studio*, released by Assembly in September 2021, gathers portraits from more than a decade of this work."
        ),
        "alt": (
            "Colour photograph of a reclining paper-collage figure on a red wooden floor, with a face assembled from cut-out photographic eyes and lips, long black hair and a wrinkled hand on the chest. A rainbow gradient crosses the top."
        ),
        "sources": [GORDON_VERSE, GORDON_WIKI],
        "documentation": "amber",
    },
    {
        "n": 159,
        "title": "Portrait Studio #1",
        "artist": "daniel-gordon",
        "creator": "Daniel Gordon",
        "series_name": "Portrait Studio",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph of a constructed paper sculpture; digital image (JPEG); ERC-1155 token on OpenSea's shared contract, Ethereum",
        "label": (
            "A face made of paper fragments looks straight out against a red ground. The two eyes come from different photographs, one blue under orange shadow, one green with heavy lashes; the nose, lips and ear come from others again, set into planes of yellow and green. Blue-grey strands of printed hair frame the head. Daniel Gordon builds these heads as sculptures from images found through online searches and photographs them in the studio. The seams and torn edges stay visible, and the portrait shows how it was made."
        ),
        "alt": (
            "Colour photograph of a frontal face built from torn paper photographs against a red background: two mismatched eyes, a separate nose, pink lips and an ear, set in yellow and green fragments and framed by blue-grey hair."
        ),
        "sources": [GORDON_VERSE, GORDON_WIKI],
        "documentation": "amber",
    },
]

# Condition notes from looking at each retained original in full.  Born-digital files and scans of prints differ:
# damage visible in a scan belongs to the photographed print and is part of the work as issued.
CONDITION_NOTES = {
    "born_digital": "Looked at as a whole and in detail: no visible file damage, banding or compression artefacts.",
    "scan_of_print": "Looked at as a whole and in detail: the file shows no damage of its own. The creases, stains, losses and trimming visible in the image belong to the photographed print and are part of the work as issued.",
}
SCAN_OF_PRINT = set(range(111, 136))


# Tombstone data, following the language review of PR #100. Facts on the artists come from their studies in
# records/accessions/6529NM.2026.007/public/artists/; where a study gives no date or place, none is printed.
ARTIST_SLUGS = {
    "samedixs": "yener-torun",
}
ARTIST_NOTES = {
    "matthew-porter": "born State College, Pennsylvania, 1975",
    "samedixs": "born Turhal, Turkey, 1982",
    "ben-zank": "born the Bronx, New York, 1991",
    "alejandro-cartagena": "born Santo Domingo, 1977",
    "poulomi-basu": "Indian, born Calcutta, 1983",
    "grayson-lauffenburger": "from California",
    "michelle-viljoen": "born South Africa, 1989",
    "claudia-pawlak": "Canadian",
    "mickey-smith": "born Duluth, Minnesota, 1972",
    "michael-christopher-brown": None,
    "hans-kemp": "Dutch, born 1962",
    "luiz-braga": "born Belém, 1956",
    "kris-graves": "born New York, 1982",
    "daniel-gordon": "born Boston, 1980",
}
FROM_LINES = {
    108: "From *The Heights*",
    109: "From *Color Block Party*",
    110: "From *Urban Anomalies*",
    **{n: "From *The Alejandro Cartagena Archive*" for n in range(111, 136)},
    136: "From *Centralia*",
    137: "From *SK876*",
    138: "From the series *From The Other Side*",
    139: "From the series *From The Other Side*",
    **{n: "From *Serce Matki* (*Mother's Heart*)" for n in (140, 141, 142)},
    **{n: "From the *EBONY* triptych, *Library of Obsolescence*" for n in (143, 144, 145)},
    **{n: "From the *LOOK* triptych, *Library of Obsolescence*" for n in (146, 147, 148)},
    **{n: "From *Ondas*" for n in (149, 150, 151)},
    152: "From *Bikes of Burden*",
    153: "From *Amazon Facades*",
    154: "From *Amazon Facades*",
    **{n: "From *A Southern Horror*" for n in (155, 156, 157)},
    158: "From *Portrait Studio*",
    159: "From *Portrait Studio*",
}
# The photograph as made, before the digital file; only what a source or the picture establishes.
PROCESS = {
    **{n: "Colour photograph" for n in (108, 109, 110, 136, 138, 139, 140, 141, 142, 149, 150, 151)},
    **{n: "Gelatin silver print, found and digitized" for n in range(111, 136)},
    137: "Black-and-white film photograph, digitized with the film's black edge",
    **{n: "Colour photograph, made without added light" for n in range(143, 149)},
    152: "Colour positive film, scanned",
    153: "Colour photograph, digital capture",
    154: "Colour photograph, digital capture",
    **{n: "Black-and-white photograph" for n in (155, 156, 157)},
    158: "Colour photograph of a paper sculpture built from images found online",
    159: "Colour photograph of a paper sculpture built from images found online",
}
TITLE_LINES = {
    110: "*Urban Anomalies #68* (*Growth Plan*), 2021",
}
INSCRIPTIONS = {
    128: "Inscribed in ink on the upper margin: 1-14-37",
}
STUDY_SOURCES = {
    "samedixs": [
        ("Yener Torun, About", "https://www.yenertorun.com/about"),
        ("OpenSea, COMMUNICATION BREAKDOWN, Color Block Party, 6 October 2021 (Internet Archive)", "https://web.archive.org/web/20211006104733/https://opensea.io/assets/0x495f947276749ce646f68ac8c248420045cb7b5e/108114342104392653736314500859474189257367411327069604905681252831391247237121/"),
    ],
}
