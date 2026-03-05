# Sources and settings for the European Dual-Use Startup Newsletter

# ---------------------------------------------------------------------------
# RSS Feeds — direct sources
# ---------------------------------------------------------------------------
RSS_FEEDS = [
    # European startup/tech journalism
    {"name": "Sifted",             "url": "https://sifted.eu/feed"},
    {"name": "EU Startups",        "url": "https://news.google.com/rss/search?q=EU+startups+defense+funding&hl=en-US&gl=US&ceid=US:en"},
    {"name": "The Recursive",      "url": "https://therecursive.com/feed/"},
    {"name": "Tech Funding News",  "url": "https://techfundingnews.com/feed/"},

    # Defense & security
    {"name": "Breaking Defense",   "url": "https://news.google.com/rss/search?q=Breaking+Defense+Europe&hl=en-US&gl=US&ceid=US:en"},
    {"name": "Defense One",        "url": "https://www.defenseone.com/rss/all/"},
    {"name": "Defense News",       "url": "https://www.defensenews.com/arc/outboundfeeds/rss/?outputType=xml"},
    {"name": "The Defense Post",   "url": "https://thedefensepost.com/feed/"},
    {"name": "Janes",              "url": "https://news.google.com/rss/search?q=Janes+defense+Europe&hl=en-US&gl=US&ceid=US:en"},

    # Space & deep tech
    {"name": "SpaceNews",          "url": "https://spacenews.com/feed/"},
    {"name": "SpaceWatch Global",  "url": "https://spacewatch.global/feed/"},

    # VC & funding
    {"name": "Dealroom Blog",      "url": "https://blog.dealroom.co/rss/"},
]

# ---------------------------------------------------------------------------
# Google News RSS — targeted queries for EU dual-use topics
# ---------------------------------------------------------------------------
GOOGLE_NEWS_FEEDS = [
    {"name": "EU Defense Startups",   "url": "https://news.google.com/rss/search?q=European+defense+tech+startup+funding&hl=en-US&gl=US&ceid=US:en"},
    {"name": "Dual-Use Technology EU","url": "https://news.google.com/rss/search?q=dual-use+technology+Europe+startup&hl=en-US&gl=US&ceid=US:en"},
    {"name": "NATO Innovation Fund",  "url": "https://news.google.com/rss/search?q=NATO+Innovation+Fund+OR+NATO+DIANA+startup&hl=en-US&gl=US&ceid=US:en"},
    {"name": "Helsing AI",            "url": "https://news.google.com/rss/search?q=Helsing+AI+defense&hl=en-US&gl=US&ceid=US:en"},
    {"name": "European Defence Fund", "url": "https://news.google.com/rss/search?q=European+Defence+Fund+startup+investment&hl=en-US&gl=US&ceid=US:en"},
    {"name": "EU Defense VC",         "url": "https://news.google.com/rss/search?q=Europe+defense+venture+capital+raise+2026&hl=en-US&gl=US&ceid=US:en"},
    {"name": "Ukraine Tech War",      "url": "https://news.google.com/rss/search?q=Ukraine+defense+technology+startup+drone&hl=en-US&gl=US&ceid=US:en"},
    {"name": "EU Cybersecurity",      "url": "https://news.google.com/rss/search?q=European+cybersecurity+startup+funding&hl=en-US&gl=US&ceid=US:en"},
    {"name": "EU Space Defense",      "url": "https://news.google.com/rss/search?q=European+space+defense+startup&hl=en-US&gl=US&ceid=US:en"},
    {"name": "Autonomous Systems EU", "url": "https://news.google.com/rss/search?q=autonomous+systems+Europe+military+startup&hl=en-US&gl=US&ceid=US:en"},
]

# ---------------------------------------------------------------------------
# Twitter / X accounts (via Nitter RSS, falls back to Google News)
# ---------------------------------------------------------------------------
TWITTER_ACCOUNTS = [
    {"handle": "Sifted",          "name": "Sifted"},
    {"handle": "EUStartups",      "name": "EU Startups"},
    {"handle": "BreakingDefense", "name": "Breaking Defense"},
    {"handle": "DefenseNews",     "name": "Defense News"},
    {"handle": "NATOpress",       "name": "NATO"},
    {"handle": "dealroomco",      "name": "Dealroom"},
    {"handle": "TheRecursive_eu", "name": "The Recursive"},
    {"handle": "defenseone",      "name": "Defense One"},
    {"handle": "TechCrunch",      "name": "TechCrunch"},
    {"handle": "NATO_DIANA_hub",  "name": "NATO DIANA"},
]

NITTER_INSTANCES = [
    "https://nitter.poast.org",
    "https://nitter.privacydev.net",
]

# ---------------------------------------------------------------------------
# Email settings — configure via .env
# ---------------------------------------------------------------------------
EMAIL = {
    "smtp_host": "smtp.gmail.com",
    "smtp_port": 587,
    "subject": "Dual-Use Daily | European Defense Tech | {date}",
}

# ---------------------------------------------------------------------------
# Claude AI settings
# ---------------------------------------------------------------------------
CLAUDE_MODEL = "claude-haiku-4-5-20251001"   # fast + cheap for daily runs
TOP_N_STORIES = 10
MAX_INPUT_ARTICLES = 60   # max articles to feed Claude (token budget)
MAX_AGE_HOURS = 48
MAX_ITEMS_PER_FEED = 5
