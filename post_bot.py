import datetime
import hashlib
import os
import random
import re
import sys
import time
import uuid

from beem import Steem
from beem.account import Account

# =========================================================================
# STEP 0: GITHUB ACTIONS RUNTIME DELAY BUFFER
# =========================================================================
MIN_DELAY_SECONDS = 30
MAX_DELAY_SECONDS = 240  # Wider jitter (0.5-4 min) avoids cron-minute clustering
random_delay_seconds = random.randint(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
print("[BOOT] Initializing Multi-Account Steem Persona Bot...")
print(
    f"[DELAY] Sleeping {random_delay_seconds / 60:.1f} minutes "
    f"({random_delay_seconds}s) to stagger execution..."
)
time.sleep(random_delay_seconds)

# =========================================================================
# 1. CONFIGURATION & SCALABLE PERSONA SYSTEM
# =========================================================================
ACCOUNTS = ["kavii", "gikunju", "surya-mani", "aanya-divya", "vla-dimir", "freemanj", "zikray"]

# Single target community (preserved as requested)
TARGET_COMMUNITIES = [
    "hive-185836",
]

# 95.0% prevents false skips when an account is at 99.9% RC from normal activity
MIN_RC_THRESHOLD = 95.0
BENEFICIARY_ACCOUNT = "blog.god"
BENEFICIARY_WEIGHT = 10000  # 10000 = 100.00% on Steem
HISTORY_SCAN_LIMIT = 100    # Posts checked per account to prevent repeats
POST_RETRY_ATTEMPTS = 3

# Disabled by default: an identical footer link across all accounts is a strong
# on-chain fingerprint linking bots together. Set to True only if required.
INCLUDE_FOOTER = False
HOMMAGE_URL = "https://chromewebstore.google.com/detail/empty-title/gepddagaajclednflogimfmpoejjkcnj"

STEEM_NODES = [
    "https://api.moecki.online",
    "https://api.campingclub.me",
    "https://api2.justyy.com",
    "https://api3.justyy.com",
    "https://steem-proxy.gikunju.workers.dev",
]

# Realistic frontend app identifiers so json_metadata does not broadcast "beem/..."
APP_IDENTIFIERS = [
    "steemit/0.1",
    "ecency/3.0.40-vision",
    "peakd/2026.1.1",
]

# Reusable Personas: Add new accounts to ACCOUNT_PERSONA_MAP below,
# or leave them unmapped to auto-assign a consistent persona deterministically.
PERSONAS = {
    "analytical_explainer": {
        "markdown_style": "bullet_takeaways",
        "permlink_style": "slug_short_hash",
        "tag_pool": ["analysis", "howthingswork", "systems", "til", "insight"],
    },
    "cultural_essayist": {
        "markdown_style": "clean_essay",
        "permlink_style": "slug_only",
        "tag_pool": ["culture", "heritage", "society", "perspective", "writing"],
    },
    "curious_mythbuster": {
        "markdown_style": "lead_hook",
        "permlink_style": "slug_short_hash",
        "tag_pool": ["science", "curiosity", "facts", "discovery", "nature"],
    },
    "sensory_storyteller": {
        "markdown_style": "quote_opener",
        "permlink_style": "topic_slug",
        "tag_pool": ["creative", "world", "craft", "life", "design"],
    },
    "micro_fact_curator": {
        "markdown_style": "compact_note",
        "permlink_style": "slug_short_hash",
        "tag_pool": ["microblog", "notes", "quickread", "knowledge", "trivia"],
    },
    "reflective_philosopher": {
        "markdown_style": "numbered_points",
        "permlink_style": "slug_only",
        "tag_pool": ["philosophy", "thoughts", "mindset", "books", "ideas"],
    },
}

# Map existing accounts to personas (expandable as you add more accounts)
ACCOUNT_PERSONA_MAP = {
    "kavii": "analytical_explainer",
    "gikunju": "cultural_essayist",
    "surya-mani": "curious_mythbuster",
    "aanya-divya": "sensory_storyteller",
    "vla-dimir": "micro_fact_curator",
    "freemanj": "reflective_philosopher",
    "zikray": "analytical_explainer",
}

# =========================================================================
# 2. IN-SCRIPT POSTS POOL (UNIQUE, COMPLETE ENTRIES — NO NUMBERED HASHTAGS)
# =========================================================================
POSTS_POOL = [
    # --- analytical_explainer ---
    {
        "persona": "analytical_explainer",
        "heading": "Why Container Shipping Cut Global Freight Costs by Over 90 Percent",
        "tags": ["logistics", "trade", "shipping", "economics"],
        "story": "Before 1956, loading a cargo ship meant hiring gangs of dockworkers to hoist loose crates, barrels, and sacks one by one\u2014a slow process that kept ships tied up in port half their lives.\n\nWhen Malcolm McLean standardized steel shipping boxes that moved straight from truck beds onto ship decks without unpacking, port turnaround dropped from weeks to hours.\n\n- **Standardized dimensions** let cranes, trains, and ships interlock globally.\n- **Sealed boxes** slashed theft and weather damage at docks.\n- **Lower handling fees** made transoceanic manufacturing cheaper than local warehousing.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "The Engineering Bottleneck That Forced QWERTY Onto Every Keyboard",
        "tags": ["keyboards", "inventions", "design", "techhistory"],
        "story": "Early mechanical typewriters in the 1870s had a physical flaw: metal typebars swung upward from a basket to hit the ink ribbon, and striking neighboring keys too fast jammed the arms together.\n\nChristopher Latham Sholes deliberately separated common English letter pairs across opposite sides of the keyboard so typists could alternate hands and avoid mechanical collisions.\n\nEven though touchscreens have zero moving arms, muscle memory and existing training kept the nineteenth-century workaround alive.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "How Reverse Osmosis Desalination Balances Energy Use and Water Output",
        "tags": ["water", "engineering", "energy", "infrastructure"],
        "story": "Turning seawater into drinking water requires pushing saltwater through semipermeable membranes at pressures above 60 bar. Early plants wasted enormous electricity because high-pressure brine was simply dumped back into the sea.\n\nModern desalination facilities recover up to 95 percent of that leftover pressure using rotary energy recovery devices, feeding it directly back into incoming seawater.\n\n- **Pressure exchangers** cut plant electricity demand by more than half.\n- **Pre-filtration stages** protect delicate membranes from algae and silt.\n- **Modular racks** let operators scale output up or down as demand shifts.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "How Cold Chains Keep Perishable Medicine Viable Across Continents",
        "tags": ["logistics", "healthcare", "supplychain", "cooling"],
        "story": "A temperature spike of just a few degrees for two hours can ruin an entire shipment of vaccines or biologics long before anyone notices.\n\nCold-chain logistics solves this with layered redundancy rather than a single refrigerator:\n\n- **Phase-change gel packs** stabilize interior box temperatures during airport tarmac delays.\n- **Continuous data loggers** record minute-by-minute thermal history inside every crate.\n- **Handoff protocols** prioritize customs clearance before cargo leaves temperature-controlled bays.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "Why Roundabouts Reduce Severe Traffic Collisions Compared to Signalized Intersections",
        "tags": ["urbanplanning", "transit", "safety", "cities"],
        "story": "A traditional four-way intersection creates 32 vehicle-to-vehicle conflict points, including high-speed T-bone angles when drivers run yellow lights.\n\nReplacing signals with a single-lane roundabout cuts conflict points down to 8 and forces every approaching driver to slow down and merge at shallow angles.\n\nEven when fender-benders still happen, the lower speeds and glancing geometry dramatically reduce fatal and severe injuries.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "How Microgrids Keep Critical Facilities Running During Regional Blackouts",
        "tags": ["energy", "powergrid", "resilience", "engineering"],
        "story": "Conventional power grids behave like a single massive circuit: when a storm knocks out transmission lines miles away, hospitals and water treatment plants go dark alongside everyone else.\n\nA microgrid adds an automated isolation switch at the facility perimeter. Within milliseconds of detecting grid instability, it disconnects into 'island mode' and balances local solar, battery storage, and backup generators independently.\n\nOnce the main utility stabilizes, smart inverters resynchronize phase and frequency before reconnecting.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "Why Airplanes Fly Curved Great-Circle Routes Instead of Straight Lines on Flat Maps",
        "tags": ["aviation", "geography", "navigation", "math"],
        "story": "Looking at a Mercator wall map, a flight from Tokyo to London appears to detour far north over Siberia or the Arctic for no obvious reason.\n\nFlat maps stretch high-latitude distances horizontally to fit a rectangle. On a three-dimensional sphere, the shortest path between two points is an arc along a great circle.\n\nFlying that northern curve saves hundreds of miles, burns less fuel, and trims hours off long-haul schedules.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "How Subway Systems Prevent Trains From Colliding Inside Dark Tunnels",
        "tags": ["railways", "transit", "systems", "engineering"],
        "story": "Subway drivers cannot see far enough ahead in curved underground tunnels to stop solely by sight. Instead, rail networks divide tracks into fixed or moving blocks.\n\nTrack circuits send a low-voltage current through the steel rails. When a train's metal axles bridge the two rails, they short-circuit the loop and automatically trigger red signals behind it.\n\nModern Communications-Based Train Control (CBTC) refines this further, letting trains broadcast exact speed and position continuously so headways can tighten safely.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "Why Double-Pane Windows Insulate Homes Better Than Thick Solid Glass",
        "tags": ["architecture", "physics", "energy", "housing"],
        "story": "Solid glass conducts heat surprisingly well, which is why a single thick pane still feels freezing to the touch in winter.\n\nDouble-pane windows trap a thin, sealed pocket of dry air or argon gas between two thinner sheets of glass. Because still gases are poor thermal conductors, heat transfer slows dramatically.\n\nThe secret lies in keeping the gap narrow enough (usually 12 to 16 millimeters) that convection currents cannot easily circulate inside the frame.",
    },
    {
        "persona": "analytical_explainer",
        "heading": "How Dynamic Pricing Balances Electrical Grids During Heatwaves",
        "tags": ["economics", "energy", "climate", "policy"],
        "story": "Electricity cannot be stored cheaply at city scale, so utilities must build enough generation capacity to meet the single hottest hour of the entire year—even if those peaker plants sit idle 98 percent of the time.\n\nTime-of-use pricing shifts discretionary demand like EV charging, laundry, and dishwashing into overnight hours when wind or baseload supply is plentiful.\n\nFlattening that afternoon peak saves billions in rarely used infrastructure and lowers average bills.",
    },

    # --- cultural_essayist ---
    {
        "persona": "cultural_essayist",
        "heading": "How Night Markets Became Southeast Asia's Living Rooms",
        "tags": ["nightmarkets", "streetfood", "urbanlife", "asia"],
        "story": "In cities where tropical heat makes daytime errands exhausting, the real social pulse begins only after sunset. Folding tables, propane burners, and strings of bare bulbs transform ordinary asphalt parking lots into open-air dining halls within an hour.\n\nUnlike formal shopping malls built around climate control and fixed leases, night markets operate on low barriers to entry. A family can test a single soup recipe or handmade craft with minimal capital, adjusting their menu week by week based on who stops to eat.\n\nOver decades, these temporary evening streets became neighborhood anchors\u2014places where commuters grab dinner, teenagers linger over iced drinks, and local food traditions stay alive outside restaurant walls.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "The Annual Mud-Plastering Festival of Djenne",
        "tags": ["mali", "architecture", "community", "tradition"],
        "story": "Every spring before the seasonal rains arrive in central Mali, the entire town of Djenne gathers around its towering mud-brick mosque with buckets of river clay, music, and friendly competition.\n\nSun-baked earth architecture breathes naturally in desert heat, keeping interiors remarkably cool, yet monsoon downpours slowly wash away the outer skin. Rather than treating maintenance as a quiet municipal chore, residents turned it into the Cr\u00e9pissage festival\u2014masons climb protruding palm-wood beams while neighbors mix fresh banco plaster below.\n\nBy sunset, the building wears a fresh coat of smooth earth, renewed by the same hands that pray inside it.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "Courtyard Homes and Passive Microclimates in Warm Climates",
        "tags": ["architecture", "heritage", "climate", "design"],
        "story": "Long before mechanical air conditioning existed, builders from Marrakech to Seville and Shiraz designed houses inward around a shaded central courtyard.\n\nThick masonry walls absorbed daytime heat slowly while a small fountain or citrus tree cooled the air inside through evaporation. At night, cool air settled into the courtyard and pushed warm indoor air upward through high vents.\n\nBeyond comfort, the layout shaped family life\u2014creating a quiet, sunlit sanctuary sheltered from street dust and noise.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "Communal Bakeries Where Families Bring Their Own Dough",
        "tags": ["bread", "community", "tradition", "foodculture"],
        "story": "In many older neighborhoods across North Africa, the Levant, and rural Europe, wood-fired brick ovens once served an entire block rather than a single household.\n\nFamilies mixed and kneaded their loaves at home, stamped or scored the crust with a recognizable mark, and carried wooden boards to the neighborhood baker before noon. Paying a small fee or trading a handful of firewood saved every home from heating a massive oven alone.\n\nWaiting outside the warm doorway turned daily breadmaking into an informal town square where neighbors caught up on local news.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "Why Hand-Painted Shop Signboards Still Outlast Vinyl Banners",
        "tags": ["craft", "typography", "cities", "design"],
        "story": "Walk down an older commercial street and you can still spot hand-lettered signs whose enamel paint has weathered thirty years of sun and rain with quiet dignity.\n\nSign painters adjusted letter spacing by eye, curving flourishes to fit brick arches or wooden lintels rather than forcing rigid templates onto uneven walls. Each brushstroke carried subtle human rhythm.\n\nWhile cheap printed vinyl fades and peels within a few seasons, hand-painted signage gave local shops an unmistakable neighborhood signature.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "The Disappearing Art of Oral Weather Lore in Coastal Villages",
        "tags": ["folklore", "ocean", "heritage", "weather"],
        "story": "Before satellite radar and marine forecasts, fishing crews read the sky, swell direction, and seabird flight patterns as a matter of survival.\n\nShort rhyming proverbs packed decades of local observation into memorable lines\u2014noting how mackerel skies, shifting windbacked tides, or haloed moons signaled incoming squalls hours before barometers existed.\n\nEven with GPS and weather apps on every boat, older sailors still glance at the horizon first out of inherited habit.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "How Coffeehouses Shaped Public Debate Long Before Newspapers",
        "tags": ["history", "coffee", "society", "cities"],
        "story": "When coffeehouses spread from Istanbul and Cairo to seventeenth-century London and Vienna, they offered something taverns never had: a sober, inexpensive space where anyone could sit for hours over a single cup.\n\nMerchants traded shipping news, pamphleteers read essays aloud, and strangers argued politics across shared wooden tables. Some London houses even charged a penny at the door and called themselves 'penny universities.'\n\nLong before mass media, those noisy rooms proved how much civic life depends on affordable places to talk.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "Why Traditional Japanese Joinery Builds Without a Single Nail",
        "tags": ["woodworking", "japan", "craft", "architecture"],
        "story": "In humid regions prone to earthquakes, iron nails eventually rust and split rigid timber joints under stress.\n\nMaster carpenters in Japan developed hundreds of interlocking mortise-and-tenon joints\u2014some hidden completely inside the beam\u2014that allow wooden temples and homes to flex slightly during tremors and settle back into place.\n\nBecause parts are fitted with wedges rather than glue, damaged beams centuries later can be tapped apart and replaced without tearing down the structure.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "Sunday Brass Bands and the Soundscape of Small-Town Parks",
        "tags": ["music", "community", "tradition", "culture"],
        "story": "In towns across Britain, Latin America, and central Europe, open-air bandstands once anchored weekend afternoons with free concerts accessible to everyone.\n\nFactory workers, shopkeepers, and students rehearsed together during weeknights, turning local civic pride into shared music under elms and plane trees. No tickets were sold, and children could wander right up to the steps.\n\nEven where crowds have thinned, those surviving gazebos remind cities that public parks were built for gathering, not just passing through.",
    },
    {
        "persona": "cultural_essayist",
        "heading": "The Role of Proverbs in Everyday Conflict Resolution",
        "tags": ["language", "wisdom", "culture", "society"],
        "story": "Across many oral cultures, elders rarely confront a dispute with blunt accusations. Instead, they drop a well-timed proverb into the conversation.\n\nQuoting shared ancestral wisdom lets both sides reflect on pride, patience, or fairness without losing face in front of neighbors. The metaphor carries the critique gently, creating room for someone to step back gracefully.\n\nIt is a reminder that indirect language can sometimes heal faster than brutal directness.",
    },

    # --- curious_mythbuster ---
    {
        "persona": "curious_mythbuster",
        "heading": "Did Vikings Actually Wear Horned Helmets in Battle?",
        "tags": ["vikings", "myths", "archaeology", "nordic"],
        "story": "**The short answer:** Almost certainly not.\n\nOut of thousands of Viking-age burials and battlefields excavated across Scandinavia and Britain, only one intact iron helmet (from Gjermundbu in Norway) has been confirmed\u2014and it has a simple rounded dome with an eye guard.\n\nAdding heavy horns to a combat helmet creates an easy handle for an opponent's sword or axe to catch. The horned image actually came from nineteenth-century Romantic painters and Wagnerian opera costume designers looking for dramatic stage silhouettes.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Why Glass in Old Cathedral Windows Isn't Slowly Flowing Like Liquid",
        "tags": ["physics", "glass", "materials", "sciencefacts"],
        "story": "Tour guides often claim medieval stained glass is thicker at the bottom because glass is a supercooled liquid slowly dripping downward over centuries.\n\nIn reality, early glassmakers spun molten glass into flat disks (crown glass) that naturally turned out thicker near the center than at the edges. When glaziers cut panes and fitted them into lead frames, they simply placed the heavier, thicker edge at the bottom for stability.\n\nAt room temperature, glass atoms are locked tightly enough that no measurable flow happens over human timescales.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Does Shaving Really Make Hair Grow Back Thicker and Darker?",
        "tags": ["biology", "myths", "health", "science"],
        "story": "**No\u2014it is strictly an optical and tactile illusion.**\n\nHair follicles sit beneath the skin's surface, so cutting a shaft at the skin line has zero effect on the follicle's thickness, growth rate, or pigment.\n\nFreshly shaved hair only feels coarser because a razor slices the naturally tapered tip at a blunt angle. As it grows out, that flat stub feels stiffer to the touch until normal wear tapers the end again.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Is Pure Water Actually a Good Conductor of Electricity?",
        "tags": ["chemistry", "physics", "electricity", "sciencefacts"],
        "story": "We are rightly taught to keep electronics away from water, yet distilled, pure H2O is actually an electrical insulator.\n\nPure water contains almost no free ions to carry an electric charge. What makes tap water, rainwater, and seawater dangerous around live wires are the dissolved minerals, salts, and impurities floating inside them.\n\nBecause everyday water always carries dissolved ions, treating all water as conductive remains the only safe rule.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Does Eating Carrots Really Give You Superhuman Night Vision?",
        "tags": ["history", "nutrition", "myths", "ww2"],
        "story": "Carrots contain beta-carotene, which helps prevent vitamin A deficiency\u2014a real cause of poor night vision\u2014but eating extra carrots will not turn healthy eyes into night-vision goggles.\n\nThe myth took off during World War II when the British Royal Air Force wanted to hide the secret of their new airborne radar systems. Newspapers credited pilot John Cunningham's sharp nocturnal eyesight to a steady diet of carrots.\n\nThe wartime cover story worked so well that parents still repeat it at dinner tables eighty years later.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Do Goldfish Really Have Only a Three-Second Memory?",
        "tags": ["animals", "biology", "myths", "science"],
        "story": "Goldfish are far smarter than the punchline suggests. Controlled aquarium studies have shown they can remember feeding schedules, recognize distinct shapes and colors, and navigate mazes months after learning them.\n\nIn one classic experiment, goldfish trained to press a lever for food at specific times of day retained the habit for weeks. Their brains are small, not blank slates.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Is the Great Wall of China Actually Visible From Space?",
        "tags": ["space", "astronomy", "myths", "geography"],
        "story": "**To the unaided human eye in low Earth orbit, no.**\n\nWhile the Great Wall stretches thousands of miles, it is only a few meters wide and built from stone and packed earth that blend into the surrounding ridges. Spotting it from orbit without a zoom lens is roughly like trying to see a human hair from two miles away.\n\nAstronauts can easily see highways, airport runways, and city lights at night, but the Great Wall requires high-magnification telephoto lenses.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Do Bats Really Fly Blindly Through the Night?",
        "tags": ["bats", "wildlife", "biology", "myths"],
        "story": "The phrase 'blind as a bat' misses the mark completely. Every known species of bat has functional eyes, and large fruit bats rely heavily on sharp eyesight and smell rather than echolocation.\n\nMicrobats use high-frequency sound pulses to map insects in pitch darkness, but they still use their eyes at dusk and dawn to track horizon landmarks.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Does Lightning Really Never Strike the Same Place Twice?",
        "tags": ["weather", "physics", "myths", "nature"],
        "story": "Lightning follows the path of least electrical resistance—and tall, conductive structures keep offering that easiest path storm after storm.\n\nThe Empire State Building in New York is struck around 20 to 25 times every year, and radio towers on mountain peaks can take multiple hits within a single thunderstorm.\n\nIn fact, high-speed cameras show that even a single flash often sends multiple return strokes down the exact same ionized channel.",
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Do Humans Really Use Only Ten Percent of Their Brains?",
        "tags": ["neuroscience", "brain", "myths", "psychology"],
        "story": "Brain scans using fMRI and PET imaging show that almost every region of the brain is active over the course of an ordinary day—even during sleep.\n\nBecause the brain accounts for roughly 20 percent of the body's resting energy budget despite making up only 2 percent of its weight, evolution would never keep 90 percent of such an expensive organ sitting idle.\n\nDifferent tasks light up different networks, but none of it goes unused.",
    },

    # --- sensory_storyteller ---
    {
        "persona": "sensory_storyteller",
        "heading": "Saffron Harvests Before Sunrise in Kashmir",
        "tags": ["saffron", "spices", "kashmir", "agriculture"],
        "story": "> Three crimson threads per flower, picked by hand before the morning sun wilts the petals.\n\nAcross the cool autumn plateaus of Pampore, purple crocus blossoms open briefly at dawn. Harvesters move along narrow rows with wicker baskets, racing the heat that degrades the delicate aroma.\n\nIt takes roughly seventy-five thousand blossoms to yield a single pound of dried saffron\u2014explaining why a pinch of those deep red stigmas still perfumes entire pots of rice and stews around the world.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "The Sound of Venice Before Motorboats Arrived",
        "tags": ["venice", "boats", "acoustics", "travel"],
        "story": "Imagine stepping out onto a stone bridge in seventeenth-century Venice: no outboard engines, no diesel wake slapping against brick foundations, only the wooden dip of oars and footsteps echoing off narrow alleys.\n\nGondolas were built asymmetrically\u2014slightly longer on the left side\u2014so a single oarsman standing at the stern could steer straight through tight canals without constantly switching sides.\n\nEven today, slipping into a quiet side canal at dusk lets you hear the city the way its builders intended.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "Crushing Fresh Mint and Lime in Summer Heat",
        "tags": ["summer", "food", "sensory", "daily"],
        "story": "> A sharp snap of green stems under a wooden muddler, and suddenly the warm kitchen air turns cool.\n\nBefore ice even hits the glass, bruised mint leaves release menthol oils that wake up the senses faster than cold water alone. Add a squeeze of tart lime and the sharp citrus mist hangs over the rim.\n\nSimple summer rituals work because they engage smell and texture long before the first sip.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "Freshly Ground Cardamom and Roasted Coffee at Dawn",
        "tags": ["coffee", "spices", "morning", "rituals"],
        "story": "> Crack open a green cardamom pod and the whole room smells of eucalyptus, citrus, and warm earth.\n\nAcross the Arabian Peninsula and East Africa, grinding cardamom alongside dark coffee beans turns an ordinary morning cup into a slow, aromatic ceremony. As hot water meets the grounds, steam lifts both scents together.\n\nEven in a hurried week, five unhurried minutes over a warm mug can reset the tone of the day.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "Salt Air and Creaking Rigging in a Quiet Harbor",
        "tags": ["ocean", "harbor", "boats", "atmosphere"],
        "story": "> Steel halyards tapping softly against aluminum masts create a percussion section only coastal towns know.\n\nAt low tide, the harbor smells of wet kelp, damp cedar planks, and cool brine. Pelicans glide inches above glassy water without splashing a drop, waiting for early trawlers to return.\n\nHarbors rarely go completely silent; they simply drop down to the rhythm of gentle swells.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "Lantern Light Reflecting on Still Canal Waters",
        "tags": ["evening", "light", "canals", "travel"],
        "story": "> When wind dies down after sunset, water stops acting like a surface and starts acting like black glass.\n\nWarm amber reflections from bridge lanterns stretch into rippling ribbons whenever a single rowboat glides past. Voices carry twice as far across calm water, softened by stone embankments.\n\nThere is a stillness along quiet canals at night that no highway or plaza can replicate.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "Woodsmoke Drifting Over Quiet Mountain Cabins",
        "tags": ["mountains", "autumn", "woodsmoke", "nature"],
        "story": "> Crisp pine air carries the faint sweetness of seasoned oak burning in a distant hearth.\n\nWhen frost settles across high valleys, chimney smoke hangs low in thin blue layers before disappearing above the ridgeline. Inside, cast-iron stoves tick softly as they warm up.\n\nFew scents signal shelter and warmth as instantly as woodsmoke on a cold evening.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "Petrichor: Why Dry Earth Smells So Vivid After First Rain",
        "tags": ["rain", "nature", "chemistry", "sensory"],
        "story": "> The first fat raindrops hitting sun-baked dust release a scent older than cities.\n\nScientists call it petrichor—a blend of plant oils trapped in dry soil and geosmin, an organic compound made by soil bacteria. Raindrops trap tiny air bubbles on porous ground that burst upward as fine aerosols.\n\nHuman noses are astonishingly sensitive to geosmin, able to detect it at parts per trillion.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "The Tactile Warmth of Old Library Books",
        "tags": ["books", "libraries", "reading", "paper"],
        "story": "> Heavy linen bindings, slightly yellowed margins, and the faint vanilla note of aging paper.\n\nStep between tall wooden stacks and the street traffic outside drops to a distant hum. Running a finger along embossed cloth spines feels entirely different from scrolling glass.\n\nPhysical books anchor memories to weight, texture, and even the corner of the room where you read them.",
    },
    {
        "persona": "sensory_storyteller",
        "heading": "Rain Tapping Against Corrugated Tin Roofs",
        "tags": ["rain", "sound", "shelter", "memories"],
        "story": "> A few scattered clicks at first, then a steady silver roar that drowns out every small worry.\n\nUnder a tin roof during a tropical downpour, conversation pauses naturally because the sky has the floor. The air cools by ten degrees in minutes as gusts sweep across the veranda.\n\nFor anyone who grew up with tin roofs, heavy rain still sounds like permission to slow down.",
    },

    # --- micro_fact_curator ---
    {
        "persona": "micro_fact_curator",
        "heading": "Why Roman Milestones Measured Steps, Not Modern Miles",
        "tags": ["rome", "roads", "measurement", "trivia"],
        "story": "The word *mile* comes from the Latin *mille passus*\u2014literally one thousand double-paces of a marching Roman legionary, roughly 1,480 meters.\n\nCarved stone pillars planted along paved imperial highways told travelers exactly how far they stood from the golden milestone in Rome's Forum, turning vast distances into predictable marching days.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "How Honey Outlasts Centuries Without Spoiling",
        "tags": ["honey", "chemistry", "foodscience", "bees"],
        "story": "Archaeologists have opened sealed clay jars in ancient Egyptian tombs and found honey still chemically intact.\n\nBecause honey holds very little free water, maintains an acidic pH, and contains trace hydrogen peroxide produced by bee enzymes, bacteria and mold simply cannot survive inside it.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "Why Flamingos Stand on One Leg So Often",
        "tags": ["birds", "biology", "wildlife", "facts"],
        "story": "Standing on one leg looks exhausting to humans, yet flamingos actually burn less energy that way than standing on two.\n\nBiomechanics researchers found that a flamingo's leg joints passively lock into place when balanced over a single foot, letting the bird rest half its muscles and conserve body heat in cool water.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "Why Wombat Droppings Are Cube-Shaped",
        "tags": ["animals", "australia", "biology", "trivia"],
        "story": "Wombats are the only known species on Earth that produce cube-shaped feces—and the geometry serves a practical purpose.\n\nTheir intestines have alternating stiff and flexible regions that mold waste into flat-sided cubes during the final stretch of digestion. Because cubes do not roll off rocks or logs, wombats can stack them neatly to mark territory.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "Why Arctic Foxes Have Short, Compact Ears",
        "tags": ["arctic", "evolution", "wildlife", "adaptation"],
        "story": "Compare an Arctic fox to a desert fennec fox and the contrast is striking: one has tiny rounded ears while the other has giant radar-like ears.\n\nIn subzero climates, compact ears minimize exposed surface area to prevent frostbite and conserve core body heat—a classic example of Allen's Rule in evolutionary biology.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "Why Sloths Move So Slowly Through Tree Canopies",
        "tags": ["sloths", "rainforest", "biology", "ecology"],
        "story": "Sloths survive on leaves that carry very few calories and take weeks to digest, so speed would literally starve them.\n\nBy keeping their metabolic rate around half that of similarly sized mammals and moving at a crawl, they stay hidden from keen-eyed eagles that hunt primarily by detecting motion.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "Why Some Bamboo Species Grow Over Two Feet in a Single Day",
        "tags": ["botany", "plants", "nature", "facts"],
        "story": "Unlike trees that slowly add new cells at their tips, bamboo shoots pre-form all their nodes underground like a collapsed telescope.\n\nWhen spring moisture arrives, water pressure rapidly inflates every pre-built segment simultaneously—allowing giant timber bamboo to shoot upward up to 90 centimeters in 24 hours.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "Why Sea Otters Hold Hands While Sleeping",
        "tags": ["otters", "ocean", "wildlife", "behavior"],
        "story": "Sea otters spend nearly their entire lives floating on their backs in coastal kelp forests, including when they nap.\n\nTo keep ocean currents from drifting them apart while asleep, pairs often link paws—or wrap themselves in giant kelp fronds like natural seatbelts.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "Why Pineapples Take Nearly Two Years to Grow",
        "tags": ["agriculture", "fruit", "botany", "foodfacts"],
        "story": "Each pineapple plant produces only a single fruit at a time, taking roughly 18 to 24 months from planting to harvest.\n\nWhat looks like one solid fruit is actually dozens of individual berry-like fruitlets fused together around a central fibrous core.",
    },
    {
        "persona": "micro_fact_curator",
        "heading": "Why Octopuses Have Three Hearts and Blue Blood",
        "tags": ["ocean", "octopus", "biology", "marine"],
        "story": "Two branchial hearts pump blood exclusively through an octopus's gills, while a third systemic heart circulates it to the rest of the body—and briefly pauses whenever the octopus swims.\n\nTheir blood runs blue because it uses copper-based hemocyanin instead of iron-based hemoglobin, which transports oxygen more efficiently in cold, low-oxygen deep water.",
    },

    # --- reflective_philosopher ---
    {
        "persona": "reflective_philosopher",
        "heading": "Three Lessons From How Medieval Scribes Treated Mistakes",
        "tags": ["books", "craftsmanship", "mindfulness", "writing"],
        "story": "Working on calfskin parchment meant every letter carried real material cost, yet medieval scribes rarely threw away a page when they slipped.\n\n1. **Scrape, don't discard:** A sharp penknife gently erased wet ink so the page stayed usable.\n2. **Own the correction:** Marginal notes often admitted skipped lines openly instead of hiding them.\n3. **Slowness builds permanence:** Careful pacing produced manuscripts that outlived empires.\n\nIn an era of instant delete keys, there is something grounding about treating mistakes as part of the craft rather than a reason to start over.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "Why Quiet Third Places Matter More Than We Admit",
        "tags": ["thirdplaces", "community", "cities", "reflection"],
        "story": "Sociologist Ray Oldenburg coined the term *third place* for the casual spaces between home and work\u2014libraries, corner cafes, barbershops, and neighborhood benches.\n\n1. **No performance required:** You don't have to host like at home or produce like at the office.\n2. **Serendipity lives there:** Casual conversations across age groups happen naturally.\n3. **Low cost keeps doors open:** The best gathering spots never charge a high admission fee.\n\nWhenever a city loses its affordable hangout spots, loneliness quietly rises.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "Why Small Daily Standards Quietly Shape Character",
        "tags": ["habits", "character", "mindset", "discipline"],
        "story": "Most turning points in life don't arrive with fanfare; they accumulate through tiny decisions nobody else is watching.\n\n1. **Keep promises to yourself:** Following through on small plans builds quiet self-trust.\n2. **Respect ordinary work:** Putting care into routine tasks trains your attention for harder ones.\n3. **Leave spaces better:** Picking up what others stepped past reinforces ownership over excuses.\n\nGrand intentions fade quickly, while daily standards compound steadily.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "Why Saying No Protects What You Truly Value",
        "tags": ["focus", "boundaries", "time", "priorities"],
        "story": "Every 'yes' to an unimportant obligation is an invisible 'no' to something that actually deserves your best energy.\n\n1. **Guard your mornings:** Unscheduled hours are where deep work and genuine rest happen.\n2. **Decline politely and early:** Clear boundaries respect the other person's time too.\n3. **Audit recurring commitments:** Outgrowing an old role is normal, not a failure.\n\nA full calendar rarely equals a meaningful week.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "What Repairing Old Tools Teaches About Patience",
        "tags": ["craft", "repair", "sustainability", "mindset"],
        "story": "Modern convenience trains us to replace anything the moment it rattles, loosens, or slows down.\n\n1. **Diagnosis slows you down:** Finding why something broke forces you to understand how it works.\n2. **Imperfect fixes still endure:** A mended handle or stitched seam carries real history.\n3. **Care outlasts novelty:** Maintaining what you own builds gratitude for well-made things.\n\nFixing even one small object a month shifts how you look at everything else you buy.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "The Difference Between Being Busy and Making Progress",
        "tags": ["productivity", "focus", "work", "clarity"],
        "story": "Motion feels productive because it fills the day with visible activity, yet plenty of busyness simply circles the same spot.\n\n1. **Define the real bottleneck:** Solve the one hard problem instead of clearing ten easy errands.\n2. **Measure outcomes, not hours:** Two focused hours often outweigh eight fragmented ones.\n3. **Allow quiet thinking time:** Stepping back prevents you from sprinting in the wrong direction.\n\nClarity about what matters most makes half of our urgency unnecessary.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "Why Walking Without Headphones Restores Scattered Attention",
        "tags": ["walking", "attention", "mindfulness", "solitude"],
        "story": "Filling every spare minute with podcasts or feeds leaves the mind with zero margin to digest what it has already taken in.\n\n1. **Let thoughts wander:** Unstructured silence lets half-formed ideas connect naturally.\n2. **Notice physical surroundings:** Watching seasons shift along familiar streets grounds you in reality.\n3. **Return with fresher focus:** A twenty-minute quiet walk clears mental static faster than another coffee.\n\nBoredom is often just the doorway to original thought.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "How Writing Things Down Clarifies Muddy Decisions",
        "tags": ["journaling", "writing", "thinking", "decisions"],
        "story": "Problems feel twice as large when they spin around inside your head without structure.\n\n1. **Name the exact fear:** Putting vague anxiety into plain sentences shrinks it to manageable size.\n2. **Separate facts from guesses:** Paper makes wishful thinking and blind spots obvious.\n3. **Revisit old notes:** Reading your own entries six months later reveals how much passes.\n\nYou don't need literary prose—just honest ink on an ordinary page.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "Why Generosity Without an Audience Feels Different",
        "tags": ["ethics", "kindness", "character", "reflection"],
        "story": "Public kindness can still help people, yet private generosity tests what we actually care about when nobody is keeping score.\n\n1. **Zero performance pressure:** You give because a need exists, not for applause.\n2. **Protects the recipient's dignity:** Quiet help avoids turning someone's struggle into a spectacle.\n3. **Builds inner steadiness:** Knowing you acted well without witnesses is its own reward.\n\nCharacter is mostly what happens when the room is empty.",
    },
    {
        "persona": "reflective_philosopher",
        "heading": "Learning to Sit With Unanswered Questions",
        "tags": ["curiosity", "wisdom", "patience", "learning"],
        "story": "Instant search engines make us impatient with anything that cannot be settled in thirty seconds.\n\n1. **Respect complexity:** Some questions take years of lived experience, not a quick summary.\n2. **Hold opinions lightly:** Leaving room to be wrong makes you faster to learn.\n3. **Keep asking better questions:** Good questions outlive easy answers.\n\nComfort with uncertainty is the starting point of real judgment.",
    },
]


def sanitize_tag(raw_tag):
    cleaned = re.sub(r"[^a-z0-9-]", "", str(raw_tag).strip().lower())
    return cleaned[:24]


def slugify(text, max_len=50):
    raw_slug = "".join(ch if ch.isalnum() or ch.isspace() else "" for ch in text.lower())
    return "-".join(raw_slug.split())[:max_len].strip("-")


def normalize_title(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def get_persona_for_account(account_name):
    """Returns the assigned persona, or deterministically maps any newly added account."""
    if account_name in ACCOUNT_PERSONA_MAP:
        return ACCOUNT_PERSONA_MAP[account_name]
    persona_names = list(PERSONAS.keys())
    idx = int(hashlib.md5(account_name.encode("utf-8")).hexdigest(), 16) % len(persona_names)
    return persona_names[idx]


def get_posting_key_for_account(account_name):
    normalized_upper = f"{account_name.replace('-', '_').upper()}_POSTING_KEY"
    exact_lower = f"{account_name}_posting_key"
    exact_upper = f"{account_name.upper()}_POSTING_KEY"

    for env_name in (normalized_upper, exact_lower, exact_upper):
        val = os.getenv(env_name)
        if val and val.strip():
            return val.strip(), env_name

    return None, normalized_upper


def get_used_posts_history(accounts, blockchain_instance, limit_per_account=100):
    """Fetches recent titles AND permlinks across all accounts to prevent repeats."""
    used_titles = set()
    used_permlinks = set()
    for acc_name in accounts:
        try:
            acc = Account(acc_name, blockchain_instance=blockchain_instance)
            for post in acc.get_blog(limit=limit_per_account):
                if post.get("author") == acc_name:
                    if post.get("title"):
                        used_titles.add(normalize_title(post["title"]))
                    if post.get("permlink"):
                        used_permlinks.add(post["permlink"].strip().lower())
        except Exception as err:
            print(f"[HISTORY] Could not read recent posts for @{acc_name}: {err}")
    return used_titles, used_permlinks


def is_post_used(post_item, used_titles, used_permlinks):
    title_norm = normalize_title(post_item["heading"])
    if title_norm in used_titles:
        return True
    base_slug = slugify(post_item["heading"], max_len=40)
    if base_slug and any(p == base_slug or p.startswith(f"{base_slug}-") for p in used_permlinks):
        return True
    return False


def build_permlink(title, tags, style, now_utc):
    slug = slugify(title, max_len=48)
    if style == "slug_only":
        return slug
    if style == "topic_slug":
        prefix = sanitize_tag(tags[0]) if tags else "note"
        return f"{prefix}-{slug[:36]}-{uuid.uuid4().hex[:3]}"
    # Default: slug_short_hash (natural, avoids rigid date/timestamp patterns)
    return f"{slug[:42]}-{uuid.uuid4().hex[:4]}"


def format_post_body(post_item, markdown_style, footer_attribution=""):
    """Formats the post body cleanly without repeating the exact title at the top."""
    story = post_item["story"]

    if markdown_style == "clean_essay":
        core = story
    elif markdown_style == "bullet_takeaways":
        core = story
    elif markdown_style == "lead_hook":
        core = story
    elif markdown_style == "quote_opener":
        core = story
    elif markdown_style == "numbered_points":
        core = story
    else:  # compact_note
        core = story

    if footer_attribution:
        return f"{core}\n\n{footer_attribution}"
    return core


def build_unique_tags(target_community, post_tags, persona_tag_pool):
    """Builds a distinct 4-5 tag list per post with randomized non-community tag order."""
    picked_persona_tags = random.sample(persona_tag_pool, k=random.randint(1, 2))
    mixed_tags = list(post_tags) + picked_persona_tags
    random.shuffle(mixed_tags)

    final_tags = [sanitize_tag(target_community)]
    for t in mixed_tags:
        clean_t = sanitize_tag(t)
        if clean_t and clean_t not in final_tags:
            final_tags.append(clean_t)
        if len(final_tags) == 5:  # Steem maximum 5 tags
            break
    return final_tags


def broadcast_with_retries(steem_client, post_kwargs, attempts=3):
    """Broadcasts a post with exponential backoff in case an RPC node hiccups."""
    last_err = None
    for attempt in range(1, attempts + 1):
        try:
            return steem_client.post(**post_kwargs)
        except Exception as err:
            last_err = err
            if attempt < attempts:
                wait_sec = 4 * attempt
                print(f"[RETRY] Broadcast attempt {attempt}/{attempts} failed ({err}). Retrying in {wait_sec}s...")
                time.sleep(wait_sec)
    raise last_err


# =========================================================================
# 3. MAIN EXECUTION
# =========================================================================
if __name__ == "__main__":
    try:
        print(f"[STEP 1/7] Loaded {len(POSTS_POOL)} unique posts across {len(PERSONAS)} personas.")
        print(f"[STEP 2/7] Connecting to Steem RPC nodes ({len(STEEM_NODES)} available)...")

        stm_reader = Steem(node=STEEM_NODES, timeout=15, num_retries=3)
        print(f"[STEEM] Connected to active RPC node: {stm_reader.rpc.url}")

        candidate_accounts = ACCOUNTS.copy()
        random.shuffle(candidate_accounts)
        print(f"[STEP 3/7] Evaluating candidate accounts in random order: {candidate_accounts}")

        selected_account = None
        selected_posting_key = None
        selected_rc = 0.0

        for acc_name in candidate_accounts:
            posting_key, expected_secret_name = get_posting_key_for_account(acc_name)
            if not posting_key:
                print(f"[ACCOUNT] Skipping @{acc_name}: missing GitHub secret '{expected_secret_name}'.")
                continue

            try:
                acc_info = Account(acc_name, blockchain_instance=stm_reader)
                rc_manabar = acc_info.get_rc_manabar()
                current_rc = (rc_manabar["current_mana"] / rc_manabar["max_mana"]) * 100
                print(f"[ACCOUNT] @{acc_name} -> RC: {current_rc:.2f}% (Minimum required: {MIN_RC_THRESHOLD:.2f}%)")

                if current_rc >= MIN_RC_THRESHOLD:
                    selected_account = acc_name
                    selected_posting_key = posting_key
                    selected_rc = current_rc
                    break
            except Exception as acc_err:
                print(f"[ACCOUNT] Error checking @{acc_name}: {acc_err}")

        if not selected_account or not selected_posting_key:
            print(f"[HALT] No eligible account found with RC >= {MIN_RC_THRESHOLD:.2f}% and valid key. Exiting cleanly.")
            sys.exit(0)

        persona_name = get_persona_for_account(selected_account)
        persona_cfg = PERSONAS[persona_name]
        print(f"[STEP 4/7] Authenticating @{selected_account} (Persona: {persona_name})...")
        stm = Steem(node=STEEM_NODES, keys=[selected_posting_key], timeout=15, num_retries=3)

        print(f"[STEP 5/7] Scanning up to {HISTORY_SCAN_LIMIT} recent posts per account to prevent duplicates...")
        used_titles, used_permlinks = get_used_posts_history(ACCOUNTS, stm, limit_per_account=HISTORY_SCAN_LIMIT)

        unused_posts = [p for p in POSTS_POOL if not is_post_used(p, used_titles, used_permlinks)]
        if not unused_posts:
            print("[HISTORY] Full pool exhausted; resetting pool.")
            unused_posts = POSTS_POOL

        # Prefer posts written for this account's persona; fall back to any unused post if exhausted
        persona_matches = [p for p in unused_posts if p.get("persona") == persona_name]
        pool_to_pick = persona_matches if persona_matches else unused_posts

        selected_post = random.choice(pool_to_pick)
        post_title = selected_post["heading"]
        print(f"[POST] Selected: '{post_title}' (Persona pool: {len(pool_to_pick)}, Total unused: {len(unused_posts)})")

        footer_attribution = ""
        if INCLUDE_FOOTER:
            footer_attribution = (
                f'<div class="pull-right">'
                f'<sub>Layout provided by <a href="{HOMMAGE_URL}">Steemit Enhancer hommage</a> by ayogom</sub>'
                f'</div>'
            )

        post_body = format_post_body(selected_post, persona_cfg["markdown_style"], footer_attribution)

        unique_communities = list(dict.fromkeys(TARGET_COMMUNITIES))
        target_community = random.choice(unique_communities)
        now_utc = datetime.datetime.now(datetime.timezone.utc)

        final_tags = build_unique_tags(target_community, selected_post["tags"], persona_cfg["tag_pool"])
        post_permlink = build_permlink(post_title, selected_post["tags"], persona_cfg["permlink_style"], now_utc)

        # Ensure generated permlink does not collide with an existing one on the account
        if post_permlink in used_permlinks:
            post_permlink = f"{post_permlink[:44]}-{uuid.uuid4().hex[:4]}"

        post_kwargs = {
            "title": post_title,
            "body": post_body,
            "author": selected_account,
            "permlink": post_permlink,
            "tags": final_tags,
            "parent_author": "",
            "parent_permlink": target_community,
            "json_metadata": {
                "tags": final_tags,
                "app": random.choice(APP_IDENTIFIERS),
                "format": "markdown",
            },
        }

        if selected_account.lower() != BENEFICIARY_ACCOUNT.lower():
            post_kwargs["beneficiaries"] = [
                {"account": BENEFICIARY_ACCOUNT, "weight": BENEFICIARY_WEIGHT}
            ]
            print(f"[REWARDS] Beneficiary set: 100% ({BENEFICIARY_WEIGHT}) -> @{BENEFICIARY_ACCOUNT}")

        print("[STEP 6/7] Broadcasting post to Steem blockchain...")
        print(f"          Author    : @{selected_account} ({persona_name}, RC: {selected_rc:.2f}%)")
        print(f"          Community : {target_community}")
        print(f"          Permlink  : {post_permlink}")
        print(f"          Tags      : {final_tags}")

        broadcast_with_retries(stm, post_kwargs, attempts=POST_RETRY_ATTEMPTS)

        print("[STEP 7/7] Published successfully!")
        print(f"[SUCCESS] View post: https://steemit.com/{target_community}/@{selected_account}/{post_permlink}")

    except Exception as e:
        print(f"[CRITICAL] Execution failed: {e}")
        sys.exit(1)
