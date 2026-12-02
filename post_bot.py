import datetime
import os
import random
import re
import time

from beem import Steem
from beem.account import Account

# =========================================================================
# STEP 0: GITHUB ACTIONS RUNTIME DELAY BUFFER
# =========================================================================
random_delay_seconds = random.randint(0, 90)
print(f"[BOOT] Initializing Multi-Account Steem History Bot...")
print(f"[DELAY] Sleeping {random_delay_seconds / 60:.1f} minutes ({random_delay_seconds}s) to stagger execution...")
time.sleep(random_delay_seconds)

# =========================================================================
# 1. CONFIGURATION
# =========================================================================
ACCOUNTS = ["kavii", "gikunju", "surya-mani", "aanya-divya"]

# Deduplicated community list (hive-150487 and hive-185836)
TARGET_COMMUNITIES = [
    "hive-150487",
    "hive-185836",
]

BASE_TAGS = ["history", "stories", "steemexclusive"]
MIN_RC_THRESHOLD = 90.0
BENEFICIARY_ACCOUNT = "blog.god"
BENEFICIARY_WEIGHT = 10000  # 10000 = 100.00% on Steem

HOMMAGE_URL = "https://chromewebstore.google.com/detail/empty-title/gepddagaajclednflogimfmpoejjkcnj"

STEEM_NODES = [
    "https://api.moecki.online",
    "https://api.campingclub.me",
    "https://api2.justyy.com",
    "https://api3.justyy.com",
    "https://steem-proxy.gikunju.workers.dev",
]

# =========================================================================
# 2. 150 SHORT HISTORICAL STORIES (HEADING, TOPIC TAG, NATURAL STORY)
# =========================================================================
HISTORICAL_STORIES = [
    # --- 1 to 25 ---
    {
        "heading": "The Lighthouse That Guided Ships by Fire and Mirrors",
        "tag": "alexandria",
        "story": (
            "Off the coast of Alexandria on the island of Pharos, builders stacked pale limestone blocks into a tower that sailors could spot long before the harbor came into view. "
            "At the top, workers kept a roaring fire fed with wood and oil while polished bronze mirrors angled the light across the water. "
            "For centuries it did more than keep ships off the rocks; it turned a tricky stretch of Mediterranean coastline into a busy crossroads where grain, glass, and letters changed hands every day."
        ),
    },
    {
        "heading": "A Clay Tablet Complaint That Outlived Its City",
        "tag": "mesopotamia",
        "story": (
            "Around 1750 BCE in southern Mesopotamia, a customer named Nanni pressed a wedge-shaped stylus into wet clay to complain about a botched copper delivery from a merchant named Ea-nasir. "
            "He argued that the ingots were substandard and that his messenger had been treated poorly on the road. "
            "Thousands of years later, archaeologists dug up the tablet in the ruins of Ur, turning an everyday business dispute into one of the clearest snapshots of ancient trade."
        ),
    },
    {
        "heading": "How Paper Changed Books in Tang China",
        "tag": "china",
        "story": (
            "Before paper became common, readers in China wrestled with heavy bundles of bamboo strips tied together with cord or expensive silk rolls that took ages to prepare. "
            "Using bark, hemp, and old rags beaten into pulp and dried on screens gave scribes a lighter, cheaper surface that folded neatly and traveled easily. "
            "Once paper spread through workshops and offices, records multiplied, exams grew more accessible, and ideas moved faster across regions."
        ),
    },
    {
        "heading": "The Cedar Ships of Byblos",
        "tag": "phoenicia",
        "story": (
            "Along the eastern shore of the Mediterranean, the port of Byblos became famous for shipping tall cedar logs down to Egypt where timber was scarce. "
            "Carpenters prized the wood for its straight grain, strength, and pleasant scent that kept insects away inside temples and royal boats. "
            "Those timber runs helped tie coastal cities into regular sea routes long before long-distance sailing became routine."
        ),
    },
    {
        "heading": "Running Relay Messages Across the Persian Road",
        "tag": "persia",
        "story": (
            "Across the vast stretch of the Achaemenid Empire, packed gravel roads linked satrap capitals from Sardis to Susa with posting stations spaced a day's ride apart. "
            "Fresh horses and riders waited at each stop so urgent dispatches could pass hand to hand without waiting for a single rider to rest. "
            "Herodotus marveled at how fast news moved along the route, comparing the couriers' pace to birds in flight."
        ),
    },
    {
        "heading": "The Water Clocks That Kept Quiet Time in Athens",
        "tag": "greece",
        "story": (
            "In Athenian law courts, speakers did not get to ramble until the magistrate lost patience; a water clock, or clepsydra, measured out their allotted minutes. "
            "Water dripped steadily from a marked vessel through a small opening at the bottom, letting clerks stop the flow when documents were read aloud. "
            "It was a simple trick of gravity and steady flow, yet it brought fairness and order to noisy public arguments."
        ),
    },
    {
        "heading": "Volcanic Ash Freezing a Busy Street in Pompeii",
        "tag": "pompeii",
        "story": (
            "In the late summer of 79 CE, Mount Vesuvius sent up a dark column of ash and pumice that buried the town of Pompeii in less than a day. "
            "Because the hot debris sealed streets, bakeries, and courtyards away from air and rain, everyday details stayed intact beneath the ground. "
            "Walk through the excavated lanes today and you can still see wagon ruts in the paving stones and faded wall notices advertising gladiator bouts."
        ),
    },
    {
        "heading": "The Iron Pillar That Barely Rusts in Delhi",
        "tag": "india",
        "story": (
            "Standing in the Qutb complex in Delhi is a seven-meter iron pillar forged during the Gupta era that has faced monsoon rain and heat for over fifteen centuries. "
            "Instead of flaking away into heavy rust, its surface formed a thin, protective layer of iron hydrogen phosphate aided by phosphorus in the smelting process and slag left in the metal. "
            "Early smiths did not use modern chemistry terms, yet their practical skill produced metal that still surprises visitors."
        ),
    },
    {
        "heading": "Silk, Spices, and Glass Along Desert Trails",
        "tag": "silkroad",
        "story": (
            "No single traveler walked the entire Silk Road in one sitting; goods passed through dozens of hands between Chang'an, Samarkand, and the Mediterranean ports. "
            "Caravans carried woven silk, jade, horses, glassware, and spices across mountain passes and oasis towns where languages mixed in crowded markets. "
            "Even when wars or weather slowed trade, stories, recipes, and craft techniques kept slipping across borders."
        ),
    },
    {
        "heading": "Monks Copying Manuscripts by Candlelight",
        "tag": "medieval",
        "story": (
            "In a quiet scriptorium during the Middle Ages, a scribe spent months bending over scraped calfskin parchment with a trimmed goose quill and oak-gall ink. "
            "One slip of the blade or a smudge of ink could ruin an entire page, so patience mattered just as much as neat lettering. "
            "Thanks to those slow, painstaking hours, works of history, poetry, and theology survived centuries when few copies existed."
        ),
    },
    {
        "heading": "Timbuktu's Libraries in the Sand",
        "tag": "mali",
        "story": (
            "By the fourteenth and fifteenth centuries, Timbuktu had grown into a lively center of learning where scholars copied and collected manuscripts on astronomy, law, medicine, and poetry. "
            "Families kept chests of handwritten pages in courtyard homes, passing books down from one generation to the next. "
            "When trouble threatened the region in later years, locals quietly hid thousands of manuscripts in trunks and cellars to keep them safe."
        ),
    },
    {
        "heading": "A Map Drawn for a Sultan on Gazelle Skin",
        "tag": "cartography",
        "story": (
            "In 1513, Ottoman admiral and mapmaker Piri Reis put together a detailed world chart on gazelle skin using earlier portolan charts and sea accounts. "
            "He drew compass lines radiating across the Atlantic and noted where information came from and where gaps remained. "
            "Though only a fragment of the map survives today, it shows how sailors pieced together fresh ocean news with older charts."
        ),
    },
    {
        "heading": "Movable Metal Type in Mainz",
        "tag": "printing",
        "story": (
            "Around 1450 in Mainz, Johannes Gutenberg combined a durable lead-tin-antimony alloy, an adjustable hand mold for casting crisp type, oil-based ink, and a screw press. "
            "Instead of carving a whole block for a single page, printers could rearrange individual letters for the next sheet and run off dozens of copies quickly. "
            "Books stopped being rare treasures locked in a few collections and started showing up in towns across Europe."
        ),
    },
    {
        "heading": "The Spice Islands That Drew Ships Across Oceans",
        "tag": "spices",
        "story": (
            "Tiny nutmeg and clove trees growing on a handful of volcanic islands in the Maluku archipelago once sparked global voyages and fierce rivalries. "
            "In colder climates, those spices were prized for flavoring food, preserving meat, and trading at huge markups once they reached Europe. "
            "Chasing a handful of fragrant seeds pushed navigators into unfamiliar waters and reshaped trade networks worldwide."
        ),
    },
    {
        "heading": "Stone Terraces Carved Into the Andes",
        "tag": "inca",
        "story": (
            "Farming steep mountain slopes in the Andes meant fighting thin soil, cold nights, and sudden downpours that could wash crops straight down a hillside. "
            "Inca engineers built wide stone-walled terraces filled with layered gravel and rich soil, creating flat steps that held moisture and moderated temperatures. "
            "Paired with careful canal systems, those mountain steps let communities grow potatoes, maize, and quinoa at high altitudes."
        ),
    },
    {
        "heading": "The First Printed Newspaper in Antwerp",
        "tag": "newspapers",
        "story": (
            "Before regular newspapers, people relied on town criers, posted sheets, or handwritten newsletters sent between merchants and diplomats. "
            "In the early seventeenth century, weekly news sheets began appearing on set days, gathering dispatches from different cities onto a single printed page. "
            "Readers could suddenly follow shipping news, wars, and court gossip on a predictable schedule."
        ),
    },
    {
        "heading": "Tulip Bulbs and Wild Prices in Amsterdam",
        "tag": "netherlands",
        "story": (
            "When tulips arrived in the Dutch Republic from the Ottoman world, growers fell in love with their bold colors and streaked petals. "
            "Demand for rare bulbs climbed so fast in the 1630s that traders bought and sold contracts for bulbs still sitting underground waiting for spring. "
            "When confidence suddenly cooled in early 1637, prices tumbled almost overnight, leaving a famous cautionary tale about market hype."
        ),
    },
    {
        "heading": "A Clockmaker's Quest to Solve Longitude",
        "tag": "navigation",
        "story": (
            "At sea, finding how far north or south you were was fairly straightforward with the stars or sun, but finding east or west meant knowing the exact time back home. "
            "Pendulum clocks swung wildly on rolling decks and lost accuracy in shifting temperatures and damp sea air. "
            "Yorkshire carpenter John Harrison spent decades building marine timekeepers that kept steady time at sea, making ocean navigation far safer."
        ),
    },
    {
        "heading": "Coffeehouses as Neighborhood Think Tanks",
        "tag": "coffee",
        "story": (
            "When dark, bitter coffee reached seventeenth-century London, coffeehouses quickly opened their doors for the price of a small cup. "
            "Patrons gathered around long tables to read news sheets, argue politics, talk marine insurance, and test out scientific ideas. "
            "Because a cup cost little and liquor stayed off the menu, people from many walks of life lingered and swapped news for hours."
        ),
    },
    {
        "heading": "Pumping Water Out of Deep Coal Mines",
        "tag": "steam",
        "story": (
            "As miners dug deeper for coal in Britain, groundwater kept flooding the shafts faster than horse-drawn buckets could haul it out. "
            "Early steam engines from Thomas Newcomen and later James Watt used steam and cooling to drive big pumps that kept workings dry. "
            "Cheap coal powered the pumps, and dry mines produced more coal, feeding a cycle that helped drive industrial change."
        ),
    },
    {
        "heading": "The Rosetta Stone's Three Scripts",
        "tag": "egypt",
        "story": (
            "French soldiers rebuilding a fort near Rashid in 1799 uncovered a broken slab of dark stone bearing the same royal decree in three scripts. "
            "Ancient Greek sat at the bottom alongside Egyptian hieroglyphs and demotic script, giving scholars a crucial starting point. "
            "By matching royal names like Ptolemy and Cleopatra across the texts, Jean-Francois Champollion helped crack the reading of hieroglyphs."
        ),
    },
    {
        "heading": "Tapping Out Messages Along Copper Wires",
        "tag": "telegraph",
        "story": (
            "Before the electric telegraph, a message from one city to another could only travel as fast as a horse, a train, or a semaphore arm on a hill. "
            "Sending short and long pulses of electricity down wire let operators spell out words across miles almost instantly. "
            "Suddenly railroad dispatchers could prevent head-on collisions, and newspapers printed news from distant towns the very next day."
        ),
    },
    {
        "heading": "Nightingale's Lanterns in Scutari",
        "tag": "nursing",
        "story": (
            "During the Crimean War in 1854, military hospitals across the Bosphorus at Scutari were overcrowded, filthy, and short on basic supplies. "
            "Florence Nightingale and her team of nurses set to work cleaning wards, organizing linen and food, and keeping careful records of illness and recovery. "
            "Her clear charts and relentless push for sanitation helped turn nursing into a respected profession and reshaped hospital care."
        ),
    },
    {
        "heading": "Laying Cable Beneath the Atlantic",
        "tag": "cables",
        "story": (
            "Linking Europe and North America by undersea telegraph cable took years of trial, broken lines, and heavy ships straining across rough water. "
            "An early cable in 1858 worked for only a few weeks before failing, leaving skeptics convinced the ocean floor was too harsh. "
            "When a stronger cable succeeded in 1866, messages that once took weeks by steamer crossed the ocean in minutes."
        ),
    },
    {
        "heading": "The Great Exhibition's Glass Palace",
        "tag": "london",
        "story": (
            "In 1851, London's Hyde Park hosted a massive glass-and-cast-iron hall built from prefabricated parts in just a few months. "
            "Inside, millions of visitors walked past steam engines, looms, telescopes, furniture, and crafts from dozens of countries. "
            "For many people seeing trains and industrial goods for the first time, the building itself felt like a glimpse into another era."
        ),
    },
    # --- 26 to 50 ---
    {
        "heading": "From Wet Glass Plates to Pocket Cameras",
        "tag": "photography",
        "story": (
            "Early photographers had to coat heavy glass plates right before taking a shot and develop them before the chemicals dried. "
            "Flexible roll film and simple box cameras changed the habit from a studio chore into something ordinary people could carry on trips. "
            "Family snapshots, street scenes, and travel photos began filling albums in ordinary homes rather than just formal portraits."
        ),
    },
    {
        "heading": "A Bicycle Boom That Changed Street Clothes",
        "tag": "bicycles",
        "story": (
            "Once safety bicycles with equal-sized wheels, chain drives, and air-filled rubber tires arrived in the late nineteenth century, riding became smooth and steady. "
            "Men and women alike rode out to parks and country roads for exercise and independence without waiting for a carriage timetable. "
            "Long, stiff skirts got caught in chains and spokes, helping push practical bloomers and looser outfits into everyday view."
        ),
    },
    {
        "heading": "Wireless Signals Reaching Ships at Sea",
        "tag": "radio",
        "story": (
            "Sending Morse code through the air without wires sounded like magic to sailors who had always relied on flags, flares, or whistles in fog. "
            "Shipboard wireless sets let captains send distress calls and receive weather reports hundreds of miles from land. "
            "Before long, radio waves were carrying voices and music into living rooms, turning a maritime tool into everyday entertainment."
        ),
    },
    {
        "heading": "Twelve Seconds Above Kitty Hawk",
        "tag": "aviation",
        "story": (
            "On a chilly December morning in 1903 on the sandy dunes near Kitty Hawk, Wilbur and Orville Wright took turns testing their motor-driven flyer. "
            "The first powered flight lasted just twelve seconds and covered little more than the wingspan of a modern airliner. "
            "It was brief and bumpy, yet it proved controlled, powered flight was possible and set off decades of rapid design."
        ),
    },
    {
        "heading": "Moldy Petri Dish to Life-Saving Medicine",
        "tag": "penicillin",
        "story": (
            "Returning to his lab in 1928, Alexander Fleming noticed a patch of blue-green mold on a culture dish where nearby bacteria had stopped growing. "
            "That accidental observation pointed to a natural substance that could fight infections that once turned minor cuts into deadly threats. "
            "Years later, chemists and wartime production teams scaled up penicillin so it could reach patients on a wide scale."
        ),
    },
    {
        "heading": "The Library That Saved Ancient Scrolls in a Villa",
        "tag": "herculaneum",
        "story": (
            "Buried beside Pompeii in 79 CE, a seaside villa at Herculaneum held hundreds of rolled papyrus scrolls carbonized by intense volcanic heat. "
            "Because the scrolls looked like brittle black lumps, early attempts to unroll them tore fragile text to pieces. "
            "Modern X-rays and imaging tools have slowly begun reading hidden words inside charred rolls without breaking them apart."
        ),
    },
    {
        "heading": "A Desert Well That Kept Caravans Alive",
        "tag": "caravans",
        "story": (
            "Across dry stretches of North Africa and the Arabian Peninsula, a single hidden well could decide whether a caravan made its next stage safely. "
            "Guides memorized rock shapes, wind-carved dunes, and star positions to hit water holes that looked invisible from a distance. "
            "Around those watering stops, merchants traded salt, gold, dates, and news before packing up before the midday heat."
        ),
    },
    {
        "heading": "Building Bridges Without Mortar in the Andes",
        "tag": "engineering",
        "story": (
            "Inca masons shaped granite and limestone blocks so carefully that stones locked together tightly without mortar to hold them in place. "
            "Slight inward tilts and rounded edges helped walls flex a little during earthquakes instead of cracking straight through. "
            "Many of those stone foundations still stand firm today, outlasting later walls built around them."
        ),
    },
    {
        "heading": "The First Subway Beneath London's Streets",
        "tag": "railways",
        "story": (
            "Horse-drawn omnibuses clogged nineteenth-century streets so badly that moving a few miles across London could take all afternoon. "
            "Opening the Metropolitan Railway in 1863 put passenger trains underground, letting commuters glide past traffic jams beneath the city. "
            "Early steam locomotives pumped smoke into tunnels, making electric traction a welcome relief when underground lines expanded."
        ),
    },
    {
        "heading": "Postage Stamps That Simplified Sending Letters",
        "tag": "postal",
        "story": (
            "Before adhesive postage stamps became standard in 1840, recipients often paid high fees based on distance and page count when a letter arrived. "
            "Putting a small gummed label on the envelope showed postage was already paid and made sorting mail much faster for clerks. "
            "Cheaper, predictable rates encouraged families, workers, and businesses to write letters far more often."
        ),
    },
    {
        "heading": "Glass Blowers of Murano Guarding Their Craft",
        "tag": "venice",
        "story": (
            "On the Venetian island of Murano, glassmakers shaped molten silica with blowpipes, jacks, and shears into clear goblets, mirrors, and colorful beads. "
            "Authorities moved furnaces to the island partly to cut down on city fires and partly to keep skilled techniques close to home. "
            "Even today, the rhythmic turn of a blowpipe and the quick snip of shears look much like workshops centuries ago."
        ),
    },
    {
        "heading": "How Canning Kept Sailors' Meals Safer",
        "tag": "food",
        "story": (
            "Long sea voyages once meant living on salted pork, hardtack biscuits, and dried beans that spoiled easily and left crews short on nutrients. "
            "Sealing food in airtight containers and heating it thoroughly slowed spoilage and gave travelers access to vegetables, stews, and fruit. "
            "First tested for military rations and expeditions, canned food soon made its way onto everyday pantry shelves."
        ),
    },
    {
        "heading": "A Tiny Transistor With a Giant Footprint",
        "tag": "electronics",
        "story": (
            "Bulky, hot vacuum tubes once powered radios and early computers, burning out often and eating up heavy electric current. "
            "In 1947 at Bell Labs, researchers demonstrated a solid-state transistor that could amplify and switch electrical signals in a tiny package. "
            "Shrinking that switching job down to microscopic silicon circuits laid the groundwork for portable radios, phones, and modern computers."
        ),
    },
    {
        "heading": "A Beeping Sphere Circling Earth in 1957",
        "tag": "space",
        "story": (
            "On October 4, 1957, Sputnik 1 entered orbit and sent out steady radio beeps that amateur operators and scientists picked up around the world. "
            "It was a small metal sphere with four antennas, yet its orbit showed that machines could circle the planet above the atmosphere. "
            "Within just over a decade, spaceflight went from a single radio beacon to humans walking on the Moon."
        ),
    },
    {
        "heading": "The Stone Circles of Senegambia",
        "tag": "senegambia",
        "story": (
            "Scattered across parts of Senegal and The Gambia stand hundreds of laterite stone circles and pillars carved centuries ago with striking precision. "
            "Workers quarried the stone, dressed the columns into neat shapes, and arranged them in deliberate rings and lines across open ground. "
            "Archaeological finds around the monuments point to skilled local societies and long-standing burial and ceremonial traditions."
        ),
    },
    {
        "heading": "Ice Harvesting From Frozen Northern Lakes",
        "tag": "ice",
        "story": (
            "Long before electric refrigerators hummed in kitchens, crews in cold northern winters sawed thick blocks of clear ice from frozen ponds and lakes. "
            "Workers stacked the blocks in insulated ice houses packed with sawdust so they would last through warm summer months. "
            "Ships carried cut ice down to warmer ports, cooling drinks, preserving fish, and changing everyday food storage."
        ),
    },
    {
        "heading": "Streetlamps Turning Night Into Strolling Hours",
        "tag": "lighting",
        "story": (
            "Before reliable street lighting, darkness fell hard on towns and cities, keeping most people indoors once the sun went down. "
            "First gas lamps and later electric street lights pushed back the dark along main avenues, bridges, and squares. "
            "Evening markets, theater crowds, and late walks became far more common once streets stayed lit after sunset."
        ),
    },
    {
        "heading": "The Quipu Strings That Tracked Inca Records",
        "tag": "andes",
        "story": (
            "Without a traditional written alphabet, Inca administrators kept detailed records using quipus—cords of cotton or camelid fiber hung from a main line. "
            "Different knot types, positions along a string, and cord colors recorded numbers, categories, and accounts across the empire. "
            "Trained specialists read the knots to track storehouses, tribute, and population tallies across rugged mountain provinces."
        ),
    },
    {
        "heading": "A Quiet Truce Along the Trenches in 1914",
        "tag": "truce",
        "story": (
            "By late December 1914, soldiers on the Western Front had spent months in muddy, cold trenches facing constant danger just yards apart. "
            "On Christmas Eve and Christmas Day in several sectors, singing drifted across no-man's-land and men stepped out to trade small gifts and kick a ball around. "
            "The informal truce faded quickly as orders returned, yet it remains one of the most talked-about pauses of the war."
        ),
    },
    {
        "heading": "Reading Braided Reed Maps in the Marshall Islands",
        "tag": "pacific",
        "story": (
            "Navigating across wide stretches of open Pacific ocean with tiny islands meant reading subtle swells long before land appeared on the horizon. "
            "Marshallese navigators built stick charts from palm ribs and shells to map how ocean swells bent and met around islands. "
            "Apprentices memorized the patterns on land and out at sea, feeling the boat's motion rather than staring at paper."
        ),
    },
    {
        "heading": "The First Cross-Country Drive by Automobile",
        "tag": "roadtrips",
        "story": (
            "In 1903, crossing the United States by car was no smooth highway cruise because paved roads were scarce outside major towns. "
            "Horatio Nelson Jackson, Sewall Crocker, and their dog Bud bumped across dirt ruts, mud, and mountain trails for more than two months. "
            "Flat tires, broken parts, and long detours were part of the trip, proving early cars could survive harsh ground."
        ),
    },
    {
        "heading": "Salt Mines That Preserved Ancient Tools",
        "tag": "mining",
        "story": (
            "Deep inside salt deposits such as those near Hallstatt in Austria, miners chipped away rock salt thousands of years ago using wooden picks and leather packs. "
            "The dry, salty air inside the tunnels kept organic materials from rotting the way they usually do in damp soil. "
            "Archaeologists have found leather shoes, wooden shovels, and wool scraps looking remarkably intact after ages underground."
        ),
    },
    {
        "heading": "The Great Fire That Rebuilt Chicago Taller",
        "tag": "chicago",
        "story": (
            "In October 1871, a fire swept through dry wooden buildings and crowded blocks of Chicago, leaving huge stretches of the city in ruins. "
            "As crews cleared the ashes and rebuilt, architects and builders leaned into fireproof materials, iron and steel framing, and passenger elevators. "
            "Out of the wreckage came a wave of taller commercial buildings that helped shape the modern skyline."
        ),
    },
    {
        "heading": "Carrier Pigeons Carrying Urgent Dispatches",
        "tag": "communications",
        "story": (
            "Homing pigeons have a remarkable knack for finding their way back to their home loft even when carried hundreds of miles away in a basket. "
            "Before field radios were lightweight or dependable everywhere, armies and news agencies strapped tiny messages to birds' legs. "
            "When wires were cut or terrain was rough, a bird flying low overhead often got word through when nothing else could."
        ),
    },
    {
        "heading": "A Small Coin With a Lion and Bull in Lydia",
        "tag": "coinage",
        "story": (
            "In ancient Lydia during the seventh century BCE, metalworkers struck small lumps of electrum—a natural mix of gold and silver—with stamped images. "
            "A government stamp on the metal gave merchants and shoppers a quick way to trust weight and value without weighing bits on a scale every time. "
            "That simple idea caught on fast in nearby trade centers and changed how everyday buying and selling worked."
        ),
    },
    # --- 51 to 75 ---
    {
        "heading": "Roman Concrete That Grew Stronger in Seawater",
        "tag": "rome",
        "story": (
            "Unlike modern concrete piers that erode after a few decades in saltwater, Roman harbor structures built from volcanic ash and lime have endured for two millennia. "
            "When seawater filtered into tiny cracks, it reacted with volcanic minerals to grow interlocking crystals that bound the masonry tighter together. "
            "Ancient builders discovered the recipe through coastal trial and error, leaving breakwaters that still calm Mediterranean waves."
        ),
    },
    {
        "heading": "The Antikythera Mechanism's Bronze Gears",
        "tag": "astronomy",
        "story": (
            "Pulled from a Roman-era shipwreck off a Greek island in 1901, a corroded lump of bronze turned out to contain dozens of finely cut interlocking gears. "
            "Turning a side crank rotated pointers that predicted eclipses, lunar phases, and the cycles of the ancient athletic games. "
            "Nothing else of comparable mechanical complexity appears in the historical record for more than a thousand years afterward."
        ),
    },
    {
        "heading": "Carving Churches Out of Solid Rock in Lalibela",
        "tag": "ethiopia",
        "story": (
            "In the highlands of Ethiopia during the twelfth and thirteenth centuries, stonecutters chiseled eleven monolithic churches straight down into volcanic tuff. "
            "Instead of stacking blocks upward, workers carved trenches around each block and hollowed out windows, pillars, and vaulted ceilings inside. "
            "Drainage channels cut into the rock still guide seasonal rainwater away from the sunken courtyards."
        ),
    },
    {
        "heading": "Windmills That Drained the Dutch Polders",
        "tag": "windmills",
        "story": (
            "Living below sea level in the Low Countries meant constantly fighting water seeping into low-lying fields and marshes. "
            "Engineers lined canals with rows of wooden windmills turning scoop wheels and Archimedes screws to lift water step by step into higher channels. "
            "Over generations, wind-driven pumps turned soggy peatlands into fertile farmland and dry ground for growing towns."
        ),
    },
    {
        "heading": "The Bamboo Suspension Bridge of Anlan",
        "tag": "sichuan",
        "story": (
            "Spanning the rushing Min River in Sichuan, the Anlan Bridge relied on thick cables twisted from split bamboo strips rather than iron chains. "
            "Wooden planks rested across the braided cables, swaying gently as farmers and pack animals crossed above the rapids. "
            "Local crews inspected and replaced worn bamboo sections every year, keeping a vital mountain crossing alive for centuries."
        ),
    },
    {
        "heading": "How Indigo Dye Colored Trade Across Continents",
        "tag": "textiles",
        "story": (
            "Extracting deep blue pigment from fermented indigo leaves required careful timing, alkaline vats, and exposure to open air. "
            "Cloth dipped into the greenish liquid emerged yellow-green before turning rich blue as oxygen hit the fibers. "
            "Compressed into hard cakes for easy shipping, natural indigo became one of the most sought-after dyes in global workshops."
        ),
    },
    {
        "heading": "Stepwells That Stored Monsoon Rain in Gujarat",
        "tag": "architecture",
        "story": (
            "In western India, where heavy monsoon rains lasted only a few months, builders dug deep stone-lined stepwells to capture groundwater year-round. "
            "Flights of symmetrical stairs descended several stories below ground, keeping the water cool and shaded from harsh sun. "
            "Travelers and villagers gathered along the carved galleries to draw water and escape the midday heat."
        ),
    },
    {
        "heading": "The First Inoculation Campaigns Against Smallpox",
        "tag": "medicine",
        "story": (
            "Long before modern vaccines, physicians in China, the Ottoman Empire, and West Africa practiced variolation to protect people from severe smallpox. "
            "By introducing a tiny amount of dried scab material into the skin or nose, patients usually experienced a mild illness and gained lasting immunity. "
            "Lady Mary Wortley Montagu helped bring the practice from Istanbul to London in the 1720s, paving the way for Edward Jenner's cowpox vaccine."
        ),
    },
    {
        "heading": "Polynesian Wayfinders Reading Stars and Swells",
        "tag": "polynesia",
        "story": (
            "Without compasses or metal instruments, Polynesian navigators sailed double-hulled canoes across thousands of miles of open Pacific Ocean. "
            "They memorized rising and setting star paths, watched seabird flight patterns at dawn and dusk, and read reflected clouds over distant lagoons. "
            "Generations of oral training turned the open ocean into a readable highway linking distant island chains."
        ),
    },
    {
        "heading": "The Chinampas Floating Gardens of Tenochtitlan",
        "tag": "aztec",
        "story": (
            "To feed a growing island capital in the middle of Lake Texcoco, Aztec farmers built rectangular garden beds anchored with willow trees and woven reeds. "
            "Layers of nutrient-rich lake mud and aquatic plants created fertile plots that stayed naturally watered from below. "
            "Harvesting several crops a year, chinampas produced maize, beans, squash, and flowers right beside the city's canals."
        ),
    },
    {
        "heading": "The Great Stink That Gave London Modern Sewers",
        "tag": "sanitation",
        "story": (
            "In the hot summer of 1858, untreated waste dumped into the River Thames produced a stench so overpowering that Parliament nearly abandoned its riverside chambers. "
            "The crisis finally pushed officials to fund civil engineer Joseph Bazalgette's massive network of brick intercepting sewers and pumping stations. "
            "Within a few years, cholera outbreaks dropped sharply and London gained an underground system still working today."
        ),
    },
    {
        "heading": "Samurai Armor Made From Lacquered Silk and Iron",
        "tag": "japan",
        "story": (
            "Instead of heavy solid steel plates that slowed movement, Japanese armorers laced hundreds of small iron and leather scales together with colorful silk cords. "
            "Coating the plates in multiple layers of tree-sap lacquer protected the metal from humid weather and rain. "
            "The flexible design let warriors draw bows and ride horses freely while absorbing sword blows."
        ),
    },
    {
        "heading": "The Underground Qanats of Ancient Iran",
        "tag": "water",
        "story": (
            "To bring snowmelt from mountain foothills across scorching desert plains without losing it to evaporation, Persian engineers dug gently sloping underground tunnels. "
            "Vertical shafts spaced every few dozen meters allowed workers to haul out excavated dirt and let fresh air into the tunnel. "
            "Gravity carried clean water for miles underground until it emerged in village fields and shaded gardens."
        ),
    },
    {
        "heading": "The Sewing Machine That Changed Home and Factory Work",
        "tag": "inventions",
        "story": (
            "Stitching a single men's shirt by hand once took up to fourteen hours of careful needlework. "
            "When Elias Howe and Isaac Singer perfected the lockstitch sewing machine in the mid-nineteenth century, stitch speeds jumped from forty to hundreds per minute. "
            "Ready-to-wear clothing became affordable for working families while reshaping garment workshops worldwide."
        ),
    },
    {
        "heading": "How the Potato Reshaped European Farming",
        "tag": "agriculture",
        "story": (
            "Originally domesticated by farmers in the Andes, the potato met suspicion when Spanish ships first brought tubers to Europe in the sixteenth century. "
            "Once growers realized potatoes yielded far more calories per acre than wheat or rye and survived poor weather underground, adoption took off. "
            "Steady harvests helped reduce famines and supported rapid population growth across northern Europe."
        ),
    },
    {
        "heading": "The Pony Express Riders Who Raced the Telegraph",
        "tag": "frontier",
        "story": (
            "For eighteen months in 1860 and 1861, young riders carried mail pouches across nearly two thousand miles between Missouri and California in ten days. "
            "Swapping horses every ten to fifteen miles at relay stations, they rode through blizzards, desert heat, and rocky mountain passes. "
            "As soon as the transcontinental telegraph line was completed in October 1861, messages crossed the country in seconds and the relay retired."
        ),
    },
    {
        "heading": "The Nabataean Cisterns Carved Into Petra's Cliffs",
        "tag": "petra",
        "story": (
            "In the arid sandstone canyons of southern Jordan, the Nabataeans turned rare flash floods into a dependable water supply for tens of thousands of residents. "
            "Ceramic pipes and rock-cut channels directed runoff from surrounding hills into plastered underground cisterns hidden from the desert sun. "
            "That hidden plumbing allowed Petra to flourish with fountains, gardens, and busy caravan markets."
        ),
    },
    {
        "heading": "The First Mechanical Typewriters With QWERTY Keys",
        "tag": "writing",
        "story": (
            "Early typewriters jammed easily when typists struck neighboring letter bars too quickly in succession. "
            "Christopher Latham Sholes rearranged common letter pairs across the keyboard so typebars approached the ribbon from opposite sides. "
            "The resulting QWERTY layout solved a nineteenth-century mechanical bottleneck and stayed with us into the touchscreen era."
        ),
    },
    {
        "heading": "Viking Sunstones and Navigating Cloudy Northern Seas",
        "tag": "vikings",
        "story": (
            "Sailing across the North Atlantic between Norway, Iceland, and Greenland meant dealing with weeks of dense fog and overcast skies. "
            "Medieval sagas mention a mysterious sunstone—likely transparent Iceland spar calcite—that splits sunlight into two beams. "
            "By rotating the crystal until both beams matched in brightness, navigators could pinpoint the hidden sun's direction even behind clouds."
        ),
    },
    {
        "heading": "The Erie Canal Turning New York Into a Trade Hub",
        "tag": "canals",
        "story": (
            "Before 1825, hauling a ton of freight overland from Buffalo to New York City cost a fortune and took weeks over muddy roads. "
            "Digging a 363-mile waterway with eighty-three stone locks connected the Great Lakes directly to the Hudson River. "
            "Shipping costs plunged by ninety percent almost overnight, turning New York Harbor into North America's busiest port."
        ),
    },
    {
        "heading": "How the Safety Match Ended Toxic Phosphorus Factories",
        "tag": "chemistry",
        "story": (
            "Early friction matches made with white phosphorus ignited easily on any rough surface, causing accidental fires and severe bone disease among factory workers. "
            "In 1855, Swedish inventor Johan Edvard Lundstrom separated the reactive chemicals, placing red phosphorus on the box strip and safer compounds on the match head. "
            "Matches would only strike against their own box, making pockets and workplaces dramatically safer."
        ),
    },
    {
        "heading": "The Great Zimbabwe Stone Enclosures",
        "tag": "zimbabwe",
        "story": (
            "Between the eleventh and fifteenth centuries, builders in southern Africa raised towering granite walls up to eleven meters high without using any mortar. "
            "Workers heated granite boulders with fire and cooled them with water so the rock split into neat, uniform blocks. "
            "From this hilltop capital, traders linked interior gold and ivory routes with Swahili merchants on the Indian Ocean coast."
        ),
    },
    {
        "heading": "The First Weather Maps Printed in Daily Newspapers",
        "tag": "weather",
        "story": (
            "In 1861, British naval officer Robert FitzRoy began publishing daily weather forecasts in The Times after gathering telegraph reports from coastal stations. "
            "By comparing barometric pressure and wind direction across dozens of ports at the same hour, storms could be spotted before they hit harbor. "
            "Fishermen and ship captains gained precious hours to stay in port when gales approached."
        ),
    },
    {
        "heading": "The Bronze Horses of St. Mark's Long Journey",
        "tag": "artifacts",
        "story": (
            "Cast in antiquity with mercury-gilded copper, four life-sized bronze horses stood for centuries above the Hippodrome in Constantinople. "
            "Crusaders carried them to Venice in 1204, Napoleon hauled them to Paris in 1797, and workers hid them in vaults during both World Wars. "
            "Today the originals rest safely indoors while exact replicas overlook St. Mark's Square."
        ),
    },
    {
        "heading": "How Aspirin Went From Willow Bark to Medicine Cabinets",
        "tag": "pharmacy",
        "story": (
            "For thousands of years, healers brewed willow bark tea to ease fevers and joint pain, though the bitter extract often upset patients' stomachs. "
            "In 1897, chemist Felix Hoffmann synthesized a stable, gentler form called acetylsalicylic acid in a German laboratory. "
            "Packaged as a simple white tablet, aspirin quickly became one of the most widely used remedies in the world."
        ),
    },
    # --- 76 to 100 ---
    {
        "heading": "The Terracotta Army Guarding Qin Shi Huang's Tomb",
        "tag": "xian",
        "story": (
            "In 1974, farmers digging a well near Xi'an uncovered fragments of life-sized clay soldiers buried in underground pits for over two thousand years. "
            "Artisans had assembled thousands of warriors, horses, and chariots using modular clay molds, giving each figure distinct facial features and hairstyles. "
            "Originally painted in bright mineral pigments, the silent ranks stood in battle formation facing east."
        ),
    },
    {
        "heading": "Standard Time Zones Created for Train Schedules",
        "tag": "time",
        "story": (
            "In the mid-nineteenth century, almost every town set its clocks by local noon, meaning a traveler crossing a single country faced dozens of slightly different times. "
            "As express trains grew faster, conflicting local timetables caused confusion and dangerous scheduling errors on single tracks. "
            "In November 1883, railroads adopted standardized hourly time zones, synchronizing clocks across entire continents."
        ),
    },
    {
        "heading": "The Gutenberg Bible's Hand-Painted Margins",
        "tag": "books",
        "story": (
            "Although Johannes Gutenberg printed the text of his famous 42-line Bible with movable metal type, he left blank spaces around the columns for traditional illuminators. "
            "Buyers hired local artists to paint colorful floral borders, gold leaf initials, and chapter headings by hand. "
            "As a result, every surviving copy blends mechanical precision with one-of-a-kind medieval artistry."
        ),
    },
    {
        "heading": "How Refrigerated Ships Carried Meat Across the Equator",
        "tag": "shipping",
        "story": (
            "In 1882, the sailing ship Dunedin left New Zealand fitted with a coal-powered compression freezer packed with thousands of sheep carcasses. "
            "During the ninety-eight-day voyage through the tropics, the crew even crawled inside air ducts to chip away ice blockages by hand. "
            "The cargo arrived in London in prime condition, launching global cold-chain food shipping."
        ),
    },
    {
        "heading": "The Clay Pipes of the Anasazi Cliff Dwellings",
        "tag": "mesa",
        "story": (
            "Tucked beneath overhanging sandstone cliffs at Mesa Verde, Ancestral Puebloan builders constructed multi-story stone villages sheltered from snow and summer sun. "
            "Using shaped sandstone blocks and mud mortar, families climbed wooden ladders between terraced rooftops and underground ceremonial kivas. "
            "Cool winter air stayed out while the low winter sun warmed the stone alcoves naturally."
        ),
    },
    {
        "heading": "The First Elevator With a Safety Brake",
        "tag": "skyscrapers",
        "story": (
            "Early steam hoists were used mainly for freight because passengers feared plummeting if the lifting rope snapped. "
            "At the 1854 New York World's Fair, Elisha Otis stood on an open platform high above the crowd and ordered an assistant to cut the rope with an axe. "
            "His spring-loaded ratchet snapped into the guide rails after falling just inches, making tall buildings practical."
        ),
    },
    {
        "heading": "How Salt Cod Fueled Atlantic Voyages",
        "tag": "fisheries",
        "story": (
            "Long before refrigeration, salting and air-drying Atlantic cod turned perishable fish into lightweight planks that kept for years without spoiling. "
            "Basque, Portuguese, and English fishermen crossed the ocean each summer to harvest rich fishing banks off Newfoundland. "
            "Soaked in water before cooking, salt cod became a staple protein on ships and in kitchens from Europe to the Caribbean."
        ),
    },
    {
        "heading": "The Royal Road of the Inca Runners",
        "tag": "chasqui",
        "story": (
            "Stretching over twenty-five thousand miles through mountains, deserts, and cloud forests, the Inca road system relied on stone steps and woven grass suspension bridges. "
            "Relay runners called chasquis waited at small roadside huts, sprinting full speed to hand off knotted quipus and spoken messages. "
            "Fresh fish from the Pacific coast could reach the highland capital of Cusco within two days."
        ),
    },
    {
        "heading": "The Invention of Braille by a Teenage Student",
        "tag": "accessibility",
        "story": (
            "Blinded in a childhood workshop accident, fifteen-year-old Louis Braille adapted a bulky military night-writing code into a compact six-dot tactile cell in 1824. "
            "Each fingertip could read an entire letter or musical note in a single touch without sliding back and forth. "
            "Printed on heavy paper, Braille opened libraries, sheet music, and higher education to blind readers worldwide."
        ),
    },
    {
        "heading": "The Amber Room and Baltic Resin Trade",
        "tag": "baltic",
        "story": (
            "Washed ashore along the Baltic coast after winter storms, golden fossilized tree resin called amber was prized from ancient Rome to northern Europe. "
            "Lightweight, warm to the touch, and easy to carve, amber beads traveled south along river routes in exchange for bronze and glassware. "
            "Centuries later, Prussian artisans crafted entire wall panels of mosaic amber that became legendary across Europe."
        ),
    },
    {
        "heading": "How the Plimsoll Line Stopped Overloaded Ships",
        "tag": "maritime",
        "story": (
            "In the nineteenth century, unscrupulous shipowners sometimes overloaded insured vessels until their decks sat dangerously low in rough seas. "
            "British reformer Samuel Plimsoll campaigned for a mandatory load-line circle painted on every hull showing the safe maximum depth in different waters. "
            "Dock inspectors could spot an overloaded ship at a glance, saving thousands of sailors' lives."
        ),
    },
    {
        "heading": "The Ancient Observatory of Jantar Mantar in Jaipur",
        "tag": "jaipur",
        "story": (
            "In the early eighteenth century, Maharaja Sawai Jai Singh II built a collection of giant masonry astronomical instruments in Jaipur. "
            "The stone sundial's triangular gnomon rises twenty-seven meters high, casting a shadow that moves roughly a millimeter per second. "
            "Architects chose marble and plaster curves so scholars could measure star positions and local time with remarkable accuracy."
        ),
    },
    {
        "heading": "The First Transcontinental Railroad Spike at Promontory",
        "tag": "trains",
        "story": (
            "Before 1869, traveling from New York to San Francisco meant either a six-month wagon trek across plains and mountains or a perilous sea voyage around South America. "
            "Thousands of workers laid iron rails across deserts and blasted tunnels through the Sierra Nevada granite to join East and West. "
            "Once the tracks met in Utah, the coast-to-coast journey dropped from months to less than a week."
        ),
    },
    {
        "heading": "How Soap Moved From Artisans to Everyday Homes",
        "tag": "hygiene",
        "story": (
            "Boiling animal fats or olive oil with wood-ash lye produced soap for centuries, though high taxes and small-scale production once kept it expensive. "
            "When Nicolas Leblanc discovered how to manufacture cheap soda ash from common salt in 1791, soapmaking scaled up rapidly. "
            "Affordable bars of soap transformed household cleanliness and public health throughout the nineteenth century."
        ),
    },
    {
        "heading": "The Wooden Stave Churches of Medieval Norway",
        "tag": "norway",
        "story": (
            "Built from resin-rich pine timbers around the twelfth century, Norway's stave churches used interlocking wooden posts and beams without a single iron nail. "
            "Steep shingled roofs shed heavy winter snow while pine tar coatings protected the wood from rot and damp winds. "
            "Carved dragons and swirling vine patterns along the doorways echoed earlier Viking shipbuilding traditions."
        ),
    },
    {
        "heading": "The First Canned Condensed Milk for Long Journeys",
        "tag": "dairy",
        "story": (
            "Fresh milk spoiled within hours in warm weather, often carrying bacteria before pasteurization became widespread. "
            "In the 1850s, Gail Borden used a vacuum pan to evaporate water from milk at low heat and sealed it with sugar in tin cans. "
            "Condensed milk kept fresh for months without ice, becoming a staple for explorers, soldiers, and frontier families."
        ),
    },
    {
        "heading": "The Silk Reeling Machines of Edo Japan",
        "tag": "silk",
        "story": (
            "Unwinding continuous filaments from delicate silkworm cocoons required hot water basins and steady hand-cranked reels to keep threads from snapping. "
            "Village workshops refined wooden gearing that twisted multiple strands together into uniform raw silk thread. "
            "High-quality Japanese silk soon became a cornerstone of international textile trade."
        ),
    },
    {
        "heading": "How the Barometer Turned Sailors Into Weather Watchers",
        "tag": "science",
        "story": (
            "In 1643, Evangelista Torricelli inverted a glass tube filled with mercury into a dish and noticed the column height shifted with the surrounding air pressure. "
            "A sudden drop in the mercury warned that low-pressure storm systems were approaching long before dark clouds appeared. "
            "Compact marine barometers soon became standard equipment in every captain's cabin."
        ),
    },
    {
        "heading": "The Mud-Brick Mosque of Djenne",
        "tag": "architecture",
        "story": (
            "Rising above the floodplain of the Bani River in Mali, the Great Mosque of Djenne is built from sun-baked earth bricks coated in smooth mud plaster. "
            "Bundles of palm wood sticks jutting from the walls act both as decorative beams and built-in scaffolding for annual repairs. "
            "Each spring, the entire community gathers for a lively festival to replaster the walls before seasonal rains arrive."
        ),
    },
    {
        "heading": "The First Traffic Lights Controlled by Gas and Police",
        "tag": "cities",
        "story": (
            "Before automobiles even existed, horse-drawn carriages and pedestrians tangled dangerously outside London's Houses of Parliament. "
            "In 1868, railway engineer John Peake Knight installed a revolving gas-lit signal with red and green lamps operated by a constable. "
            "Though a gas leak cut that early experiment short, electric three-color signals returned decades later to tame growing motor traffic."
        ),
    },
    {
        "heading": "How Aluminum Went From Pricier Than Gold to Kitchen Foil",
        "tag": "metals",
        "story": (
            "Although aluminum is abundant in Earth's crust, separating it from bauxite ore in the mid-1800s was so difficult that Emperor Napoleon III served prized guests on aluminum plates. "
            "In 1886, Charles Martin Hall and Paul Heroult independently discovered how to dissolve aluminum oxide in molten cryolite and pass an electric current through it. "
            "Production costs plummeted, turning a rare luxury metal into aircraft frames, cans, and everyday cookware."
        ),
    },
    {
        "heading": "The Library of Ashurbanipal's Clay Catalog",
        "tag": "assyria",
        "story": (
            "In seventh-century BCE Nineveh, King Ashurbanipal dispatched scribes across Mesopotamia to collect and copy tens of thousands of clay tablets. "
            "Librarians stamped tablets with ownership marks, organized them by subject on wooden shelves, and kept clay catalogs listing titles and shelf locations. "
            "When Nineveh burned, the intense heat baked the clay tablets hard, preserving the Epic of Gilgamesh for modern readers."
        ),
    },
    {
        "heading": "The First Submersible Mail Delivered by Rocket and Submarine",
        "tag": "postal",
        "story": (
            "Across the nineteenth and twentieth centuries, postal services experimented with pneumatic tubes under city streets to shoot brass canisters of letters at thirty miles an hour. "
            "Paris, London, and New York built miles of underground brass piping linking main post offices and telegraph hubs. "
            "Urgent telegrams and express letters zipped beneath traffic jams within minutes."
        ),
    },
    {
        "heading": "How the Sewing Needle Evolved From Bone to Steel",
        "tag": "crafts",
        "story": (
            "Ice Age tailors carved fine sewing needles from bird bones and reindeer antlers, drilling tiny eyes with sharp flint points to stitch fitted fur clothing. "
            "Thousands of years later, high-carbon steel wire drawn through progressive dies produced smooth, rust-resistant needles that glided cleanly through woven cloth. "
            "That small tool made tailored garments, sails, and sturdy leatherwork possible across every era."
        ),
    },
    {
        "heading": "The First Public Libraries Funded by Penny Taxes",
        "tag": "libraries",
        "story": (
            "Until the mid-nineteenth century, borrowing books usually required paying annual fees to private subscription libraries out of reach for factory workers. "
            "Britain's Public Libraries Act of 1850 allowed towns to levy a small local tax to open free reading rooms stocked with books and newspapers. "
            "Evening classes and quiet study tables soon turned local libraries into community hubs for self-education."
        ),
    },
    # --- 101 to 125 ---
    {
        "heading": "The Obsidian Blades of Ancient Mesoamerica",
        "tag": "mesoamerica",
        "story": (
            "Volcanic glass known as obsidian fractures along natural molecular planes to produce edges far sharper than surgical steel. "
            "Skilled knappers in ancient Mexico pressed wooden tools against prepared obsidian cores to flake off razor-sharp prismatic blades in seconds. "
            "Traders carried obsidian cores across hundreds of miles to towns far from volcanic highlands."
        ),
    },
    {
        "heading": "How Pasteurization Made Milk and Wine Safer",
        "tag": "biology",
        "story": (
            "In the 1860s, French winemakers asked Louis Pasteur why barrels of wine frequently turned sour during transport. "
            "Peering through his microscope, Pasteur spotted unwanted microbes and found that heating the liquid briefly to around 60 degrees Celsius killed them without ruining flavor. "
            "Applied later to milk, pasteurization dramatically reduced foodborne illness in growing cities."
        ),
    },
    {
        "heading": "The Floating Markets of Ayutthaya",
        "tag": "thailand",
        "story": (
            "Surrounded by three rivers and criss-crossed by canals, the historic Siamese capital of Ayutthaya moved almost entirely by boat. "
            "Merchants paddled wooden sampans piled with tropical fruit, pottery, spices, and woven silk right up to waterfront homes and temples. "
            "Foreign envoys visiting in the seventeenth century marveled at a bustling metropolis where waterways served as avenues."
        ),
    },
    {
        "heading": "The First X-Ray Image of a Hand in 1895",
        "tag": "physics",
        "story": (
            "Experimenting with cathode-ray tubes in a darkened German lab in November 1895, Wilhelm Roentgen noticed a nearby fluorescent screen glowing through black cardboard. "
            "When he asked his wife Anna Bertha to hold her hand over a photographic plate, the resulting image clearly revealed her bones and wedding ring. "
            "Within weeks, surgeons around the world were using X-rays to locate bullets and set broken bones."
        ),
    },
    {
        "heading": "The Stone Moai Walking Across Easter Island",
        "tag": "rapanui",
        "story": (
            "Carved from volcanic tuff quarries on Rapa Nui, hundreds of giant monolithic statues weighing dozens of tons were transported miles to coastal platforms. "
            "Oral traditions say the statues walked, and modern experiments showed teams using ropes could rock the wide-based figures side to side like a refrigerator. "
            "Carefully balanced centers of gravity helped crews advance the giants step by step along prepared roads."
        ),
    },
    {
        "heading": "How the Zip Fastener Replaced Rows of Tiny Buttons",
        "tag": "fashion",
        "story": (
            "Fastening high-top boots and winter coats in the nineteenth century meant looping dozens of small buttons with a metal buttonhook every morning. "
            "Swedish-American engineer Gideon Sundback perfected interlocking metal teeth operated by a sliding pull tab in 1913. "
            "First adopted for rubber galoshes and flight suits, the zipper soon simplified everyday jackets, bags, and trousers."
        ),
    },
    {
        "heading": "The Grand Canal Linking Northern and Southern China",
        "tag": "china",
        "story": (
            "Stretching more than a thousand miles between Hangzhou and Beijing, the Grand Canal connected China's major river systems into a single inland waterway. "
            "Engineers invented pound locks with double gates in the tenth century to raise and lower grain barges safely across elevation changes. "
            "Steady barge traffic supplied northern capitals with rice, timber, and silk for over a millennium."
        ),
    },
    {
        "heading": "The First Underwater Diving Bells",
        "tag": "diving",
        "story": (
            "Long before compressed scuba tanks existed, salvage crews lowered heavy open-bottomed wooden or bronze bells weighted with lead into harbors. "
            "Trapped air inside the bell stayed compressed by water pressure, giving divers an underwater air pocket to breathe while recovering sunken cargo. "
            "In 1690, astronomer Edmond Halley improved the design by sending down weighted barrels of fresh air through leather hoses."
        ),
    },
    {
        "heading": "How Cork Stoppers Changed Bottled Wine",
        "tag": "winemaking",
        "story": (
            "Ancient winemakers sealed clay amphorae with pitch, wax, or oil-soaked rags that still let air seep in and turn wine to vinegar over time. "
            "Pairing tapered bark plugs from Mediterranean cork oaks with thick glass bottles in the seventeenth century created an airtight, elastic seal. "
            "For the first time, fine wines could age gracefully in cellars for decades."
        ),
    },
    {
        "heading": "The Copper Scroll of Qumran",
        "tag": "archaeology",
        "story": (
            "Unlike the parchment and papyrus texts found among the Dead Sea Scrolls, one unusual scroll discovered in 1952 was hammered onto thin sheets of pure copper. "
            "Because two millennia of oxidation had made the metal too brittle to unroll, engineers built a delicate circular saw to slice it into strips. "
            "Once deciphered, the hammered Hebrew text listed sixty-four hidden caches of gold and silver."
        ),
    },
    {
        "heading": "The First Mechanical Calculators Built With Brass Gears",
        "tag": "computing",
        "story": (
            "To help his father tally tax figures in 1642, nineteen-year-old Blaise Pascal built a compact brass box operated by spoked dials. "
            "Whenever a dial passed nine, an internal weighted ratchet tripped the next wheel forward by one digit automatically. "
            "Though expensive to craft by hand, Pascal's machine proved arithmetic could be mechanized."
        ),
    },
    {
        "heading": "How Vulcanized Rubber Turned Sticky Sap Into Tires",
        "tag": "materials",
        "story": (
            "Natural rubber coats and boots made in the early 1800s melted into sticky tar in summer heat and cracked stiffly in winter frost. "
            "In 1839, Charles Goodyear accidentally dropped a mixture of rubber and sulfur onto a hot stove and found it charred into tough, flexible leather-like material. "
            "Vulcanization made waterproof seals, conveyor belts, and pneumatic tires dependable in any climate."
        ),
    },
    {
        "heading": "The Wooden Wind-Up Clocks of Medieval Cathedrals",
        "tag": "clocks",
        "story": (
            "Before pendulum clocks arrived, early fourteenth-century tower clocks used falling stone weights and a swinging horizontal bar called a verge-and-foliot escapement. "
            "Many had no clock faces at all; instead, iron hammers struck giant bells on the hour so farmers and merchants heard the time across town. "
            "The word clock itself grew from medieval terms for bell."
        ),
    },
    {
        "heading": "The First Maps Drawn With Contour Lines",
        "tag": "mapping",
        "story": (
            "Early mapmakers drew mountains as tiny shaded molehills, giving hikers and engineers almost no clue about actual steepness or elevation. "
            "In 1774, mathematician Charles Hutton measured gravitational pull around Scotland's Schiehallion mountain and connected points of equal height on his survey map. "
            "Those nested contour lines became the universal language of topographic maps."
        ),
    },
    {
        "heading": "How the Electric Iron Replaced Stove-Heated Flatirons",
        "tag": "home",
        "story": (
            "Pressing clothes in the nineteenth century meant heating heavy cast-iron wedges on a wood stove, wiping off soot, and swapping irons every few minutes as they cooled. "
            "Henry Seeley patented an electric flatiron in 1882 using an internal carbon arc, later improved with safe resistance heating coils. "
            "Once homes wired up for electricity, laundry day grew cleaner, cooler, and far faster."
        ),
    },
    {
        "heading": "The Ancient Glass Mirrors Backed With Tin and Mercury",
        "tag": "mirrors",
        "story": (
            "For most of history, looking at your reflection meant peering into polished bronze, silver, or dark obsidian stone that dulled quickly in damp air. "
            "Sixteenth-century Venetian glassmakers perfected coating flat crystal glass with a thin amalgam of tin and mercury, creating bright, distortion-free reflections. "
            "Venetian mirrors became prized diplomatic gifts across royal courts."
        ),
    },
    {
        "heading": "The First Underground Oil Wells in Pennsylvania",
        "tag": "energy",
        "story": (
            "As whale populations declined in the mid-1800s, lamp oil grew scarce and expensive for households reading after dark. "
            "In August 1859, Edwin Drake used a steam-powered drill rig near Titusville, Pennsylvania, striking liquid petroleum at sixty-nine feet. "
            "Refined into clean-burning kerosene, drilled oil lit millions of lamps and sparked modern energy industries."
        ),
    },
    {
        "heading": "The Swahili Coral-Stone Towns of Kilwa Kisiwani",
        "tag": "swahili",
        "story": (
            "On an island off the coast of Tanzania, Swahili builders quarried living coral from reefs while it was still soft enough to shape easily. "
            "Once exposed to air, the coral blocks hardened into durable white stone used for mosques, palaces, and arched trading warehouses. "
            "Timed to seasonal monsoon winds, dhows sailed between Kilwa, Arabia, and India carrying gold, ivory, porcelain, and cloth."
        ),
    },
    {
        "heading": "How Reinforced Concrete Built Arch Bridges and Domes",
        "tag": "construction",
        "story": (
            "Plain concrete handles heavy downward compression well, yet it cracks easily when stretched or bent across wide spans. "
            "In the 1860s, French gardener Joseph Monier embedded iron wire mesh inside concrete planters, discovering the steel carried tension while concrete resisted crushing. "
            "Reinforced concrete quickly transformed bridges, warehouses, and curved stadium roofs."
        ),
    },
    {
        "heading": "The First Aerial Photographs Taken From a Hot Air Balloon",
        "tag": "balloons",
        "story": (
            "In 1858, French photographer Gaspard-Felix Tournachon—known as Nadar—lifted a bulky wet-plate camera and darkroom tent into a tethered balloon above Paris. "
            "After overcoming coal gas fumes that ruined his first plates, he captured the first clear bird's-eye view of rooftops and avenues below. "
            "City planners and mapmakers immediately saw the value of looking straight down from the sky."
        ),
    },
    {
        "heading": "The Bronze Drums of the Dong Son Culture",
        "tag": "vietnam",
        "story": (
            "Over two thousand years ago in northern Vietnam's Red River Valley, master bronze casters produced large ceremonial drums using lost-wax molds. "
            "Their flat tops featured intricate geometric stars, flying birds, feathered dancers, and river boats cast in crisp relief. "
            "Traded across Southeast Asia, the resonant drums marked harvests, festivals, and community gatherings."
        ),
    },
    {
        "heading": "How the Microscope Revealed a Hidden Drop of Water",
        "tag": "microscopy",
        "story": (
            "Grinding tiny glass lenses no bigger than a pinhead in his Dutch drapery shop, Antonie van Leeuwenhoek built single-lens microscopes capable of magnifying over two hundred times. "
            "In 1674, he examined a drop of pond water and sketched tiny swimming organisms he called animalcules. "
            "His letters to London's Royal Society opened an unseen microscopic world to science."
        ),
    },
    {
        "heading": "The First Lifeboats Built With Cork and Air Chambers",
        "tag": "rescues",
        "story": (
            "Rowing out into winter surf to rescue shipwrecked crews once meant risking open wooden boats that swamped easily in heavy breakers. "
            "In 1789, boatbuilder Henry Greathead designed a curved, double-ended rescue boat lined with thick cork belts that stayed afloat even when filled with water. "
            "Stationed along stormy coasts, unsinkable lifeboats saved hundreds of mariners."
        ),
    },
    {
        "heading": "The Ivory Trade and Carved Chess Pieces of Lewis",
        "tag": "chess",
        "story": (
            "Discovered buried in a sandbank on Scotland's Isle of Lewis in 1831, ninety-three medieval chess pieces were carved mostly from walrus tusks. "
            "Crafted in twelfth-century Norway, the expressive kings, queens, and wide-eyed berserker rooks biting their shields show how popular chess had become across northern Europe. "
            "Traces of red stain suggest the opposing sides were originally red and white rather than black and white."
        ),
    },
    {
        "heading": "How the Dishwasher Started With Chipped Fine China",
        "tag": "inventions",
        "story": (
            "Frustrated that servants kept chipping her heirloom porcelain while washing up after dinner parties, Josephine Cochrane designed a mechanical dishwashing rack in 1886. "
            "Wire compartments held plates securely while a motor pumped hot soapy water through spinning copper jets. "
            "Hotels and restaurants snapped up the machine first before smaller versions reached family kitchens."
        ),
    },
    # --- 126 to 150 ---
    {
        "heading": "The Ancient Papyrus Boats That Crossed Rivers and Seas",
        "tag": "boats",
        "story": (
            "Along the Nile marshes and Lake Titicaca, boatbuilders harvested tall triangular reeds, dried them in bundles, and lashed them tightly into curved hulls. "
            "Trapped air inside the hollow reed stalks gave the boats natural buoyancy even without wooden planks. "
            "Lightweight and easy to repair on any riverbank, reed craft carried fishermen and cargo for millennia."
        ),
    },
    {
        "heading": "The First Braille-Like Raised Maps for Blind Travelers",
        "tag": "geography",
        "story": (
            "In the 1830s, Samuel Gridley Howe pressed thick damp paper over carved wooden relief blocks to emboss raised coastlines, rivers, and borders. "
            "Students traced mountain ranges and city dots with their fingertips, building mental maps of continents without seeing ink. "
            "Tactile atlases quickly became prized tools in schools for the blind."
        ),
    },
    {
        "heading": "How the Thermos Flask Began in a Cryogenics Lab",
        "tag": "physics",
        "story": (
            "To keep liquefied gases cold during low-temperature experiments in 1892, Scottish physicist James Dewar nested one glass flask inside another and pumped the air out between them. "
            "Without air molecules to carry heat across the gap, liquids stayed hot or cold for hours. "
            "German glassblowers soon added a protective metal casing, turning Dewar's lab flask into the everyday Thermos."
        ),
    },
    {
        "heading": "The Stone Aqueducts That Fed Roman Bathhouses",
        "tag": "engineering",
        "story": (
            "Roman surveyors used water-filled leveling tools called chorobates to maintain a steady downward slope of just a few inches per hundred yards across miles of hills and valleys. "
            "Arched stone bridges carried channels across river gorges while lead and clay pipes distributed pressurized water to public fountains. "
            "Constant flow kept city fountains splashing day and night."
        ),
    },
    {
        "heading": "The First Ballpoint Pens Tested by High-Altitude Pilots",
        "tag": "pens",
        "story": (
            "Fountain pens leaked badly in unpressurized airplane cockpits during the 1940s because falling air pressure forced liquid ink out of the nib. "
            "Hungarian journalist Laszlo Biro paired thick, quick-drying paste ink with a tiny rotating metal socket at the tip. "
            "Aircrews loved that the pen wrote cleanly at any altitude without smudging flight logs."
        ),
    },
    {
        "heading": "The Wooden Printing Blocks of Korean Tripitaka",
        "tag": "korea",
        "story": (
            "In the thirteenth century, Korean artisans spent sixteen years carving over eighty-one thousand birchwood printing blocks containing Buddhist scriptures. "
            "Workers soaked the wood in seawater for three years, boiled it in salt water, and dried it in the shade so the blocks would never warp or crack. "
            "Stored in ventilated timber halls at Haeinsa Temple, the complete set survives in crisp condition today."
        ),
    },
    {
        "heading": "How the Seismoscope Detected Distant Earthquakes in Han China",
        "tag": "seismology",
        "story": (
            "In 132 CE, polymath Zhang Heng unveiled an ornate bronze vessel ringed by eight dragon heads holding bronze balls above open-mouthed toads. "
            "When faint ground tremors arrived from a distant quake too subtle for people to feel, an internal pendulum triggered a lever that dropped a ball into the toad facing the quake's direction. "
            "Messengers sent along that compass bearing confirmed an earthquake had struck hundreds of miles away."
        ),
    },
    {
        "heading": "The First Subterranean Icehouses of Ancient Persia",
        "tag": "yakhchal",
        "story": (
            "In Iran's desert cities, builders raised tall conical domes called yakhchals using water-resistant mortar mixed from sand, clay, egg whites, lime, and goat hair. "
            "Shallow channels beside the thick walls froze water during cold desert nights, and workers stored the ice deep underground beneath the insulated dome. "
            "Even in blazing July heat, residents enjoyed chilled drinks and frozen desserts."
        ),
    },
    {
        "heading": "How the Sextant Let Sailors Measure Angles to the Sun",
        "tag": "sailing",
        "story": (
            "Developed in the 1750s, the brass sextant used two mirrors to bring the reflected image of the sun or a star down onto the sea horizon simultaneously. "
            "Even on a pitching wooden deck, both images moved together, letting navigators read the angle to within a fraction of a degree. "
            "Paired with nautical almanacs, the sextant guided ships across every ocean until satellite navigation."
        ),
    },
    {
        "heading": "The Ancient Salt Roads of the Sahara",
        "tag": "sahara",
        "story": (
            "At desert mines like Taoudenni, workers cut heavy slabs of rock salt from ancient dried lakebeds and strapped them onto camels. "
            "Caravans of thousands of camels marched weeks south to Timbuktu and Gao, where salt was traded weight-for-weight against gold, kola nuts, and grain. "
            "In hot climates without refrigeration, salt was essential for preserving food and health."
        ),
    },
    {
        "heading": "The First Electric Streetcars Replacing Horse Trams",
        "tag": "transit",
        "story": (
            "In 1888, engineer Frank Julian Sprague launched an electric trolley network in Richmond, Virginia, powered by overhead copper wires and spring-loaded poles. "
            "Electric motors climbed steep hills effortlessly where teams of horses had struggled and tired quickly. "
            "Within a few years, electric streetcars expanded suburbs and transformed daily commuting worldwide."
        ),
    },
    {
        "heading": "How the Stethoscope Replaced Direct Ear-to-Chest Exams",
        "tag": "doctors",
        "story": (
            "In 1816, French physician Rene Laennec rolled a sheet of paper into a tight cylinder to listen to a patient's heartbeat without pressing his ear directly against her chest. "
            "He was surprised to hear heart and lung sounds far more clearly through the hollow tube than by direct contact. "
            "Turning a wooden cylinder on a lathe soon created the stethoscope, still a symbol of medicine."
        ),
    },
    {
        "heading": "The Floating Reed Islands of Lake Titicaca",
        "tag": "peru",
        "story": (
            "High in the Andes at over twelve thousand feet, the Uros people built buoyant islands from thick layers of woven totora reeds. "
            "As bottom layers slowly rotted in the cold water, families added fresh reeds on top to keep their homes and watchtowers dry. "
            "Anchored with ropes and stones, the islands could even be moved when needed."
        ),
    },
    {
        "heading": "The First Mechanical Looms With Punched Cards",
        "tag": "textiles",
        "story": (
            "Weaving intricate floral brocades once required a helper sitting atop the loom manually lifting hundreds of warp threads for every pass of the shuttle. "
            "In 1804, Joseph Marie Jacquard automated the pattern using chains of stiff punched cards where holes told hooks which threads to lift. "
            "Those punched cards later inspired Charles Babbage and early electronic computers."
        ),
    },
    {
        "heading": "How the Lightning Rod Protected Wooden Steeples",
        "tag": "electricity",
        "story": (
            "Tall church steeples and stone powder magazines were frequent targets for lightning strikes that sparked devastating town fires. "
            "After proving lightning was electrical in 1752, Benjamin Franklin mounted pointed iron rods connected by thick wires straight into damp earth. "
            "Storm strikes passed harmlessly down the copper and iron path instead of shattering timber roofs."
        ),
    },
    {
        "heading": "The First Canned Pineapple and Tropical Fruit Trade",
        "tag": "trade",
        "story": (
            "In eighteenth-century Europe, fresh pineapples were so rare and costly to ship from the tropics that hosts rented them out just as table centerpieces. "
            "When James Dole introduced steam-peeling machines and airtight canning lines in Hawaii in the early 1900s, golden pineapple slices became pantry staples. "
            "Once-exotic fruit reached grocery shelves year-round."
        ),
    },
    {
        "heading": "The Ancient Harbor Crane Powered by Human Treadwheels",
        "tag": "harbors",
        "story": (
            "Along medieval European river ports, tall timber cranes housed giant wooden treadwheels turned by workers walking steadily inside like hamsters. "
            "Gear ratios multiplied their footsteps so two men could hoist heavy wine barrels and millstones out of ship holds smoothly. "
            "Several preserved treadwheel cranes still stand along the Rhine and Baltic harbors."
        ),
    },
    {
        "heading": "How the Safety Razor Ended Daily Straight-Razor Stropping",
        "tag": "grooming",
        "story": (
            "Shaving at home in the nineteenth century meant honing a heavy steel straight razor on a leather strop and risking deep nicks with one slip. "
            "In 1901, King Camp Gillette paired a T-shaped handle with thin, stamped disposable steel blades guarded along the edge. "
            "Quick, safe morning shaves soon became routine without visiting a barber."
        ),
    },
    {
        "heading": "The First Color Photographs Taken With Three Filters",
        "tag": "color",
        "story": (
            "In 1861, physicist James Clerk Maxwell asked photographer Thomas Sutton to shoot a tartan ribbon three separate times through red, green, and blue liquid filters. "
            "Projecting the three black-and-white slides simultaneously through matching colored lamps merged them into a full-color image on the screen. "
            "That three-color principle still underlies every digital camera sensor and display."
        ),
    },
    {
        "heading": "The Terraced Rice Paddies of Banaue",
        "tag": "philippines",
        "story": (
            "Carved into steep mountain slopes in the northern Philippines over two millennia ago, the Ifugao rice terraces climb like giant green staircases into the clouds. "
            "Stone and mud walls trap mountain spring water, feeding each flooded paddy step by step down the ridge. "
            "Generations of careful maintenance kept ancient irrigation channels flowing across rugged terrain."
        ),
    },
    {
        "heading": "How the First Vacuum Cleaners Needed Horse-Drawn Vans",
        "tag": "cleaning",
        "story": (
            "Before compact electric motors existed, early suction carpet cleaners in 1901 were giant petrol-powered pumps mounted on horse-drawn wagons parked outside houses. "
            "Operators fed long flexible hoses through parlor windows to pull dust out of heavy Victorian rugs. "
            "Within a decade, portable upright models brought electric suction indoors."
        ),
    },
    {
        "heading": "The Bronze Age Uluburun Shipwreck Cargo",
        "tag": "mediterranean",
        "story": (
            "Sinking off the southern coast of Turkey around 1300 BCE, a fifteen-meter wooden merchant ship carried an astonishing snapshot of Bronze Age trade. "
            "Divers recovered ten tons of copper ingots from Cyprus, tin ingots, cobalt-blue glass disks, ebony logs, ivory tusks, and Canaanite resin jars. "
            "The cargo showed how tightly palaces and workshops across the eastern Mediterranean depended on each other."
        ),
    },
    {
        "heading": "The First Escalators Built as Amusement Rides",
        "tag": "architecture",
        "story": (
            "Patented in the 1890s as an inclined elevator, the earliest moving staircases debuted as novelty rides at Coney Island and the 1900 Paris Exposition. "
            "Department stores quickly realized moving stairs carried shoppers smoothly to upper floors without waiting for crowded elevators. "
            "Attendants even stood at the top offering smelling salts to nervous first-time riders."
        ),
    },
    {
        "heading": "How the Magnetic Compass Reached Open-Ocean Sailors",
        "tag": "compass",
        "story": (
            "Chinese geomancers first noticed centuries BCE that spoon-shaped lodestones balanced on smooth bronze plates always swung to point south-north. "
            "By the eleventh century, navigators magnetized slender iron needles and floated them in water bowls or balanced them on dry pins aboard ships. "
            "Even under thick storm clouds, captains finally had a steady directional reference."
        ),
    },
    {
        "heading": "The First Transatlantic Radio Broadcast of Voices",
        "tag": "broadcasting",
        "story": (
            "On Christmas Eve 1906, wireless operators on ships in the Atlantic expecting familiar Morse code clicks were startled to hear human speech and violin music through their headsets. "
            "Inventor Reginald Fessenden had transmitted the first live audio broadcast from a coastal tower in Massachusetts. "
            "Within twenty years, commercial radio stations brought live news and concerts into homes everywhere."
        ),
    },
]


def sanitize_tag(raw_tag):
    cleaned = re.sub(r"[^a-z0-9-]", "", str(raw_tag).strip().lower())
    return cleaned[:24]


def get_posting_key_for_account(account_name):
    """
    Looks up the GitHub secret named after the account.
    Example:
      - 'kavii' -> KAVII_POSTING_KEY (or kavii_posting_key)
      - 'surya-mani' -> SURYA_MANI_POSTING_KEY (or surya-mani_posting_key)
    """
    normalized_upper = f"{account_name.replace('-', '_').upper()}_POSTING_KEY"
    exact_lower = f"{account_name}_posting_key"
    exact_upper = f"{account_name.upper()}_POSTING_KEY"

    for env_name in (normalized_upper, exact_lower, exact_upper):
        val = os.getenv(env_name)
        if val and val.strip():
            return val.strip(), env_name

    return None, normalized_upper


def get_recent_titles(accounts, blockchain_instance, limit_per_account=5):
    """Fetches recent post titles across all bot accounts to avoid repeating stories."""
    recent_titles = set()
    for acc_name in accounts:
        try:
            acc = Account(acc_name, blockchain_instance=blockchain_instance)
            for post in acc.get_blog(limit=limit_per_account):
                if post.get("author") == acc_name and post.get("title"):
                    recent_titles.add(post["title"].strip().lower())
        except Exception as err:
            print(f"[HISTORY] Could not read recent posts for @{acc_name}: {err}")
    return recent_titles


# =========================================================================
# 3. MAIN EXECUTION
# =========================================================================
try:
    print(f"[STEP 1/7] Loaded {len(HISTORICAL_STORIES)} historical stories into memory.")
    print(f"[STEP 2/7] Connecting to Steem RPC nodes ({len(STEEM_NODES)} available)...")

    # Initial read-only Steem instance to check RC across accounts
    stm_reader = Steem(node=STEEM_NODES)
    print(f"[STEEM] Connected to active RPC node: {stm_reader.rpc.url}")

    # Shuffle accounts so selection is random among eligible accounts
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
                print(f"[ACCOUNT] Selected @{selected_account} (RC: {selected_rc:.2f}%, Secret: {expected_secret_name}).")
                break
            else:
                print(f"[ACCOUNT] @{acc_name} skipped (RC {current_rc:.2f}% is below {MIN_RC_THRESHOLD:.2f}%).")
        except Exception as acc_err:
            print(f"[ACCOUNT] Error checking @{acc_name}: {acc_err}")

    if not selected_account or not selected_posting_key:
        print(f"[HALT] No eligible account found with RC >= {MIN_RC_THRESHOLD:.2f}% and a valid posting key. Exiting cleanly.")
        exit(0)

    # Re-initialize Steem client authenticated with the chosen account's posting key
    print(f"[STEP 4/7] Authenticating Steem client for @{selected_account}...")
    stm = Steem(node=STEEM_NODES, keys=[selected_posting_key])

    # Avoid recently published stories across all accounts
    print(f"[STEP 5/7] Checking recent posts across accounts to avoid duplicate stories...")
    recent_titles = get_recent_titles(ACCOUNTS, stm, limit_per_account=5)
    available_stories = [
        s for s in HISTORICAL_STORIES
        if s["heading"].strip().lower() not in recent_titles
    ]
    if not available_stories:
        print("[HISTORY] All stories were used recently; resetting pool to full 150 stories.")
        available_stories = HISTORICAL_STORIES

    selected_story = random.choice(available_stories)
    post_title = selected_story["heading"]
    related_tag = sanitize_tag(selected_story["tag"])
    print(f"[STORY] Selected story: '{post_title}' (topic tag: #{related_tag}, pool size: {len(available_stories)})")

    # Small right-aligned footer attribution matching the screenshot layout
    footer_attribution = (
        f'<div class="pull-right">'
        f'<sub>Layout provided by <a href="{HOMMAGE_URL}">Steemit Enhancer hommage</a> by ayogom</sub>'
        f'</div>'
    )

    post_body = (
        f"### {selected_story['heading']}\n\n"
        f"{selected_story['story']}\n\n"
        f"{footer_attribution}"
    )

    # Pick random community from deduplicated list
    unique_communities = list(dict.fromkeys(TARGET_COMMUNITIES))
    target_community = random.choice(unique_communities)
    print(f"[STEP 6/7] Selected target community: {target_community} (from {unique_communities})")

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    raw_slug = "".join(ch if ch.isalnum() or ch.isspace() else "" for ch in post_title.lower())
    slug_part = "-".join(raw_slug.split())[:60]
    post_permlink = f"{slug_part}-{now_utc.strftime('%Y%m%d%H%M')}"

    final_tags = []
    for t in [target_community, related_tag] + BASE_TAGS:
        clean_t = sanitize_tag(t)
        if clean_t and clean_t not in final_tags:
            final_tags.append(clean_t)

    # Configure 100% beneficiary to blog.god (unless selected_account IS blog.god)
    post_kwargs = {
        "title": post_title,
        "body": post_body,
        "author": selected_account,
        "permlink": post_permlink,
        "tags": final_tags,
        "parent_author": "",
        "parent_permlink": target_community,
    }

    if selected_account.lower() != BENEFICIARY_ACCOUNT.lower():
        post_kwargs["beneficiaries"] = [
            {"account": BENEFICIARY_ACCOUNT, "weight": BENEFICIARY_WEIGHT}
        ]
        print(f"[REWARDS] Beneficiary set: 100% ({BENEFICIARY_WEIGHT}) -> @{BENEFICIARY_ACCOUNT}")
    else:
        print(f"[REWARDS] Author is @{BENEFICIARY_ACCOUNT}; skipping self-beneficiary setting.")

    print(f"[STEP 7/7] Broadcasting post to Steem blockchain...")
    print(f"          Author    : @{selected_account} (RC: {selected_rc:.2f}%)")
    print(f"          Community : {target_community}")
    print(f"          Permlink  : {post_permlink}")
    print(f"          Tags      : {final_tags}")

    stm.post(**post_kwargs)

    print(f"[SUCCESS] ✅ Published successfully!")
    print(f"[SUCCESS] View post: https://steemit.com/{target_community}/@{selected_account}/{post_permlink}")

except Exception as e:
    print(f"[CRITICAL] ❌ Execution failed: {e}")
    exit(1)
