# Domain List Community - Quick Reference

## Project At A Glance

**What:** Community-maintained domain list organized by category for V2Ray/V2Fly routing  
**Where:** `/data/` directory with 1,428 files, 40,772 lines total  
**Use:** Generate geosite files for network routing decisions  
**Stance:** Neutral - NOT opinionated about blocking/proxying  

---

## Data Organization

### Three File Types

```
COMPANY LISTS (1,200+ files)        CATEGORY FILES (108 files)         SPECIAL FILES
├── google                          ├── category-ads                    ├── geolocation-cn
├── netflix                         ├── category-media                  ├── geolocation-!cn
├── twitter                         ├── category-dev                    ├── tld-cn
├── facebook                        ├── category-games                  ├── private
├── microsoft                       ├── category-anticensorship        └── ... (118 total)
└── alibaba, baidu, ...             └── ... (108 total)
```

### Naming Patterns

| Pattern | Examples | Notes |
|---------|----------|-------|
| **Company** | `google`, `netflix`, `twitter` | Lowercase, no spaces |
| **Category** | `category-ads`, `category-media-cn` | Purpose + optional region |
| **Region** | `-cn`, `-!cn`, `-ir`, `-ru`, `-jp` | Suffixes on categories |
| **Special** | `geolocation-*`, `tld-*`, `private` | Geographic/special-use |

---

## File Format (Plaintext)

### Syntax Summary

```plaintext
# Comments start with #
include:other-file              # Include all domains from another file
domain:google.com @attr         # Subdomain rule + attributes (default)
full:ads.google.com @ads        # Full domain (exact match only)
keyword:google                  # Substring match in domain name
regexp:^pattern.*\.com$         # Regular expression pattern
```

### Rule Types

| Type | Prefix | Behavior | Example |
|------|--------|----------|---------|
| Subdomain | `domain:` | Matches domain + subdomains | `google.com` → google.com, www.google.com |
| Full | `full:` | Exact domain match only | `analytics.google.com` (only exact) |
| Keyword | `keyword:` | Substring anywhere | `google` → *google*, biggogle, etc. |
| Regex | `regexp:` | Pattern matching | `^odd[1-7]\.example\.org$ |

### Attributes (Tags)

```
@ads          → Advertising/tracking domain
@cn           → Available in China mainland
@-!cn         → Exclude from non-China version
@custom       → Any custom attribute allowed
```

**Example:** `google.cn @cn` = China version of Google domain

---

## Quick Stats

| Metric | Count |
|--------|-------|
| **Total Files** | 1,428 |
| **Total Lines** | 40,772 |
| **Categories** | 108 |
| **Company Lists** | ~1,200+ |
| **Geographic Files** | 2 |
| **Smallest File** | 7 bytes (placeholder) |
| **Largest File** | 2,000+ lines (google) |

---

## All 108 Categories

### 🎯 General Purpose (25)
`category-acg` `category-ads` `category-ads-all` `category-anticensorship` 
`category-antivirus` `category-browser-!cn` `category-cdn-!cn` `category-cdn-cn` 
`category-communication` `category-companies` `category-container` `category-cryptocurrency` 
`category-dev` `category-dev-cn` `category-documents-cn` `category-entertainment` 
`category-ecommerce` `category-finance` `category-forums` `category-games` 
`category-media` `category-novel` `category-porn` `category-proxy-tunnels` 
`category-vpnservices`

### 🌏 Region-Specific (25+)
**China:** `category-ai-cn` `category-automobile-cn` `category-bank-cn` `category-blog-cn` 
`category-education-cn` `category-electronic-cn` `category-entertainment-cn` 
`category-food-cn` `category-games-cn` `category-logistics-cn` `category-media-cn` 
`category-mooc-cn` `category-netdisk-cn` `category-social-media-cn`

**Non-China:** `category-ai-!cn` `category-ai-chat-!cn` `category-browser-!cn` 
`category-cdn-!cn` `category-games-!cn` `category-scholar-!cn` `category-social-media-!cn`

**Other Regions:** `category-bank-ir` `category-bank-jp` `category-bank-mm` `category-bank-ru` 
`category-ir` `category-ru` (Iran, Russia, etc.)

### 🔧 Specialized (50+)
`category-android-app-download` `category-cas` `category-doh` `category-emby` 
`category-game-accelerator-cn` `category-hospital-cn` `category-ip-geo-detect` 
`category-ipfs` `category-password-management` `category-pt` `category-remote-control` 
`category-speedtest` `category-tech-media` `category-urlshortner` `category-voip` 
`category-web-archive` ... (and many more)

---

## How Data is Built

```
┌─────────────────────────────────────────────────────────────┐
│ 1. Read Files (1,428 files from /data/)                     │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. Parse & Resolve (inclusions, affiliations, attributes)   │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. Deduplicate & Sort all rules                             │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. Export Formats:                                          │
│   • dlc.dat (binary protobuf for V2Ray)                     │
│   • dlc.dat_plain.yml (YAML plaintext)                      │
└─────────────────────────────────────────────────────────────┘
```

---

## Usage in V2Ray Config

```json
{
  "routing": {
    "rules": [
      {
        "type": "field",
        "outboundTag": "block",
        "domain": ["geosite:category-ads", "geosite:category-porn"]
      },
      {
        "type": "field",
        "outboundTag": "direct",
        "domain": ["geosite:cn", "geosite:private"]
      },
      {
        "type": "field",
        "outboundTag": "proxy",
        "domain": ["geosite:category-anticensorship", "geosite:google"]
      }
    ]
  }
}
```

**Usage:** `geosite:filename` or `geosite:filename@attribute`

---

## File Examples

### Simple List (netflix: 35 lines)
```
fast.com
netflix.ca
netflix.com
netflix.net
netflixinvestor.com
nflxext.com
nflximg.com
nflximg.net
nflxsearch.net
nflxso.net
nflxvideo.net
regexp:(^|\.)apiproxy-device-prod-nlb-.+\.amazonaws\.com$
full:netflix.com.edgesuite.net
```

### Complex List (google: 745 lines)
```
# List of all domains being operated by Google Inc.
include:android
include:blogspot
include:dart
include:firebase
...
chrome
gmail
goo
google
...
google.com
google.cn @cn
google.co.uk
...
# Ads/tracking
2mdn-cn.net @ads
admob.com @ads
adsense.com @ads
```

### Aggregation (category-ads)
```
# This file contains domains that clearly serving ads
include:category-ads-ir
include:acfun @ads
include:adobe @ads
include:alibaba @ads
...
```

### Geographic (geolocation-cn)
```
# List of all domains that have access point in China mainland
include:category-automobile-cn
include:category-blog-cn
include:category-bank-cn
include:category-securities-cn
sensorsdata.cn
```

---

## Key Insights

✅ **Strengths**
- Comprehensive domain database with 1,428+ files
- Hierarchical organization via categories and includes
- Flexible attribute system for sub-categorization
- International support (China, Iran, Russia, Japan, etc.)
- Community-driven with automated PR validation
- Multiple output formats (binary, YAML, plaintext)

⚠️ **Gaps**
- Limited documentation per category (no description files)
- No priority/importance metadata
- Missing source attribution for many entries
- No update timestamps or maintenance status
- No completeness metrics

---

## Command Examples

### Build dlc.dat
```bash
go run ./                                  # Default ./data directory
go run ./ --datapath=/path/to/data        # Custom data directory
go run ./ --outputdir=/path/to/output     # Custom output directory
```

### Export Specific Lists (plaintext)
```bash
go run ./ --exportlists=google,netflix,category-media
```

---

## GitHub Integration

- **Repository:** v2fly/domain-list-community
- **CI/CD:** Automated PR testing via GitHub Actions
- **Contribution:** Fork → Modify → PR → Approval → Merge
- **Requirements:** Small PRs, valid syntax, reviewer approval

