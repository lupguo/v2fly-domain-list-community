# Domain List Community - Data Structure Deep Dive

## Visual Architecture

### Overall Data Hierarchy

```
┌─────────────────────────────────────────────────────────────────┐
│                     domain-list-community                        │
│                        PROJECT V                                 │
│                   (V2Ray/V2Fly Routing)                          │
└───────────────────────┬─────────────────────────────────────────┘
                        │
         ┌──────────────┼──────────────┐
         │              │              │
         ▼              ▼              ▼
    ┌────────┐   ┌─────────┐   ┌──────────────┐
    │GO Code │   │Python   │   │/data Files   │
    │main.go │   │Script   │   │(1,428 files) │
    └────────┘   └─────────┘   └──────┬───────┘
                                      │
         ┌────────────────────────────┼─────────────────────────┐
         │                            │                         │
         ▼                            ▼                         ▼
    ┌──────────────┐        ┌──────────────┐      ┌──────────────┐
    │Company Lists │        │Category Files│      │Special Files │
    │(1,200+ files)│        │(108 files)   │      │(~118 files)  │
    │              │        │              │      │              │
    │ google       │        │ category-ads │      │ geolocation- │
    │ netflix      │        │ category-media     │ tld-cn       │
    │ twitter      │        │ category-dev       │ private      │
    │ facebook     │        │ category-games     │ ...          │
    │ microsoft    │        │ ...                │              │
    │ alibaba      │        │              │      │              │
    │ ...          │        └──────┬───────┘      └──────┬───────┘
    └──────┬───────┘               │                     │
           │                       │                     │
           └───────────────┬───────┴─────────────────────┘
                          │
                          ▼
            ┌──────────────────────────┐
            │  Parsing & Resolution    │
            │  (includes, attributes)  │
            └───────────────┬──────────┘
                           │
                           ▼
            ┌──────────────────────────┐
            │ Deduplication & Sorting  │
            └───────────────┬──────────┘
                           │
             ┌─────────────┴─────────────┐
             │                           │
             ▼                           ▼
        ┌─────────────┐          ┌──────────────┐
        │  dlc.dat    │          │dlc.dat_plain │
        │  (binary)   │          │  (YAML)      │
        └─────────────┘          └──────────────┘
             │                           │
             │                           │
        ┌────────────────────────────────┘
        │
        ▼
   V2Ray Routing
   (geosite:filename)
```

---

## File Type Breakdown

### 1. COMPANY LISTS (1,200+ files)
Entity-specific domain lists named after who owns/operates them.

```
Company List Structure:
┌─────────────────────────────────────────┐
│         google (745 lines)              │
├─────────────────────────────────────────┤
│ # List of all domains operated by ...   │  ← Header
│                                         │
│ include:android                         │  ← Inclusions
│ include:blogspot                        │     (other lists)
│ include:firebase                        │
│                                         │
│ chrome                                  │  ← Basic domains
│ gmail                                   │     (implied domain:)
│ google                                  │
│                                         │
│ google.com                              │  ← Specific domains
│ google.cn @cn                           │     with attributes
│ google.co.uk                            │
│ ...                                     │
│                                         │
│ 2mdn-cn.net @ads                        │  ← Tagged subsets
│ admob.com @ads                          │     (ads, tracking)
│ adsense.com @ads                        │
│ ...                                     │
│                                         │
│ full:analytics.google.com @ads          │  ← Special rules
│ full:www.recaptcha.net @cn              │     (full match)
└─────────────────────────────────────────┘
```

**Examples with Size:**
- `netflix` - 35 lines (simple)
- `google` - 745 lines (complex with attributes)
- `twitter` - 10 lines (minimal)
- `facebook` - ~200 lines (medium)

---

### 2. CATEGORY AGGREGATION FILES (108 files)
Themed collections that pull from multiple company lists via includes.

```
Category File Structure:
┌──────────────────────────────────────────┐
│    category-ads (50+ lines)              │
├──────────────────────────────────────────┤
│ # Domains serving ads                    │  ← Purpose
│                                          │
│ include:category-ads-ir                  │  ← Include other categories
│                                          │
│ include:acfun @ads                       │  ← Include with filter
│ include:adobe @ads                       │     (only @ads tagged)
│ include:alibaba @ads                     │
│ include:amazon @ads                      │
│ include:apple @ads                       │
│ include:google @ads                      │
│ ...                                      │
└──────────────────────────────────────────┘

Category Inheritance Example:
┌─────────────────────────────────┐
│  category-ads-all               │
│  (master list)                  │
└──────────────┬──────────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
    ▼                     ▼
┌──────────────┐   ┌──────────────┐
│ category-ads │   │ category-ads-ir  + others
│              │   │ (region-specific)
└──────────────┘   └──────────────┘
    ▲                     ▲
    │       includes      │
    └─────────────────────┘
```

**108 Categories Organized By:**

1. **General Categories** (25)
   - Purpose-based: ads, media, dev, games, crypto, etc.

2. **Region-Specific** (25+)
   - Geographic: -cn (China), -!cn (non-China), -ir, -ru, -jp
   
3. **Specialized** (50+)
   - Function-specific: httpdns, game-accelerator, hospital, etc.

---

### 3. SPECIAL FILES (~118 files)

#### Geographic Files
```
geolocation-cn (Multi-level includes)
├── include:category-automobile-cn
├── include:category-blog-cn
├── include:category-dev-cn
├── include:category-entertainment-cn
├── include:category-bank-cn
├── ... (many more categories)
└── sensorsdata.cn (direct entries)

Result: All domains with access points in China mainland
```

#### TLD Lists
```
tld-cn (Top-level Domains)
├── alibaba        # Alibaba TLD
├── alipay         # Alipay TLD
├── baidu          # Baidu TLD
├── cn             # Standard .cn
│
├── xn--fiqs8s     # .中国 (China in Chinese)
├── xn--fiqz9s     # .中國 (China Traditional)
├── xn--zfr164b    # .政务 (Government)
├── xn--55qw42g    # .公益 (Public Welfare)
└── ... (40+ international TLDs)

Result: Recognized TLDs from China/regions
```

#### Special Use
```
private (Special-use domains)
├── lan            # Local area network
├── localdomain    # Local domain
└── ...

Result: Reserved/private domain names per IANA
```

---

## Detailed File Format Specification

### Syntax Reference Card

```
SYNTAX ELEMENT          PREFIX    PURPOSE              EXAMPLE
─────────────────────────────────────────────────────────────────
Comment                 #         Ignored              # This is a comment
Include                 include:  Include other list   include:google @ads
Subdomain rule          domain:   Match + subdomains   domain:google.com
                        (implied) (optional prefix)    google.com
Full domain rule        full:     Exact match only     full:analytics.google.com
Keyword rule            keyword:  Substring match      keyword:google
Regex rule              regexp:   Pattern match        regexp:^google.*\.com$
Attribute               @         Metadata tag         @ads, @cn, @-!cn
```

### Rule Type Comparison Table

```
┌──────────┬──────────┬──────────────────────┬─────────────────────────┐
│ Type     │ Prefix   │ Matching Behavior    │ Example Matches         │
├──────────┼──────────┼──────────────────────┼─────────────────────────┤
│ Subdomain│ domain:  │ Domain + subdomains  │ google.com              │
│          │ (implied)│                      │ www.google.com          │
│          │          │                      │ mail.google.com         │
├──────────┼──────────┼──────────────────────┼─────────────────────────┤
│ Full     │ full:    │ EXACT domain only    │ analytics.google.com    │
│          │          │                      │ (NOT subdomain)         │
├──────────┼──────────┼──────────────────────┼─────────────────────────┤
│ Keyword  │ keyword: │ Substring anywhere   │ google                  │
│          │          │ in domain name       │ big-google.com          │
│          │          │                      │ mygoogle.net            │
├──────────┼──────────┼──────────────────────┼─────────────────────────┤
│ Regex    │ regexp:  │ Regular expression   │ ^odd[1-7]\.example.org$ │
│          │          │ pattern              │ odd1.example.org        │
│          │          │                      │ odd7.example.org        │
└──────────┴──────────┴──────────────────────┴─────────────────────────┘
```

### Attribute System

```
ATTRIBUTE   MEANING                           USED IN
─────────────────────────────────────────────────────────────────
@ads        Advertising/analytics/tracking    google, facebook, etc.
            Helps filter out ad domains       category-ads includes
                                             domains with @ads

@cn         Domain available in China         google.cn, gvt1-cn.com
            mainland or has access points    category-*-cn files
                                             geolocation-cn includes

@-!cn       Negative marker / exclusion       Marks domains to
            Indicates "not for non-CN"        exclude from
                                             @!cn versions

@custom     Any custom tag for filtering      Can create any
                                             attribute needed
```

### Include Directive Filtering

```
SYNTAX                              MEANING
──────────────────────────────────────────────────────────────
include:google                      Include ALL from google file

include:google @ads                 Include ONLY google entries
                                   with @ads attribute

include:google @-!cn                Include ONLY google entries
                                   WITHOUT @-!cn attribute

include:google @ads @cn             Include entries with BOTH
                                   @ads AND @cn

include:google @ads @-!cn           Include entries with @ads
                                   but NOT @-!cn
```

---

## Real-World Data Flow Example

### Building: "category-media"

```
1. INPUT FILES REFERENCED:
   ├── category-tech-media
   ├── 6park, 9news, afp, aljazeera, ap, appledaily
   ├── asahi, bbc, bloomberg, boxun, c-span, cbs, cnbc
   ├── cnbeta, cnn, dailymail, dw, economist, falungong
   └── ... (40+ more specific media companies)

2. PARSING PHASE:
   ├── Read category-media file
   ├── Resolve: include:category-tech-media
   │   └─> Load category-tech-media, include its domains
   ├── Resolve: include:bbc
   │   └─> Load bbc file, include all domains
   ├── Resolve: include:cnn
   │   └─> Load cnn file, include all domains
   └─> ... repeat for all 40+ sources

3. RESULT IN FINAL geosite:
   ├── All domain:entries from category-tech-media
   ├── All domain:entries from 6park
   ├── All domain:entries from bbc
   ├── All domain:entries from cnn
   └─> ... merged and deduplicated

4. OUTPUT:
   └─> geosite:category-media 
       (contains thousands of domains from all sources)
```

---

## File Organization Statistics

### Size Distribution

```
File Size Range          Count    Examples
────────────────────────────────────────────────────────────
0-50 bytes               ~200     empty, placeholders
51-500 bytes             ~400     small company lists
501-5KB                  ~600     medium lists
5KB-50KB                 ~200     large lists
50KB+                    ~28      category aggregations

Largest File:            google (745 lines, ~30KB)
Smallest File:           0x0 (7 bytes)
Total Across All:        40,772 lines
```

### Category Distribution

```
Category Type           Count    Focus
──────────────────────────────────────────
General Purpose         25       ads, media, dev, games
Region-Specific         25+      -cn, -!cn, -ir, -ru, -jp
Specialized/Function    50+      httpdns, game-accel, hospitals
Geographic              2        geolocation-cn, geolocation-!cn
TLD Lists               ~10      tld-cn, etc.
Special-Use             ~6       private, etc.
Company Lists           1,200+   google, netflix, etc.
```

---

## Inclusion Tree Example

### How "category-ads" Resolves

```
category-ads (what user requests)
│
├─> include:category-ads-ir
│   └─> [domains from category-ads-ir]
│
├─> include:acfun @ads
│   └─> [only lines with @ads from acfun]
│
├─> include:adobe @ads
│   └─> [only lines with @ads from adobe]
│
├─> include:alibaba @ads
│   └─> [only lines with @ads from alibaba]
│
├─> include:amazon @ads
│   └─> [only lines with @ads from amazon]
│
... (50+ more includes)
│
└─> include:yahoo @ads
    └─> [only lines with @ads from yahoo]

FINAL RESULT: All advertising-related domains from:
- 50+ different company lists (filtered by @ads)
- All domains from category-ads-ir
= geosite:category-ads
```

---

## Processing Pipeline Details

### Step 1: Reading (1,428 files)
```
Read all files in /data/ directory
├── Load file content
├── Skip comments (lines starting with #)
├── Skip empty lines
└─> Store raw entries
```

### Step 2: Parsing
```
For each line in each file:
├── If starts with "include:" → Mark for inclusion resolution
├── If starts with "domain:" → Store as domain rule
├── If starts with "full:" → Store as full-domain rule
├── If starts with "keyword:" → Store as keyword rule
├── If starts with "regexp:" → Store as regex rule
├── Parse attributes after domain (@ads, @cn, etc.)
└─> Build internal data structure
```

### Step 3: Inclusion Resolution
```
For each "include:X @filter" directive:
├── Look up file X
├── If no filters → Include ALL lines from X
├── If filters → Include ONLY lines matching ALL criteria
│   ├─> Must have ALL @attr specifications
│   ├─> Must NOT have ANY @-attr specifications
│   └─> Everything else is included
└─> Add to target list
```

### Step 4: Deduplication & Sorting
```
For each final list:
├── Remove duplicate entries
├── Sort alphabetically
└─> Create sorted, deduplicated list
```

### Step 5: Output Generation
```
For each list, create outputs:
├─> dlc.dat (binary protobuf format)
│   └─> Proto conversion per rule type
├─> dlc.dat_plain.yml (YAML format)
│   └─> Convert to YAML structure
└─> Optional plaintext exports
```

---

## Key Patterns

### Pattern 1: Hierarchical Organization
```
company list (specific)
    ↑ 
    included by
    
category file (aggregation)
    ↑
    included by
    
master category (if exists)
    ↑
    included by
    
geolocation file (geographic)
```

### Pattern 2: Attribute Inheritance
```
include:google              → Gets ALL google domains
include:google @ads         → Gets ONLY google @ads domains
include:google @-!cn        → Gets google domains WITHOUT @-!cn

Result: Flexible sub-categorization without creating separate files
```

### Pattern 3: Regional Variants
```
category-games            → All games globally
category-games-cn         → Games specific to China
category-games-!cn        → Games NOT in China

Each can include different company lists and filters
```

---

## Summary: Data Architecture Principles

1. **Modular Design** - Company lists are atomic units
2. **Composable** - Categories compose company lists
3. **Hierarchical** - Multiple levels of includes
4. **Flexible Tagging** - Attributes allow fine-grained filtering
5. **International** - Multi-region support with -cn, -!cn suffixes
6. **Scalable** - 1,428 files, 40K+ lines, yet remains manageable
7. **Maintainable** - Changes to one file propagate via includes
8. **Non-opinionated** - Data is neutral, usage is user's choice

