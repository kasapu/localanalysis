# 🔍 Local Search Intelligence Agent

**Budget-Friendly Hyperlocal Market Research Tool**

Discover what people in specific neighborhoods are searching for to inform your content marketing and business strategies — starting with **$0 investment**.

---

## 🎯 What It Does

This agent gathers search data at the **neighborhood/ZIP code level** to help you:

- ✅ Identify what locals are searching for
- ✅ Discover trending topics and rising searches
- ✅ Extract common questions people ask
- ✅ Identify pain points and unmet needs
- ✅ Find content marketing opportunities
- ✅ Analyze local business competition
- ✅ Generate actionable insights and recommendations

**Example:** Analyze "Glennross" neighborhood in Columbus, Ohio (ZIP 43214) to understand local search patterns.

---

## 💰 Cost Structure

### FREE Tier (Start Here - $0/month)
- ✅ Google Trends (unlimited, no API key needed)
- ✅ Google Autocomplete (unlimited, no API key needed)
- ✅ Reddit API (free, optional registration for better limits)
- ✅ Google Maps Places API (28,000 requests/month free)

**You can get valuable insights with ZERO cost!**

### Budget Tier ($20/month)
Add one paid source for validation:
- DataForSEO ($20 = ~33,000 keywords with actual volumes)
- OR SerpAPI ($29/month for 5,000 searches)

### Premium Tier ($100+/month)
- SEMrush Local
- Ahrefs
- Full Google Ads Keyword Planner

---

## 🚀 Quick Start (FREE Tier)

### 1. Installation

```bash
# Clone or download this repository
cd localanalysis

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p logs cache exports reports
```

### 2. Configuration

The agent works **out of the box** with free sources. Edit `config.yaml` if you want to customize:

```yaml
tier: "free"  # Keep as "free" for $0 cost

default_location:
  neighborhood: "Glennross"
  city: "Columbus"
  state: "Ohio"
  zip_code: "43214"
```

### 3. Run Analysis

```bash
python agent.py
```

That's it! The agent will:
1. Analyze the configured location
2. Gather data from all free sources
3. Generate insights
4. Create HTML, CSV, and JSON reports

### 4. View Results

Open the generated HTML report in your browser:
- Location: `reports/local_search_intelligence_YYYYMMDD_HHMMSS.html`
- Beautiful, interactive report with all insights

---

## 📊 Data Sources

### Free Sources (Enabled by Default)

#### 1. Google Trends
- ✅ **Cost:** FREE
- ✅ **No API Key Required**
- Geographic trends by city
- Related queries (top & rising)
- Search interest over time
- Related topics

#### 2. Google Autocomplete
- ✅ **Cost:** FREE
- ✅ **No API Key Required**
- Generates 1000+ keyword variations
- Question-based queries
- "Near me" searches
- Local modifiers

#### 3. Reddit
- ✅ **Cost:** FREE
- ⚠️ **Optional:** Better limits with free app registration
- Local subreddit analysis
- Community questions
- Pain point identification
- Real user discussions

**How to get Reddit API (optional, takes 2 minutes):**
1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" → Select "script"
3. Copy `client_id` and `client_secret`
4. Add to `config.yaml`:
   ```yaml
   sources:
     reddit:
       client_id: "your_id_here"
       client_secret: "your_secret_here"
   ```

#### 4. Google Maps Places API
- ✅ **Cost:** FREE (28,000 requests/month)
- ⚠️ **Requires:** Free Google Cloud account (no credit card charged)
- Local business categories
- Competition analysis
- Review themes
- Business density

**How to get Google Maps API (5 minutes):**
1. Go to https://console.cloud.google.com/google/maps-apis/
2. Create project (free, no billing required for basic usage)
3. Enable "Places API"
4. Create API key
5. Add to `config.yaml`:
   ```yaml
   sources:
     google_maps_places:
       api_key: "your_key_here"
   ```

---

## 📋 Output & Reports

### HTML Report
Beautiful, interactive report with:
- 📊 Summary statistics
- 🔑 Top 50-100 keywords
- ❓ Common questions
- 📈 Rising trends
- 💡 Pain points
- 🎯 Opportunities
- ✍️ Content ideas
- 💭 Actionable recommendations

### CSV Export
Spreadsheet-friendly format:
- All keywords with frequency, confidence, sources
- Easy to import into Excel/Google Sheets
- Perfect for further analysis

### JSON Export
Full structured data:
- All insights in machine-readable format
- Use for custom analysis
- Integrate with other tools

---

## 🎓 Usage Examples

### Example 1: Analyze Default Location
```python
python agent.py
```

### Example 2: Custom Location
Edit `agent.py` and customize the `main()` function:

```python
results = agent.analyze_location(
    neighborhood="Short North",
    city="Columbus",
    state="Ohio",
    zip_code="43201",
    seed_keywords=['brewery', 'art', 'restaurant', 'nightlife']
)
```

### Example 3: Different City
```python
results = agent.analyze_location(
    city="Austin",
    state="Texas",
    zip_code="78701",
    seed_keywords=['food truck', 'music venue', 'tech company']
)
```

---

## 🔧 Advanced Configuration

### Caching
Smart caching prevents redundant API calls:

```yaml
cache:
  enabled: true
  ttl_hours: 24  # Cache data for 24 hours
```

Clear cache:
```python
from utils.cache_manager import CacheManager
cache = CacheManager()
cache.clear_all()
```

### Rate Limiting
Automatic rate limiting protects APIs:

```yaml
sources:
  google_trends:
    rate_limit: 10  # Requests per minute

  reddit:
    rate_limit: 60  # Reddit API limit
```

### Custom Seed Keywords
Research specific categories:

```python
seed_keywords = [
    # Food & Dining
    'restaurant', 'pizza', 'coffee', 'breakfast',

    # Services
    'plumber', 'electrician', 'lawyer', 'dentist',

    # Retail
    'grocery', 'hardware store', 'pharmacy',

    # Recreation
    'gym', 'yoga', 'park', 'playground'
]
```

---

## 💡 Upgrading to Paid Sources (Optional)

### When to Consider Paid Sources

After running the FREE tier, you might want actual search volumes. The free tier gives you:
- ✅ Relative search interest (Google Trends)
- ✅ Real questions people ask (Reddit)
- ✅ Keyword suggestions (Autocomplete)
- ❌ Exact monthly search volumes

To add exact volumes:

### Option 1: DataForSEO (Best Value)
- **Cost:** Pay-as-you-go ($0.0006/keyword)
- **Budget:** $20 = ~33,000 keywords
- **Setup:**

```yaml
tier: "budget"

sources:
  dataforseo:
    enabled: true
    api_key: "your_key"
    api_password: "your_password"
```

### Option 2: SerpAPI
- **Cost:** $29/month for 5,000 searches
- **Setup:**

```yaml
sources:
  serpapi:
    enabled: true
    api_key: "your_key"
```

**The agent will warn you before spending money and show cost estimates!**

---

## 📈 Understanding Results

### Confidence Scores
- **High (0.7-1.0):** Multiple sources confirm this insight
- **Medium (0.4-0.6):** Confirmed by 1-2 sources
- **Low (0.1-0.3):** Single source, needs validation

### Rising Score
Google Trends shows how fast a term is growing:
- **1000+:** Breakout trend (exponential growth)
- **100-999:** Very rapid growth
- **50-99:** Rapid growth
- **< 50:** Moderate growth

### Intent Categories
- **Local:** "near me", location-specific
- **Informational:** "how to", "what is"
- **Commercial:** "best", "top", "review"
- **Transactional:** "buy", "order", "book"
- **Navigational:** "website", "hours", "address"

---

## 🐛 Troubleshooting

### "No results found"
- Check internet connection
- Verify location spelling
- Try broader seed keywords
- Check if sources are enabled in config

### "Rate limit exceeded"
- Wait a few minutes
- Caching will help on retry
- Adjust rate limits in config

### "Google Trends no data"
- Location might be too small
- Try city-level instead of neighborhood
- Use more popular seed keywords

### "Reddit empty"
- Subreddit might not exist
- Try related subreddits
- Check config for correct subreddit names

---

## 🔒 Privacy & Ethics

- ✅ Uses only public data
- ✅ No personal information collected
- ✅ Respects robots.txt and rate limits
- ✅ Caching reduces API load
- ✅ Educational and commercial use allowed

---

## 🗺️ Roadmap

### Upcoming Features
- [ ] Bing Webmaster Tools integration
- [ ] AnswerThePublic API
- [ ] AlsoAsked.com integration
- [ ] Local news scraping
- [ ] Seasonal trend detection
- [ ] Competitor keyword analysis
- [ ] Email report delivery
- [ ] Web dashboard interface

---

## 📊 Sample Results (Glennross Example)

When analyzing Glennross, Columbus OH, you might discover:

**Top Local Searches:**
- "restaurants near Glennross"
- "Glennross park"
- "43214 schools"
- "Columbus north side"

**Rising Trends:**
- "new restaurant opening"
- "bike trails Columbus"
- "local farmers market"

**Pain Points:**
- "Where to find good pizza in Glennross?"
- "Need plumber near 43214"
- "Best coffee shop north Columbus"

**Content Opportunities:**
- Write: "Complete Guide to Dining in Glennross"
- Create: "Top 10 Parks in North Columbus"
- Publish: "43214 Neighborhood Guide"

---

## 💻 System Requirements

- Python 3.8+
- Internet connection
- 100MB disk space
- Works on: Windows, Mac, Linux

---

## 📞 Support

- **Issues:** Report bugs via GitHub Issues
- **Questions:** Check FAQ in docs
- **Contributions:** Pull requests welcome!

---

## 📜 License

MIT License - Free for personal and commercial use

---

## 🙏 Credits

Built with:
- pytrends (Google Trends)
- praw (Reddit API)
- geopy (Geocoding)
- requests (HTTP)
- and more amazing open-source libraries

---

## 🎯 Next Steps

1. ✅ Run the FREE tier analysis
2. ✅ Review the HTML report
3. ✅ Export data to CSV for deeper analysis
4. ✅ Identify your top content opportunities
5. ✅ Create content based on insights
6. ✅ Run monthly to track trends
7. 🤔 Consider paid tier if you need search volumes

**Start with $0. Scale as you see value.**

---

Made with ❤️ for local businesses and content marketers
