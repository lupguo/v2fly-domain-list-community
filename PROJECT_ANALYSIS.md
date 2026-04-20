# Domain List Community - Project Analysis

## 1. Project Overview

**Project Name:** Domain List Community  
**Purpose:** This project manages a comprehensive list of domains organized by category, designed to be used as "geosite" files for routing purposes in Project V (a networking framework). The project is **NOT opinionated** - it doesn't claim domains should be blocked or proxied, but rather provides data for users to generate routing rules as needed.

**Key Links:**
- Releases: dlc.dat files (binary geosite format) and dlc.dat_plain.yml (YAML format)
- Main use: V2Ray/V2Fly routing configuration via `geosite:category-name` syntax

## 2. Overall Directory Structure

```
domain-list-community/
├── README.md                 # Main documentation
├── main.go                   # Go application for building dlc.dat
├── go.mod / go.sum          # Go dependencies
├── rule.json                # Example routing rule configuration
├── default.pac              # PAC file (Proxy Auto-Config)
├── domainlist.py            # Python utility script
├── LICENSE                  # License file
├── .github/                 # GitHub workflows and templates
│   ├── workflows/
│   │   ├── test-pr.yml
│   │   └── build.yml
│   └── pull_request_template.md
├── cmd/                     # Command-line tools
├── internal/                # Internal packages
│   └── dlc/                # Domain list community logic
└── data/                    # **Main data directory (1,428 files)**
    ├── google               # Company/entity domain lists
    ├── netflix
    ├── twitter
    ├── category-ads         # Category aggregation files
    ├── category-media
    ├── category-dev
    ├── geolocation-cn       # Geographic/special categories
    ├── geolocation-!cn
    ├── tld-cn              # TLD lists
    ├── private             # Special domain lists
    └── ... (1,428 files total)
```

## 3. Data Directory Organization

### 3.1 Total Scale
- **Total Files:** 1,428
- **Total Lines:** 40,772
- **Categories (category-*):** 108
- **Geolocation Files:** 2 (cn, !cn)

### 3.2 Types of Files in `/data/`

The data directory contains three main types of files:

#### A. **Company/Entity Lists** (Most Common)
Single domain lists named after the company/service that owns the domains.
- **Examples:** `google`, `netflix`, `twitter`, `facebook`, `microsoft`, `apple`, `alibaba`, `baidu`
- **Content:** Domains owned/operated by that entity
- **Size Range:** A few bytes to thousands of lines
- **Attributes:** Often tagged with `@ads`, `@cn`, `@-!cn` to denote special categories

#### B. **Category Aggregation Files** (108 total)
Prefixed with `category-`, these files aggregate domains by purpose/function.
- **Examples:**
  - `category-ads` - Domains serving advertisements
  - `category-media` - Media and news sites
  - `category-dev` - Software development resources
  - `category-anticensorship` - Anti-censorship tools and sites
  - `category-vpnservices` - VPN service providers
  - `category-porn` - Adult content
  - `category-games` - Gaming platforms
  - `category-social-media-!cn` - Non-China social media
  - `category-ai-chat-!cn` - Non-China AI chat services
  - `category-shopping-ir` - Iranian shopping sites

#### C. **Geographic/Special Files** (Multiple variants)
Files organized by geography or special purposes.
- **Examples:**
  - `geolocation-cn` - Sites with access points in China mainland
  - `geolocation-!cn` - Sites outside China mainland
  - `tld-cn` - Chinese TLDs (.cn, .中国, etc.)
  - `private` - Private/special-use domain names

### 3.3 File Naming Conventions

1. **Basic format:** `name` (company/entity name)
   - All lowercase, no spaces
   - Examples: `google`, `netflix`, `twitter`

2. **Category format:** `category-purpose[-region]`
   - `category-ads` - General ads
   - `category-media-cn` - Media specific to China
   - `category-ai-chat-!cn` - AI chat services outside China
   - Suffixes: `-cn` (China), `-!cn` (Not China), `-ir` (Iran), `-ru` (Russia), `-jp` (Japan), etc.

3. **Geographic format:** `geolocation-region`
   - `geolocation-cn` - China
   - `geolocation-!cn` - Not China

4. **Special format:** `tld-cn`, `private`

## 4. Domain File Format

Files contain domain rules in plaintext format with the following syntax:

### 4.1 Syntax Elements

```
# Comments - ignored during processing
include:another-file                                    # Include all domains from another file
domain:google.com @attr1 @attr2                        # Subdomain rule with attributes
full:analytics.google.com @ads                         # Full domain rule with attributes
keyword:google                                         # Keyword matching rule
regexp:^odd[1-7]\.example\.org(\.[a-z]{2})?$         # Regex pattern matching
```

### 4.2 Rule Types

| Type | Prefix | Meaning | Example |
|------|--------|---------|---------|
| **Subdomain** | `domain:` (optional) | Matches domain and all subdomains | `domain:google.com` matches google.com, www.google.com, etc. |
| **Full Domain** | `full:` | Exact domain match only | `full:analytics.google.com` matches only that exact domain |
| **Keyword** | `keyword:` | Substring match anywhere in domain | `keyword:google` matches any domain containing "google" |
| **Regex** | `regexp:` | Regular expression pattern | `regexp:^odd[1-7]\.example\.org` |

### 4.3 Attributes (Metadata Tags)

Attributes begin with `@` and denote sub-categories or special flags:

| Attribute | Meaning |
|-----------|---------|
| `@ads` | Advertising/tracking domains |
| `@cn` | Available/has access points in China mainland |
| `@-!cn` | Excluded from non-China lists |
| Custom | Any attribute can be used for filtering |

**Example:** `google.cn @cn` means China-based Google domain

### 4.4 Inclusions (Data Management)

The `include:` directive includes domains from another file:

```
include:another-file                    # Include all domains
include:another-file @attr1             # Include only domains with @attr1
include:another-file @attr1 @-attr2     # Complex: with attr1 AND without attr2
```

**Example from category-media:**
```
include:category-tech-media
include:bbc
include:cnn
include:forbes
```

This means category-media includes all domains from category-tech-media, plus specific company lists like bbc, cnn, forbes.

## 5. File Format Examples

### Example 1: Simple Company List (netflix)
```
fast.com
netflix.ca
netflix.com
netflix.net
netflixinvestor.com
netflixtechblog.com
nflxext.com
nflximg.com
nflximg.net
nflxsearch.net
nflxso.net
nflxvideo.net

# DNS test
netflixdnstest0.com
...

# regular expression
regexp:(^|\.)apiproxy-device-prod-nlb-.+\.amazonaws\.com$
regexp:(^|\.)apiproxy-website-nlb-prod-.+\.amazonaws\.com$

# Full
full:netflix.com.edgesuite.net
```

### Example 2: Complex Company List with Attributes (google - 745 lines)
```
# List of all domains being operated by Google Inc.
include:android
include:blogspot
include:dart
...
# .chrome domains
chrome
# .gmail domains
gmail
...
# Google country-specific domains
google.com
google.cn @cn                          # China-specific
google.co.uk
...
# Ads/tracking section
2mdn-cn.net @ads
admob.com @ads
adsense.com @ads
doubleclick.net @ads
analytics.google.com @ads
...
# Domains available in China mainland
gvt1-cn.com @cn
gvt2-cn.com @cn
full:www.recaptcha.net @cn
```

### Example 3: Category Aggregation (category-ads - 50+ lines)
```
# This file contains domains that clearly serving ads
include:category-ads-ir

include:acfun @ads
include:adobe @ads
include:alibaba @ads
include:amazon @ads
include:apple @ads
...
```

### Example 4: Geographic File (geolocation-cn)
```
# List of all domains that have access point in China mainland
include:category-automobile-cn
include:category-blog-cn
include:category-dev-cn
...
include:category-bank-cn
include:category-securities-cn
include:eastmoney @-!cn
...
sensorsdata.cn
```

### Example 5: TLD List (tld-cn)
```
# Reference: https://en.wikipedia.org/wiki/List_of_Internet_top-level_domains

alibaba
alipay
baidu
citic
cn
...
xn--fiqs8s # .中国
xn--fiqz9s # .中國
xn--zfr164b # .政务
```

## 6. Complete Category List (108 Categories)

### General Categories
- `category-acg` - Anime, Comics, Games
- `category-ads` - Advertisements (master list)
- `category-ads-all` - All ads including regional
- `category-ads-ir` - Iranian ads
- `category-anticensorship` - Anti-censorship tools
- `category-antivirus` - Antivirus/security software
- `category-browser-!cn` - Browsers (non-China)
- `category-cdn-!cn` - CDN services (non-China)
- `category-cdn-cn` - CDN services (China)
- `category-communication` - Communication platforms
- `category-companies` - General company domains
- `category-container` - Container/Docker services
- `category-cryptocurrency` - Crypto exchanges & services
- `category-dev` - Software development resources
- `category-dev-cn` - Dev resources (China)
- `category-documents-cn` - Document services (China)
- `category-entertainment` - Entertainment platforms
- `category-ecommerce` - E-commerce sites
- `category-finance` - Financial services
- `category-forums` - Discussion forums
- `category-games` - Gaming platforms
- `category-games-!cn` - Games (non-China)
- `category-games-cn` - Games (China)
- `category-media` - News & media outlets
- `category-media-cn` - Media (China)
- `category-media-ir` - Media (Iran)
- `category-novel` - Online novel/fiction sites
- `category-porn` - Adult content
- `category-proxy-tunnels` - Proxy/tunnel services
- `category-social-media-!cn` - Social media (non-China)
- `category-social-media-cn` - Social media (China)
- `category-social-media-ir` - Social media (Iran)
- `category-vpnservices` - VPN providers
- `category-wiki-cn` - Wiki sites (China)

### Region-Specific Categories
- `category-ai-!cn` - AI services (non-China)
- `category-ai-chat-!cn` - AI chat (non-China)
- `category-ai-cn` - AI services (China)
- `category-automobile-cn` - Auto industry (China)
- `category-bank-cn` - Banks (China)
- `category-bank-ir` - Banks (Iran)
- `category-bank-jp` - Banks (Japan)
- `category-bank-mm` - Banks (Myanmar)
- `category-bank-ru` - Banks (Russia)
- `category-blog-cn` - Blogs (China)
- `category-bourse-ir` - Stock exchanges (Iran)
- `category-education-cn` - Education (China)
- `category-education-ir` - Education (Iran)
- `category-electronic-cn` - Electronics (China)
- `category-ecommerce-ru` - E-commerce (Russia)
- `category-entertainment-cn` - Entertainment (China)
- `category-entertainment-ru` - Entertainment (Russia)
- `category-food-cn` - Food services (China)
- `category-forums-ir` - Forums (Iran)
- `category-gov-ir` - Government (Iran)
- `category-gov-ru` - Government (Russia)
- `category-ir` - General Iran
- `category-ru` - General Russia
- `category-scholar-!cn` - Academic (non-China)
- `category-scholar-cn` - Academic (China)
- `category-scholar-ir` - Academic (Iran)
- `category-scholar-uk` - Academic (UK)

### Specialized/Functional Categories
- `category-android-app-download` - Android app stores
- `category-cas` - Central Authentication Services
- `category-ddns` - Dynamic DNS services
- `category-doh` - DNS-over-HTTPS servers
- `category-emby` - Emby-related
- `category-enhance-gaming` - Gaming acceleration
- `category-enterprise-query-platform-cn` - Enterprise queries (China)
- `category-game-accelerator-cn` - Game acceleration (China)
- `category-game-platforms-download` - Game platform downloads
- `category-hospital-cn` - Hospitals (China)
- `category-httpdns-cn` - HTTP DNS (China)
- `category-insurance-ir` - Insurance (Iran)
- `category-ip-geo-detect` - IP geolocation detection
- `category-ipfs` - IPFS and related
- `category-logistics-cn` - Logistics (China)
- `category-mobile-repair` - Mobile repair services
- `category-mooc-cn` - Online courses (China)
- `category-netdisk-cn` - Cloud storage (China)
- `category-network-security-cn` - Network security (China)
- `category-news-ir` - News (Iran)
- `category-number-verification-cn` - Phone verification (China)
- `category-olympiad-in-informatics` - Programming olympiad
- `category-orgs` - Organization domains
- `category-outsource-cn` - Outsourcing (China)
- `category-password-management` - Password managers
- `category-payment-ir` - Payment services (Iran)
- `category-pt` - Private tracker sites
- `category-public-tracker` - Public tracker sites
- `category-remote-control` - Remote desktop/control
- `category-retail-ru` - Retail (Russia)
- `category-shopping-ir` - Shopping (Iran)
- `category-speedtest` - Speed test services
- `category-tech-ir` - Tech (Iran)
- `category-tech-media` - Tech news/media
- `category-tm` - Trademark sites
- `category-travel-ir` - Travel (Iran)
- `category-travel-ru` - Travel (Russia)
- `category-urlshortner` - URL shorteners
- `category-voip` - VOIP services
- `category-web-archive` - Web archive services
- `category-medicine-ru` - Medicine (Russia)

## 7. Metadata & Attributes

### 7.1 Existing Metadata

The project uses attributes (`@name`) to tag domains with metadata:

**Common Attributes:**
- `@ads` - Advertising/analytics/tracking domains
- `@cn` - Has access points or services in China mainland
- `@-!cn` - Exclusion marker (without non-China versions)

**Usage Examples:**
```
google.cn @cn                          # China-specific
doubleclick.net @ads                   # Advertising domain
include:google @ads                    # Include only Google ads domains
include:facebook @-!cn                 # Exclude from non-China versions
```

### 7.2 Missing Metadata

The project currently **DOES NOT** have:
- Description files explaining what each category contains
- Priority/importance tags
- Source attribution in most files
- Update timestamps
- Maintenance status
- Completeness metrics

Most files lack headers explaining their purpose. Only some have comments like:
```
# List of all domains being operated by Google Inc.
# This file contains domains that clearly serving ads
# List of all domains that have access point in China mainland
```

## 8. How Data is Used

### Processing Pipeline (from README & main.go):

1. **Read** - Read all files from data directory, ignore comments and empty lines
2. **Parse** - Parse domain rules, resolve inclusions and affiliations
3. **Deduplicate** - Remove duplicate entries and sort
4. **Convert** - Convert to V2Ray domain routing format:
   - `domain:` → sub-domain routing rule
   - `full:` → full domain routing rule
   - `keyword:` → plain domain routing rule
   - `regexp:` → regex domain routing rule
5. **Generate** - Create `dlc.dat` (binary protobuf format) and optional plain YAML

### Usage in V2Ray Config:

```json
{
  "routing": {
    "rules": [
      {
        "type": "field",
        "outboundTag": "Proxy",
        "domain": ["geosite:category-anticensorship", "geosite:google"]
      },
      {
        "type": "field",
        "outboundTag": "Direct",
        "domain": ["geosite:cn", "geosite:private"]
      }
    ]
  }
}
```

## 9. Key Statistics

| Metric | Count |
|--------|-------|
| Total files | 1,428 |
| Total lines | 40,772 |
| Category files | 108 |
| Company/entity files | ~1,200+ |
| Geographic files | 2 |
| Special files | ~118 |
| Attributes in use | 3+ main (@ads, @cn, @-!cn) |

## 10. Notable Observations

1. **Hierarchical Structure:** Categories aggregate company lists via `include:` directives
2. **International Support:** Multiple language TLDs (Chinese, Persian, Russian, etc.)
3. **Regional Variants:** Same categories have -cn, -ir, -ru, -jp variants
4. **Flexible Tagging:** Uses attributes for sub-categorization without separate files
5. **Maintenance Model:** Community-driven via pull requests with automated validation
6. **No Opinionated Stance:** Project emphasizes it's neutral - just data, not judgment
7. **Multiple Output Formats:** Binary (dlc.dat), YAML, and plaintext exports
8. **Verification:** Automated CI/CD via GitHub Actions to validate PRs

## 11. File Size Range

- **Smallest:** `0x0` (7 bytes - appears to be empty/placeholder)
- **Typical small:** 15-50 lines (most special domain lists)
- **Typical medium:** 50-500 lines (company lists, small categories)
- **Large:** 500-2,000+ lines (google, category-ads aggregations)
