import datetime
import hashlib
import os
import random
import re
import time
import uuid

from beem import Steem
from beem.account import Account

# =========================================================================
# STEP 0: GITHUB ACTIONS RUNTIME DELAY BUFFER
# =========================================================================
random_delay_seconds = random.randint(0, 0)
print("[BOOT] Initializing Multi-Account Steem Persona Bot...")
print(f"[DELAY] Sleeping {random_delay_seconds / 60:.1f} minutes ({random_delay_seconds}s) to stagger execution...")
time.sleep(random_delay_seconds)

# =========================================================================
# 1. CONFIGURATION & SCALABLE PERSONA SYSTEM
# =========================================================================
ACCOUNTS = ["kavii", "gikunju", "surya-mani", "aanya-divya", "vla-dimir", "freemanj"]

# Single target community (preserved as requested)
TARGET_COMMUNITIES = [
    "hive-185836",
]

MIN_RC_THRESHOLD = 100.0
BENEFICIARY_ACCOUNT = "blog.god"
BENEFICIARY_WEIGHT = 10000  # 10000 = 100.00% on Steem
HISTORY_SCAN_LIMIT = 100    # Posts checked per account to prevent repeats across 500+ posts

HOMMAGE_URL = "https://chromewebstore.google.com/detail/empty-title/gepddagaajclednflogimfmpoejjkcnj"

STEEM_NODES = [
    "https://api.moecki.online",
    "https://api.campingclub.me",
    "https://api2.justyy.com",
    "https://api3.justyy.com",
    "https://steem-proxy.gikunju.workers.dev",
]

# Reusable Personas: Add new accounts to ACCOUNT_PERSONA_MAP below,
# or leave them unmapped to auto-assign a consistent persona deterministically.
PERSONAS = {
    "analytical_explainer": {
        "markdown_style": "h2_lead_and_takeaway",
        "permlink_style": "slug_short_hash",
        "tag_pool": ["analysis", "howthingswork", "systems", "til", "insight"],
    },
    "cultural_essayist": {
        "markdown_style": "no_heading_essay",
        "permlink_style": "slug_only",
        "tag_pool": ["culture", "heritage", "society", "perspective", "writing"],
    },
    "curious_mythbuster": {
        "markdown_style": "qa_hook",
        "permlink_style": "date_slug",
        "tag_pool": ["science", "curiosity", "facts", "discovery", "nature"],
    },
    "sensory_storyteller": {
        "markdown_style": "bold_title_quote",
        "permlink_style": "topic_slug",
        "tag_pool": ["creative", "world", "craft", "life", "design"],
    },
    "micro_fact_curator": {
        "markdown_style": "h3_compact",
        "permlink_style": "slug_timestamp",
        "tag_pool": ["microblog", "notes", "quickread", "knowledge", "trivia"],
    },
    "reflective_philosopher": {
        "markdown_style": "numbered_reflection",
        "permlink_style": "slug_short_hash",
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
}

# =========================================================================
# 2. IN-SCRIPT POSTS POOL (EXPAND TO 500 ENTRIES)
# Each entry has: persona, heading, tags (unique), story (varied length/tone/logic)
# =========================================================================
POSTS_POOL = [
    # --- analytical_explainer (medium/long, cause-and-effect) ---
    {
        "persona": "analytical_explainer",
        "heading": "Why Container Shipping Cut Global Freight Costs by Over 90 Percent",
        "tags": ["logistics", "trade", "shipping", "economics"],
        "story": (
            "Before 1956, loading a cargo ship meant hiring gangs of dockworkers to hoist loose crates, barrels, and sacks one by one—a slow process that kept ships tied up in port half their lives.\n\n"
            "When Malcolm McLean standardized steel shipping boxes that moved straight from truck beds onto ship decks without unpacking, port turnaround dropped from weeks to hours.\n\n"
            "- **Standardized dimensions** let cranes, trains, and ships interlock globally.\n"
            "- **Sealed boxes** slashed theft and weather damage at docks.\n"
            "- **Lower handling fees** made transoceanic manufacturing cheaper than local warehousing."
        ),
    },
    {
        "persona": "analytical_explainer",
        "heading": "The Engineering Bottleneck That Forced QWERTY Onto Every Keyboard",
        "tags": ["keyboards", "inventions", "design", "techhistory"],
        "story": (
            "Early mechanical typewriters in the 1870s had a physical flaw: metal typebars swung upward from a basket to hit the ink ribbon, and striking neighboring keys too fast jammed the arms together.\n\n"
            "Christopher Latham Sholes deliberately separated common English letter pairs across opposite sides of the keyboard so typists could alternate hands and avoid mechanical collisions.\n\n"
            "Even though touchscreens have zero moving arms, muscle memory and existing training kept the nineteenth-century workaround alive."
        ),
    },
    # --- cultural_essayist (long-form, warm narrative, no internal heading) ---
    {
        "persona": "cultural_essayist",
        "heading": "How Night Markets Became Southeast Asia's Living Rooms",
        "tags": ["nightmarkets", "streetfood", "urbanlife", "asia"],
        "story": (
            "In cities where tropical heat makes daytime errands exhausting, the real social pulse begins only after sunset. Folding tables, propane burners, and strings of bare bulbs transform ordinary asphalt parking lots into open-air dining halls within an hour.\n\n"
            "Unlike formal shopping malls built around climate control and fixed leases, night markets operate on low barriers to entry. A family can test a single soup recipe or handmade craft with minimal capital, adjusting their menu week by week based on who stops to eat.\n\n"
            "Over decades, these temporary evening streets became neighborhood anchors—places where commuters grab dinner, teenagers linger over iced drinks, and local food traditions stay alive outside restaurant walls."
        ),
    },
    {
        "persona": "cultural_essayist",
        "heading": "The Annual Mud-Plastering Festival of Djenne",
        "tags": ["mali", "architecture", "community", "tradition"],
        "story": (
            "Every spring before the seasonal rains arrive in central Mali, the entire town of Djenne gathers around its towering mud-brick mosque with buckets of river clay, music, and friendly competition.\n\n"
            "Sun-baked earth architecture breathes naturally in desert heat, keeping interiors remarkably cool, yet monsoon downpours slowly wash away the outer skin. Rather than treating maintenance as a quiet municipal chore, residents turned it into the Crépissage festival—masons climb protruding palm-wood beams while neighbors mix fresh banco plaster below.\n\n"
            "By sunset, the building wears a fresh coat of smooth earth, renewed by the same hands that pray inside it."
        ),
    },
    # --- curious_mythbuster (Q&A / myth-vs-fact logic) ---
    {
        "persona": "curious_mythbuster",
        "heading": "Did Vikings Actually Wear Horned Helmets in Battle?",
        "tags": ["vikings", "myths", "archaeology", "nordic"],
        "story": (
            "**The short answer:** Almost certainly not.\n\n"
            "Out of thousands of Viking-age burials and battlefields excavated across Scandinavia and Britain, only one intact iron helmet (from Gjermundbu in Norway) has been confirmed—and it has a simple rounded dome with an eye guard.\n\n"
            "Adding heavy horns to a combat helmet creates an easy handle for an opponent's sword or axe to catch. The horned image actually came from nineteenth-century Romantic painters and Wagnerian opera costume designers looking for dramatic stage silhouettes."
        ),
    },
    {
        "persona": "curious_mythbuster",
        "heading": "Why Glass in Old Cathedral Windows Isn't Slowly Flowing Like Liquid",
        "tags": ["physics", "glass", "materials", "sciencefacts"],
        "story": (
            "Tour guides often claim medieval stained glass is thicker at the bottom because glass is a supercooled liquid slowly dripping downward over centuries.\n\n"
            "In reality, early glassmakers spun molten glass into flat disks (crown glass) that naturally turned out thicker near the center than at the edges. When glaziers cut panes and fitted them into lead frames, they simply placed the heavier, thicker edge at the bottom for stability.\n\n"
            "At room temperature, glass atoms are locked tightly enough that no measurable flow happens over human timescales."
        ),
    },
    # --- sensory_storyteller (descriptive, quote-accented) ---
    {
        "persona": "sensory_storyteller",
        "heading": "Saffron Harvests Before Sunrise in Kashmir",
        "tags": ["saffron", "spices", "kashmir", "agriculture"],
        "story": (
            "> Three crimson threads per flower, picked by hand before the morning sun wilts the petals.\n\n"
            "Across the cool autumn plateaus of Pampore, purple crocus blossoms open briefly at dawn. Harvesters move along narrow rows with wicker baskets, racing the heat that degrades the delicate aroma.\n\n"
            "It takes roughly seventy-five thousand blossoms to yield a single pound of dried saffron—explaining why a pinch of those deep red stigmas still perfumes entire pots of rice and stews around the world."
        ),
    },
    {
        "persona": "sensory_storyteller",
        "heading": "The Sound of Venice Before Motorboats Arrived",
        "tags": ["venice", "boats", "acoustics", "travel"],
        "story": (
            "Imagine stepping out onto a stone bridge in seventeenth-century Venice: no outboard engines, no diesel wake slapping against brick foundations, only the wooden dip of oars and footsteps echoing off narrow alleys.\n\n"
            "Gondolas were built asymmetrically—slightly longer on the left side—so a single oarsman standing at the stern could steer straight through tight canals without constantly switching sides.\n\n"
            "Even today, slipping into a quiet side canal at dusk lets you hear the city the way its builders intended."
        ),
    },
    # --- micro_fact_curator (short, punchy, 60-90 words) ---
    {
        "persona": "micro_fact_curator",
        "heading": "Why Roman Milestones Measured Steps, Not Modern Miles",
        "tags": ["rome", "roads", "measurement", "trivia"],
        "story": (
            "The word *mile* comes from the Latin *mille passus*—literally one thousand double-paces of a marching Roman legionary, roughly 1,480 meters.\n\n"
            "Carved stone pillars planted along paved imperial highways told travelers exactly how far they stood from the golden milestone in Rome's Forum, turning vast distances into predictable marching days."
        ),
    },
    {
        "persona": "micro_fact_curator",
        "heading": "How Honey Outlasts Centuries Without Spoiling",
        "tags": ["honey", "chemistry", "foodscience", "bees"],
        "story": (
            "Archaeologists have opened sealed clay jars in ancient Egyptian tombs and found honey still chemically intact.\n\n"
            "Because honey holds very little free water, maintains an acidic pH, and contains trace hydrogen peroxide produced by bee enzymes, bacteria and mold simply cannot survive inside it."
        ),
    },
    # --- reflective_philosopher (numbered takeaways, thoughtful tone) ---
    {
        "persona": "reflective_philosopher",
        "heading": "Three Lessons From How Medieval Scribes Treated Mistakes",
        "tags": ["books", "craftsmanship", "mindfulness", "writing"],
        "story": (
            "Working on calfskin parchment meant every letter carried real material cost, yet medieval scribes rarely threw away a page when they slipped.\n\n"
            "1. **Scrape, don't discard:** A sharp penknife gently erased wet ink so the page stayed usable.\n"
            "2. **Own the correction:** Marginal notes often admitted skipped lines openly instead of hiding them.\n"
            "3. **Slowness builds permanence:** Careful pacing produced manuscripts that outlived empires.\n\n"
            "In an era of instant delete keys, there is something grounding about treating mistakes as part of the craft rather than a reason to start over."
        ),
    },
    {
        "persona": "reflective_philosopher",
        "heading": "Why Quiet Third Places Matter More Than We Admit",
        "tags": ["thirdplaces", "community", "cities", "reflection"],
        "story": (
            "Sociologist Ray Oldenburg coined the term *third place* for the casual spaces between home and work—libraries, corner cafes, barbershops, and neighborhood benches.\n\n"
            "1. **No performance required:** You don't have to host like at home or produce like at the office.\n"
            "2. **Serendipity lives there:** Casual conversations across age groups happen naturally.\n"
            "3. **Low cost keeps doors open:** The best gathering spots never charge a high admission fee.\n\n"
            "Whenever a city loses its affordable hangout spots, loneliness quietly rises."
        ),
    },
]


def sanitize_tag(raw_tag):
    cleaned = re.sub(r"[^a-z0-9-]", "", str(raw_tag).strip().lower())
    return cleaned[:24]


def slugify(text, max_len=50):
    raw_slug = "".join(ch if ch.isalnum() or ch.isspace() else "" for ch in text.lower())
    return "-".join(raw_slug.split())[:max_len].strip("-")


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
                        used_titles.add(post["title"].strip().lower())
                    if post.get("permlink"):
                        used_permlinks.add(post["permlink"].strip().lower())
        except Exception as err:
            print(f"[HISTORY] Could not read recent posts for @{acc_name}: {err}")
    return used_titles, used_permlinks


def is_post_used(post_item, used_titles, used_permlinks):
    title_norm = post_item["heading"].strip().lower()
    if title_norm in used_titles:
        return True
    base_slug = slugify(post_item["heading"], max_len=35)
    if base_slug and any(base_slug in p for p in used_permlinks):
        return True
    return False


def build_permlink(title, tags, style, now_utc):
    slug = slugify(title, max_len=48)
    if style == "slug_only":
        return slug
    if style == "date_slug":
        return f"{now_utc.strftime('%Y-%m-%d')}-{slug[:38]}"
    if style == "topic_slug":
        prefix = sanitize_tag(tags[0]) if tags else "note"
        return f"{prefix}-{slug[:38]}-{uuid.uuid4().hex[:3]}"
    if style == "slug_timestamp":
        return f"{slug[:40]}-{now_utc.strftime('%Y%m%d%H%M')}"
    # Default: slug_short_hash
    return f"{slug[:42]}-{uuid.uuid4().hex[:4]}"


def format_post_body(post_item, markdown_style, footer_attribution):
    title = post_item["heading"]
    story = post_item["story"]

    if markdown_style == "no_heading_essay":
        core = story
    elif markdown_style == "bold_title_quote":
        core = f"**{title}**\n\n{story}"
    elif markdown_style == "h2_lead_and_takeaway":
        core = f"## {title}\n\n{story}"
    elif markdown_style == "qa_hook":
        core = f"### {title}\n\n{story}"
    elif markdown_style == "numbered_reflection":
        core = f"### {title}\n\n{story}"
    else:  # h3_compact
        core = f"### {title}\n\n{story}"

    return f"{core}\n\n{footer_attribution}"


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


# =========================================================================
# 3. MAIN EXECUTION
# =========================================================================
try:
    print(f"[STEP 1/7] Loaded {len(POSTS_POOL)} posts across {len(PERSONAS)} personas.")
    print(f"[STEP 2/7] Connecting to Steem RPC nodes ({len(STEEM_NODES)} available)...")

    stm_reader = Steem(node=STEEM_NODES)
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
        exit(0)

    persona_name = get_persona_for_account(selected_account)
    persona_cfg = PERSONAS[persona_name]
    print(f"[STEP 4/7] Authenticating @{selected_account} (Persona: {persona_name})...")
    stm = Steem(node=STEEM_NODES, keys=[selected_posting_key])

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
    }

    if selected_account.lower() != BENEFICIARY_ACCOUNT.lower():
        post_kwargs["beneficiaries"] = [
            {"account": BENEFICIARY_ACCOUNT, "weight": BENEFICIARY_WEIGHT}
        ]
        print(f"[REWARDS] Beneficiary set: 100% ({BENEFICIARY_WEIGHT}) -> @{BENEFICIARY_ACCOUNT}")

    print(f"[STEP 6/7] Broadcasting post to Steem blockchain...")
    print(f"          Author    : @{selected_account} ({persona_name}, RC: {selected_rc:.2f}%)")
    print(f"          Community : {target_community}")
    print(f"          Permlink  : {post_permlink}")
    print(f"          Tags      : {final_tags}")

    stm.post(**post_kwargs)

    print(f"[STEP 7/7] ✅ Published successfully!")
    print(f"[SUCCESS] View post: https://steemit.com/{target_community}/@{selected_account}/{post_permlink}")

except Exception as e:
    print(f"[CRITICAL] ❌ Execution failed: {e}")
    exit(1)
