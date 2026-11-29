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
    "basis": "Cartagena presents the archive as 20th Century Photographs; the token describes a found print from Mexico.",
}


def cartagena(n, title, category_text, label, alt, date=None):
    return {
        "n": n,
        "title": title,
        "artist": "alejandro-cartagena",
        "creator": "Alejandro Cartagena",
        "series": "PRJ-0205",
        "series_name": "20th Century Photographs from The Alejandro Cartagena Archive",
        "date": date or TWENTIETH_CENTURY,
        "medium": "Found gelatin silver print, digitized; PNG file associated with an ERC-1155 token",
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A Mercury Cougar hangs in the evening sky above a Los Angeles street, level with the streetlights and the wires strung from a wooden pole. Low sun warms the houses and palms at left, and below the car a yellow sign warns of a stop ahead. Matthew Porter makes the pictures in The Heights by suspending model cars on strings in the studio and photographing hilly streets at sunset as backdrops. The car is caught at the top of its arc, and the quiet street gives no sign of where it will land. Aperture published The Heights as a book in 2019."
        ),
        "alt": (
            "Colour photograph of a dark red 1960s Mercury Cougar floating in a pale evening sky above a sloping residential street. A wooden utility pole with two streetlights and many wires stands at centre right, with a yellow stop-ahead sign below it. Palm trees and houses lit orange by the low sun line the street."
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
        "creator": "samedixs.eth",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "The top of a brick building fills the lower half of a square frame against a flat blue sky. Its upper storey is clad in diagonal stripes of orange, blue, red, yellow, white and navy, and the six square windows below are framed in white, red, blue and orange. A white utility pole rises through the middle of the facade, and its wires cut away toward the top edge. The title sets that thin tangle of lines against a wall painted to be read from far off. The photograph was minted on the OpenSea Shared Storefront by the account samedixs.eth."
        ),
        "alt": (
            "Square colour photograph of the top of a red brick building against a bright blue sky. The upper storey is painted with bold diagonal stripes in orange, blue, red, yellow and white. Six square windows below have coloured frames. A white utility pole stands in front of the building, its wires running up out of the frame."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A figure in a tweed jacket stands in a sidewalk tree pit, wrapped in the broad leaves of a plant topped with red flowers. A strip of forehead shows between the leaves, and a red sock shows above one shoe. A tan brick wall with two windows runs flat behind. The token titles the picture Growth Plan, 2021, and adds one line in which the artist keeps the plan to himself. Ben Zank stages bodies in ordinary streets and rooms so that a person and a place trade roles. Urban Anomalies gathers about a decade of these photographs, the earliest from 2013."
        ),
        "alt": (
            "Colour photograph of a person in a tweed jacket standing in a small square of earth on a city sidewalk, almost hidden inside a large green plant with red flowers. Part of the forehead shows between the leaves. Behind is a tan brick wall with two windows."
        ),
        "sources": [
            ("Feature Shoot, A Decade of Surrealist Photos Released As NFTs, 18 April 2022", "https://featureshoot.com/?p=148098"),
            ("Creative Boom, Ben Zank", "https://www.creativeboom.com/work/photographer-ben-zank-question-norms-through-hyper-staged-compositions-and-performance-art/"),
        ],
        "documentation": "green",
    },
    cartagena(
        111, "Siblings #14", "found photos of siblings in Mexico",
        "Two girls in long white robes and veils stand side by side before a stone wall, hands folded in front of them. The younger looks straight at the camera; her taller sister turns her eyes down. A pale vertical band crosses the right side of the print and cuts the wall in two. Alejandro Cartagena found this gelatin silver print in Mexico City, where he gathers discarded photographs at open-air flea markets and street markets. He sorts the archive into kinds of picture and numbers each one; this belongs to his Siblings.",
        "Black-and-white photograph with a deckled border of two young girls in long white robes and white veils standing close together in front of a stone building. A pale vertical streak runs down the right side of the image.",
    ),
    cartagena(
        112, "Group of friends #79", "found portraits of groups of friends in Mexico",
        "Four young women sit together in the shade of a stone arcade, with flowers massed beside them. One wears a beaded cap and an embroidered blouse, another a pale shawl, a third a flat cap and a heavy knitted jacket; the fourth, in a ribbon headband, turns away. Their clothes mix costume with everyday dress. Cartagena collects photographs like this one at flea markets and street markets in Mexico City, digitizes each print and releases it as a single token. Groups of friends are one of the archive's recurring subjects.",
        "Faded black-and-white photograph of four young women seated close together under a stone arcade, one in a beaded cap, one in a white shawl, one in a flat cap and sweater, and one in a ribbon headband. Flowers stand at the left.",
    ),
    cartagena(
        113, "Group of friends #61", "found portraits of groups of friends in Mexico",
        "A man in a fedora and a double-breasted suit stands between two women in long dark coats with fur collars and cuffs. They pose on a wide paved square crossed by tram rails; behind them rise lamp standards and the columned front of a neoclassical building. All three face the camera squarely, dressed for an outing in the city. Cartagena's practice in photography began in an archive, and he treats found prints like this one as links between present-day Mexico and its past. He found the photograph in a Mexico City market.",
        "Sepia photograph of a man in a hat and suit standing between two women in long dark coats with fur collars on a paved city square. A neoclassical building with columns and ornate street lamps is behind them.",
    ),
    cartagena(
        114, "Group of friends #59", "found portraits of groups of friends in Mexico",
        "Two women stand before the carved stone doorway of a church. The woman at left smiles and holds a baby wrapped in a white knitted hood and coat. The woman at right, her hair raised in a tall beehive, wears a striped cardigan over a sweater patterned with running horses and holds a handbag at her waist. Passers-by cross the plaza behind them. Cartagena found the print in a Mexico City market and released it, digitized, as a single token in his archive of found photographs.",
        "Black-and-white photograph of two women standing in front of a carved church doorway. The woman on the left holds a baby in a white knitted hood; the woman on the right has a tall beehive hairstyle, a striped cardigan and a handbag.",
    ),
    cartagena(
        115, "Group of friends #58", "found portraits of groups of friends in Mexico",
        "Adults and children crowd around a table, the older women at the back, a row of small boys in front, one girl with a bandage over her eye. A woven image of the Last Supper hangs on the wall behind them, and tall gladioli rise at the right. Some faces turn to the camera, others to each other. The print has yellowed and its corners are worn. In this archive Cartagena sorts found photographs into kinds of picture, from studio portraits to gatherings like this one.",
        "Yellowed photograph of a large group of adults and children gathered close together at a table. A tapestry of the Last Supper hangs on the wall behind them, and tall flowers stand at the right.",
    ),
    cartagena(
        116, "Group of friends #52", "found portraits of groups of friends in Mexico",
        "A young man and two women lean on a parapet high above a town, its flat roofs and low hills spread out behind them. The wind lifts a scarf from the shoulders of the woman in the middle; the woman at right wears a dress printed with large pale leaves. All three smile into strong sun. The print has a deckled edge. Cartagena describes his archive as a way of tying the social and political realities of present-day Mexico to their historical origins.",
        "Black-and-white photograph with a deckled edge of a smiling young man and two women leaning on a rooftop railing, with low buildings and hills behind them. The middle woman's scarf blows in the wind.",
    ),
    cartagena(
        117, "Portraits of Women #81", "found portraits of 20th century women in Mexico",
        "A middle-aged woman with dark, waved hair looks out from a soft, mottled studio background. The focus holds on her face and falls away at the shoulders of her dark dress, where a brooch catches the light. The print is cracked at the corners and trimmed unevenly along the top. The token describes the series as found portraits of twentieth-century women in Mexico. Cartagena digitizes each print whole, with its cracks and stains.",
        "Sepia studio portrait of a middle-aged woman with dark wavy hair and a dark dress with a brooch, against a blurred mottled background. The print is creased at the corners and cut unevenly at the top.",
    ),
    cartagena(
        118, "Portraits of Women #75", "found portraits of 20th century women in Mexico",
        "A woman with bobbed dark hair and small drop earrings faces the camera squarely. Her dark blouse carries a bold pattern of pale chevrons that fan out from the neckline. The lighting is even and frontal, close to that of an identity photograph, and her expression gives little away. Cartagena found the print in Mexico City, where he searches open-air markets for discarded photographs. In his archive it joins the portraits of women.",
        "Black-and-white head-and-shoulders portrait of a woman with short dark hair and earrings, facing the camera, wearing a dark blouse with a large pale zigzag pattern around the neckline.",
    ),
    cartagena(
        119, "Portraits of Women #68", "found portraits of 20th century women in Mexico",
        "A woman in a dark dress and a long pearl necklace sits in a high-backed wicker chair whose scrolls spread behind her like a fan. One arm rests on the chair, the other in her lap. A painted landscape backdrop and a bare floor complete the studio. The photograph is mounted on a card cut with an ornamental crest along its top edge. Cartagena digitized the print with its mount and released it as a single token in his archive of found photographs from Mexico.",
        "Black-and-white full-length studio portrait of a woman in a dark dress and pearl necklace seated in an ornate wicker chair, mounted on a grey card with a decorative cut-out crest at the top.",
    ),
    cartagena(
        120, "Portraits of Women #56", "found portraits of 20th century women in Mexico",
        "A young woman with long dark hair swept back from her face smiles and looks off to the right. A small pendant hangs at the neckline of her dark V-neck dress. The studio has given her an even grey background and soft light that models the face. Cartagena found the print in a Mexico City market. His archive keeps commissioned portraits like this one after they have been thrown away, and returns them to view one at a time.",
        "Black-and-white studio portrait of a smiling young woman with long dark hair swept back, wearing a dark V-neck dress and a pendant necklace, looking to the right against a grey background.",
    ),
    cartagena(
        121, "Portraits of Men #61", "found portraits of men in Mexico",
        "A man in a dark fedora and overcoat looks past the camera, his face lit hard from one side. Below the collar the image fades into the cream of the paper, a vignette printed into the photograph. The print is trimmed at a slight angle. This portrait belongs to the found portraits of men in Cartagena's archive. He collects such prints at flea markets and street markets in Mexico City and keeps them as he finds them.",
        "Sepia head-and-shoulders portrait of a man in a dark fedora, overcoat and tie, looking to the side, his face strongly lit from the left. The image fades out into the cream paper at the bottom.",
    ),
    cartagena(
        122, "Portraits of Men #60", "found portraits of men in Mexico",
        "A boy in a double-breasted suit and a patterned bow tie sits for a studio portrait, hands in his lap. A painted backdrop with a Greek key border stands behind him. The print is set in an embossed card mount with a wave pattern; pink stains spread across its lower corners, and a crack runs through the upper right. Cartagena placed the boy, dressed in a man's suit, among his portraits of men. He found the print in a Mexico City market.",
        "Sepia studio portrait of a boy in a double-breasted suit and bow tie, set in a cream embossed card mount with pink stains at the lower corners.",
    ),
    cartagena(
        123, "Group of friends #42", "found portraits of groups of friends in Mexico",
        "Ten men and boys pose on a broad stretch of sand and stones, five boys crouching in front and five men standing behind, two of them in wide-brimmed hats. A line of trees closes the horizon. The group is small in the frame, and most of the print is given to the open ground around them. The print is creased and cracked. Cartagena found it in Mexico City and released it as a single token in his archive of twentieth-century photographs.",
        "Faded black-and-white photograph of five men standing and five boys crouching on a wide expanse of sand and stones, small in the frame, with a line of trees on the horizon.",
    ),
    cartagena(
        124, "Group of friends #39", "found portraits of groups of friends in Mexico",
        "Young men in uniforms and paper caps stand behind four young women seated at a table covered with a cloth. One man raises a cigarette to his mouth; another grins. Calendars for the insurer Protección Mutua hang on the wall, one showing a woman on a swing. The room is plain and the flash is strong. Cartagena collects photographs like this one at street markets in Mexico City and treats them as records of ordinary life in the twentieth century.",
        "Black-and-white photograph of five young men in uniforms and caps standing behind four young women seated at a table with a white cloth. Calendars advertising Protección Mutua hang on the wall behind them.",
    ),
    cartagena(
        125, "Group of friends #30", "found portraits of groups of friends in Mexico",
        "Two men climb a steep ridge high above ranges of mountains that fade into haze. One stands upright on the slope; the other crouches lower down beside a dark outcrop. Patches of snow streak the rock, and the farthest peaks almost dissolve into the sky. The photograph records an outing among friends and holds its own as a landscape. Cartagena found the print in Mexico City and gave it a place among his groups of friends.",
        "Black-and-white photograph of two men on a steep rocky mountain ridge with patches of snow, seen partly in silhouette, with hazy ranges of mountains stretching into the distance.",
    ),
    cartagena(
        126, "Group of friends #26", "found portraits of groups of friends in Mexico",
        "A roomful of men in suits sit on a sofa and chairs around a glass table set with flowers and glasses; a ceramic panther lies on the shelf beneath. Several are laughing, and some hold papers. Wallpaper patterned with blossoming branches covers the wall behind a gilt mantel clock. A crack runs down the print at left. Cartagena's archive gathers photographs of ordinary gatherings like this one, found at flea markets and street markets in Mexico City.",
        "Black-and-white photograph of a group of men in suits seated and standing around a glass coffee table with flowers in a living room with branch-patterned wallpaper. A ceramic panther lies under the table.",
    ),
    cartagena(
        127, "Group of friends #24", "found portraits of groups of friends in Mexico",
        "Four men share a small table crowded with bottles and food wrapped in paper, under potted plants in a courtyard. The man at left, in a white shirt, smiles at the camera with a bottle in his hand; beside him sits a man in a suit and tie, and at right two older men in hats. The print has faded to a warm sepia, and its white border is deckled. Cartagena keeps faded prints like this one as he finds them; the archive, he writes, is central to his relationship with photography.",
        "Faded sepia photograph with a deckled white border of four men around a small table of bottles and food among potted plants. One man in a white shirt smiles at the camera.",
    ),
    cartagena(
        128, "Group of friends #22", "found portraits of groups of friends in Mexico",
        "A small group of friends has climbed onto a boulder above a waterfall, the water blurred white as it pours past the rock. The figures sit and stand among trees near the top of the frame, tiny against the stone. The print has a cool blue-green tone, and the date 1-14-37 is written in ink along its upper margin. Cartagena found the photograph in Mexico City and released it as part of his archive of twentieth-century photographs.",
        "Blue-toned photograph of a small group of people sitting and standing on top of a large rock beside a waterfall, surrounded by trees. A handwritten date, 1-14-37, is inked on the top margin.",
        date={"display": "1937 (inscribed 1-14-37)", "status": "approximate", "earliest": "1937-01-01", "latest": "1937-12-31", "basis": "The print is inscribed 1-14-37 in ink on its upper margin; the inscription is read from the retained original."},
    ),
    cartagena(
        129, "Portraits of Men #34", "found portraits of men in Mexico",
        "A young man with short dark hair looks directly at the camera in an oval head-and-shoulders portrait. He wears a dark jacket, a striped shirt and a patterned tie. The print is cut to the oval, and the fine, regular texture of its paper shows across his face. A few dark spots mark the forehead and the top of the oval. Cartagena found the portrait in Mexico City; it belongs to his series of found portraits of men.",
        "Oval black-and-white portrait of a young man with short dark hair, a dark jacket, striped shirt and patterned tie, looking straight at the camera. The paper has a fine dotted texture.",
    ),
    cartagena(
        130, "Babies #9", "found photos of babies in Mexico",
        "A baby with dark curls laughs, mouth open, eyes turned to something at the left of the camera. The studio has vignetted the image so that the head and shoulders float on cream paper. Fine scratches cross the print. Babies is one of the categories in Cartagena's archive of found photographs; the token describes them as found photos of babies in Mexico.",
        "Sepia vignetted studio portrait of a laughing baby with dark curly hair, looking to the left, fading into a large area of cream paper.",
    ),
    cartagena(
        131, "Landscapes #5", "found photos of landscapes in Mexico",
        "Steep cliffs close a mountain valley under a clouded sky, the slopes below dark with scrub. The foreground is out of focus. The print is small, and its edges are torn away at the corners. Cartagena found it in Mexico City. Among the portraits and group pictures of his archive, the landscapes record places someone travelled to and photographed; the token describes them as found photos of landscapes in Mexico.",
        "Black-and-white photograph of a mountain valley with steep rocky cliffs under a cloudy sky, printed small on paper with torn, ragged corners.",
    ),
    cartagena(
        132, "Religion #3", "found photos depicting religious rituals from Mexico",
        "A girl in a white dress and veil, with flowers in her hair, kneels at a prie-dieu, hands joined in prayer, beside a long candle tied with a ribbon. The painted backdrop shows Christ holding a chalice and offering her the host, so that the studio stages her First Communion as a meeting with him. Water stains mark the backdrop at right. Cartagena gathers photographs of religious rituals in Mexico under the title Religion.",
        "Sepia studio photograph of a girl in a white dress, veil and flower crown kneeling at a prayer stool with her hands joined. A painted backdrop behind her shows Christ holding a chalice and offering her the communion wafer.",
    ),
    cartagena(
        133, "Portraits of Women #23", "found portraits of 20th century women in Mexico",
        "A young woman with long dark curls parted at the centre looks out with a steady, unsmiling gaze. Light falls evenly across her face; a high-necked blouse with small embroidered dots rises to her chin. A small tear breaks the right edge of the print. Cartagena found the portrait in a Mexico City market and placed it among his found portraits of twentieth-century women.",
        "Black-and-white portrait of a young woman with long dark curly hair parted in the middle and a high-necked dotted blouse, looking straight at the camera. A small tear marks the right edge.",
    ),
    cartagena(
        134, "Portraits of Women #44", "found portraits of 20th century women in Mexico",
        "A woman with elaborately pinned curls, pearl earrings and a thick knotted necklace looks straight out from a studio portrait. Her striped blouse is cut in bold diagonals. Damage has spread across the right half of the print: the emulsion has flaked and stained into patches of rust and white from the shoulder to the top edge. Cartagena keeps such damage in his digitizations, and here it splits the sitter's image down the middle.",
        "Black-and-white portrait of a woman with pinned-up curls, pearl earrings, a knotted necklace and a striped blouse. The right side of the print is badly damaged, with flaking, rust-coloured stains and white losses.",
    ),
    cartagena(
        135, "Portraits of Women #17", "found portraits of 20th century women in Mexico",
        "A young woman wears a dark shawl drawn over her head and closed under the chin, so that only her face and a little hair show. The studio has vignetted the portrait into a soft sepia oval on a large cream card. She looks directly at the camera. Cartagena collects such prints at markets in Mexico City; this one belongs to his found portraits of twentieth-century women.",
        "Sepia vignetted portrait of a young woman wearing a dark shawl over her head, looking at the camera, set in the middle of a large cream card.",
    ),
    {
        "n": 136,
        "title": "Centralia #7",
        "artist": "poulomi-basu",
        "creator": "Poulomi Basu",
        "series_name": "Centralia",
        "date": {"display": "2010–2020", "status": "approximate", "earliest": "2010-01-01", "latest": "2020-12-31", "basis": "Photoworks dates the Centralia project 2010–2020; the token gives no date for this photograph."},
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A ridge of broken earth and rock rises into a sky thick with brown haze. Smoke drifts from its slopes, and a dirt road curves through the cut ground below. Poulomi Basu made Centralia in India between 2010 and 2020. The series follows a hidden war between a guerrilla army, an Indigenous people and the Indian state, and it moves between documentary and staged fiction. Here the subject is the ground itself, stripped and smoking. Dewi Lewis Publishing issued Centralia as a book in 2020, and Assembly released it as NFTs in January 2022."
        ),
        "alt": (
            "Colour photograph of a barren ridge of broken grey and brown earth with smoke rising from its slopes under a hazy brown sky. A dirt road winds through the excavated landscape below."
        ),
        "sources": [
            ("Photoworks, Centralia 2010–2020", "https://photoworks.org.uk/loc/centralia-2010-2020"),
            ("Dewi Lewis Publishing, Centralia", "https://www.dewilewis.com/products/centralia"),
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
        "medium": "Black-and-white photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A boy holds a skateboard behind his head with both hands, its wheels sticking out on either side like the ends of a yoke. He looks straight into the lens. The deck graphic reads Jamaica, and his T-shirt carries a champions' print for an Eastern Division. The square black-and-white photograph sets him against a white ground inside a thick black border. SK876 is Grayson Lauffenburger's series of skateboarding photographs, and this is the second of its tokens."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Late sun throws leaf shadows across a pair of carved wooden doors. A notice behind the glass gives the hours of a civil court and its small claims sitting. In the left panel a carved figure swings a pick; at the centre, behind the glass, two hands grip the brass bars of the door from inside. The hands are all that is shown of the person. Michelle Viljoen photographs people through windows and glass doors, and From The Other Side gathers five years of such pictures from Cape Town, New York City, London and Japan."
        ),
        "alt": (
            "Colour photograph of red-brown carved wooden doors with glass panels in dappled sunlight. A court notice is taped inside the glass, a carved figure with a pick decorates the left panel, and two hands hold the brass door bars from inside."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "An older man in a plaid shirt sits with his back to the street, reading papers at a café window. The glass carries reflections of parked cars and part of the shop's lettering, and a takeaway cup stands on the ledge outside. The photographer stands on the street side, and the window stays between viewer and sitter. Michelle Viljoen released From The Other Side as thirty photographs drawn from five years of work in Cape Town, New York City, London and Japan."
        ),
        "alt": (
            "Dark colour photograph taken through a café window of a grey-haired man in a plaid shirt seen from behind, reading papers at a counter. Reflections of cars and window lettering cross the glass, and a paper coffee cup sits on the ledge outside."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A Polish workplace identity card issued in Ostróda in January 1990 lies open on green and cream ceramic tiles, its photograph showing a young woman with permed hair. Beside it is a handwritten English exercise in which very happy is turned into negatives and questions. Claudia Pawlak made Serce Matki (Mother's Heart) in 2019 from the letters and documents of her mother's life in Poland, and from portraits of the women of the family. The title comes from a Polish children's rhyme that puts a mother's heart above roses and pansies."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A photo-lab envelope lies on a brown carpet. Tucked into it is a wedding card printed MŁODEJ PARZE, to the young couple, showing a bride and groom about to kiss; laid over the couple is an instant photograph of a woman posing in a polka-dot swimsuit beside a potted palm. Pawlak built Serce Matki from her mother's archive of letters, photographs and documents from Poland, looking for her mother's life outside motherhood. Here a wedding card and a snapshot of a young woman at ease share one envelope."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A woman sits against a stone wall in low sun, eyes closed, in a metallic rose-gold jacket and a flowered scarf. The shadow of a hand falls across her forehead and eyes. Dry grass fills the slope behind her. Serce Matki includes portraits of Claudia Pawlak, her mother and her sister, made in 2019, and follows a mother and a daughter as they move from dependence to separate lives. The hand's shadow rests on the sitter's face without touching it."
        ),
        "alt": (
            "Square colour photograph of a woman with shoulder-length brown hair sitting against a stone wall in sunlight, eyes closed, wearing a shiny rose-gold jacket and a floral scarf. The shadow of a hand falls across her eyes. Dry grass is behind her."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Two bound volumes of EBONY stand on a library shelf against black, their cloth spines lettered in white. The nearer spine is sharp; the one behind falls out of focus. Mickey Smith photographed them in 2008 at the Gould Library of Carleton College in Northfield, Minnesota, untouched and lit as she found them. For nearly two decades she has photographed bound periodicals in public libraries as the volumes are withdrawn. EBONY #1 is the first of three images that form the EBONY triptych in Library of Obsolescence, her NFT collection of 2021."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Four volumes of EBONY stand side by side, their black cloth spines lettered in white at slightly different heights, a record of separate bindings. Mickey Smith made the photograph in 2008 at Carleton College's Gould Library in Northfield, Minnesota. She photographs the stacks as the last reader left them, with no added light, and treats the spines of withdrawn periodicals as markers of their moment. EBONY, published since 1945, appears here as a run of bound years. EBONY #2 is the second image of the EBONY triptych in her Library of Obsolescence."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Two spines fill the frame. The left one carries EBONY high and large; the right, darker and taller, carries it lower and smaller, its cloth worn along the top. The two lettering styles sit side by side on one shelf. Smith photographed the volumes in 2008 at the Gould Library of Carleton College in Minnesota. EBONY #3 completes her EBONY triptych in Library of Obsolescence, the NFT collection she released in October 2021, where each image was issued as its own token."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Five bound volumes of LOOK stand in a row, the cloth of their spines worn to maroon and tan. The title is lettered in white at a different size and height on each, and the leftmost volume is cut by the frame to its last two letters. Mickey Smith photographed them in 2008 at the Miller Nichols Library in Kansas City, Missouri. LOOK appeared from 1937 to 1971. Smith photographs such volumes as libraries withdraw them from their stacks. LOOK #1 opens the LOOK triptych of her Library of Obsolescence."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Three maroon spines stand close together. Two carry LOOK in gold, one in white, and the cloth at their heads has buckled and frayed with use. Smith made the photograph in 2008 at the Miller Nichols Library in Kansas City, Missouri, without touching the books or adding light. LOOK ran from 1937 to 1971, and its bound volumes now leave library shelves as collections are thinned. The image is the second of the LOOK triptych in Library of Obsolescence, Smith's first NFT collection, released in October 2021."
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
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Four maroon volumes of LOOK, lettered in white at nearly the same height, line up beside a lighter brown spine at left that shows only the last letters of the title. The cloth is worn at the edges and dented at the tops. Mickey Smith photographed the row in 2008 at the Miller Nichols Library in Kansas City, Missouri. With LOOK #1 and LOOK #2 it completes a triptych. Smith released each image as a separate token so that the set would travel apart on the blockchain, as the volumes themselves do when libraries let them go."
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
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A shirtless young man with his hair in a bun leans into a young woman in a narrow kitchen and kisses her; she closes her eyes and holds a hand to her hair. A louvred window, a wall painted bright blue and a counter crowded with bottles and jugs surround them; another guest's bare shoulder and red hair fill the right edge. The token titles the photograph 35 and describes it in one word, Party. Michael Christopher Brown works close to his subjects, and here the camera stands among the guests at arm's length from the couple."
        ),
        "alt": (
            "Colour photograph of a shirtless young man with his hair in a bun kissing a woman in a small kitchen with a louvred window, a bright blue wall and a counter full of bottles. Another person's shoulder and red hair are at the right edge."
        ),
        "sources": [],
        "documentation": "amber",
    },
    {
        "n": 150,
        "title": "12",
        "artist": "michael-christopher-brown",
        "creator": "Michael Christopher Brown",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Night has turned sea and sky the same deep blue. On the horizon a tall sailing ship glows with deck lights, its reflection a faint streak on the water. Most of the frame is empty, and the ship is the only fixed point in it. The token titles the photograph 12 and names the place: the Straits of Florida, the stretch of sea between Florida and Cuba. Michael Christopher Brown released it on the OpenSea Shared Storefront with two other numbered photographs, 35 and 19."
        ),
        "alt": (
            "Colour photograph of a dark blue night sea and sky with a small brightly lit sailing ship with several masts on the horizon, its lights reflected faintly in the water."
        ),
        "sources": [],
        "documentation": "amber",
    },
    {
        "n": 151,
        "title": "19",
        "artist": "michael-christopher-brown",
        "creator": "Michael Christopher Brown",
        "date": NOT_ESTABLISHED,
        "medium": "Photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "At dusk, rough stone walls rise on both sides of a sandy ditch. A nude woman with red hair stands on the rocks at the foot of the right-hand wall, her face turned to the stone; far off, another figure crosses the sand. The walls take up most of the frame and the woman is small against them. The token titles the photograph 19 and names the place El Morro. Michael Christopher Brown minted it with 35 and 12 on the OpenSea Shared Storefront."
        ),
        "alt": (
            "Colour photograph at dusk of tall, rough stone fortress walls on either side of a sandy ditch. A small nude woman with red hair stands on the rocks at the base of the right-hand wall, and a distant figure walks on the sand."
        ),
        "sources": [],
        "documentation": "amber",
    },
    {
        "n": 152,
        "title": "Bikes of Burden #1. Chicken and Ducks.",
        "artist": "hans-kemp",
        "creator": "Hans Kemp",
        "series_name": "Bikes of Burden",
        "date": {"display": "2003 or 2010–2011", "status": "approximate", "earliest": "2003-01-01", "latest": "2011-12-31", "basis": "The token metadata states that the Bikes of Burden photographs were taken in Vietnam in 2003 and in 2010–2011."},
        "medium": "Scanned positive film; JPEG file associated with an ERC-1155 token",
        "label": (
            "A woman in a conical hat and a red face scarf rides a motorbike through Ho Chi Minh City, the bike hung on both sides with live chickens and white ducks. The camera pans with her, so the street of shop signs behind her blurs while she stays sharp. Hans Kemp made the Bikes of Burden photographs of loads carried by motorbike in Vietnam in 2003 and in 2010 and 2011, and published them in a book of the same name. He chose this picture for its cover."
        ),
        "alt": (
            "Colour photograph of a woman in a conical hat and red scarf riding a motorbike loaded on both sides with dozens of live brown chickens and white ducks, panned so the shopfronts behind are blurred."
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
        "medium": "Digital photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A two-storey wooden house painted lime green stands between weathered neighbours, its balcony arches and posts picked out in orange-red. Laundry hangs in the upper rooms and satellite dishes sit on the roof. Below, a silver car is parked behind a railing of crossed bars. Luiz Braga, born in Belém in 1956 and trained as an architect, is known for the vivid colour of his photographs of Amazonian ports and town edges. In Amazon Facades he photographs vernacular houses straight on, as designs."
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
        "medium": "Digital photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A small wooden porch is painted terracotta, with two green doors outlined in white and red and a balustrade of cut white boards tipped in orange. A scalloped tile eave runs across the top, and wooden benches face each other on the boards of the porch. Above the roof, two satellite dishes tilt to the sky. Luiz Braga, a photographer from Belém, is known for the equatorial light and saturated colour of his pictures of the Amazon. Here the colour belongs to the house, chosen by the people who built and painted it."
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
        "series_name": "Southern Horror",
        "date": {"display": "2020", "status": "established", "earliest": "2020-01-01", "latest": "2020-12-31", "basis": "F-Stop Magazine dates A Southern Horror, part of Privileged Mediocrity, to 2020."},
        "medium": "Black-and-white photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Grey sheeting has been tied over tall upright forms and low stone plinths in a paved plaza outside the Retirement Systems of Alabama on Dexter Avenue in Montgomery. A worker in a hard hat and reflective vest walks among the covered shapes, and lettering cut into the wall behind is half hidden. Kris Graves made the photograph in 2020 on a journey of some 4,000 miles across eight southern states with Marshall Scheuttle. National Geographic had commissioned him to photograph the memorials and monuments of the antebellum South."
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
        "series_name": "Southern Horror",
        "date": {"display": "2020", "status": "established", "earliest": "2020-01-01", "latest": "2020-12-31", "basis": "F-Stop Magazine dates A Southern Horror, part of Privileged Mediocrity, to 2020."},
        "medium": "Black-and-white photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "A small white obelisk numbered 13 stands on a mown lawn in front of a rounded shrub, a saltire emblem carved below the number. It is one of twenty-five concrete markers that the Jefferson County Camp of the United Confederate Veterans placed in 1910 at the sites of Civil War skirmishes and battles; this one stands in Summit Point, West Virginia. Graves photographs it head on, in black and white, small at the centre of a quiet frame. In Southern Horror he records Confederate memorials across the South, most of them still in place."
        ),
        "alt": (
            "Black-and-white photograph of a small white stone obelisk marked 13 with a carved X-shaped emblem, standing on a lawn in front of a large rounded bush with trees behind."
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
        "series_name": "Southern Horror",
        "date": {"display": "2020", "status": "established", "earliest": "2020-01-01", "latest": "2020-12-31", "basis": "F-Stop Magazine dates A Southern Horror, part of Privileged Mediocrity, to 2020; the monument was dedicated in August 2020."},
        "medium": "Black-and-white photograph; JPEG file associated with an ERC-1155 token",
        "label": (
            "Five bronze women in long skirts and brimmed hats walk together carrying banners, the trees of a park behind them. The figures form the Tennessee Woman Suffrage Monument in Centennial Park, dedicated in August 2020. Kris Graves photographed it that year, on the drive through eight southern states that produced Southern Horror. Among the Confederate markers and statues of the series, this new monument honours the campaign for women's right to vote."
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
        "medium": "Photograph of a constructed paper sculpture; JPEG file associated with an ERC-1155 token",
        "label": (
            "A figure lies across a red wooden floor, its face built from cut-out photographs: one eye rimmed in red, another lower down, glossy lips, and long black hair that frays into loose wisps. An older hand, cut from another picture, rests on the chest. A band of rainbow colour runs along the top of the frame. Daniel Gordon builds temporary sculptures from printed images found online and photographs them. Portrait Studio, released by Assembly in September 2021, gathers portraits from more than a decade of this work."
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
        "medium": "Photograph of a constructed paper sculpture; JPEG file associated with an ERC-1155 token",
        "label": (
            "A face made of paper fragments looks straight out against a red ground. The two eyes come from different photographs, one blue under orange shadow, one green with heavy lashes; the nose, lips and ear come from others again, set into planes of yellow and green. Blue-grey strands of printed hair frame the head. Gordon builds these heads as sculptures from images found through online searches and photographs them in the studio. The seams and torn edges stay visible, and the portrait shows how it was made."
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
