# 🚀 Quick Start Guide

Get insights in 5 minutes with **$0 investment**!

## Step 1: Install Dependencies (2 minutes)

```bash
pip install -r requirements.txt
```

## Step 2: Run Test (30 seconds)

```bash
python test_agent.py
```

You should see:
```
🎉 All tests passed! System is ready to use.
```

## Step 3: Run Analysis (2-3 minutes)

```bash
python agent.py
```

The agent will:
- ✅ Analyze Glennross, Columbus OH (default location)
- ✅ Gather data from FREE sources (Google Trends, Autocomplete, Reddit)
- ✅ Generate insights and recommendations
- ✅ Create HTML, CSV, and JSON reports

## Step 4: View Results

Open the HTML report:
```bash
# The exact filename will be shown in the output
# Example: reports/local_search_intelligence_20241116_143022.html
```

Or check exports:
```bash
ls -la exports/
# keywords_*.csv - Excel-friendly keyword list
# full_report_*.json - Complete data in JSON
```

## That's It!

You've just completed a hyperlocal market research analysis with **ZERO cost**.

---

## Next Steps

### Customize Location

Edit `config.yaml`:
```yaml
default_location:
  neighborhood: "Your Neighborhood"
  city: "Your City"
  state: "Your State"
  zip_code: "12345"
```

Then run again:
```bash
python agent.py
```

### Add Custom Keywords

Edit `agent.py` - find the `main()` function and customize:

```python
results = agent.analyze_location(
    seed_keywords=['your', 'custom', 'keywords']
)
```

### Analyze Different Location

```python
# In agent.py, replace the call to agent.analyze_location()
results = agent.analyze_location(
    neighborhood="Short North",
    city="Columbus",
    state="Ohio",
    zip_code="43201",
    seed_keywords=['brewery', 'art gallery', 'restaurant']
)
```

---

## Optional: Add API Keys for More Data

### Reddit API (FREE - 2 minutes setup)

1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" → Select "script"
3. Add to `config.yaml`:

```yaml
sources:
  reddit:
    client_id: "your_client_id"
    client_secret: "your_client_secret"
```

### Google Maps API (FREE tier - 5 minutes setup)

1. Go to https://console.cloud.google.com/
2. Create project (no billing required for basic usage)
3. Enable "Places API"
4. Create API key
5. Add to `config.yaml`:

```yaml
sources:
  google_maps_places:
    api_key: "your_api_key"
```

---

## Troubleshooting

**No internet connection?**
- The agent requires internet to fetch data

**Rate limit errors?**
- Wait a few minutes and retry
- The cache will help on retry

**No results?**
- Try broader seed keywords
- Check that location spelling is correct

**Import errors?**
- Run: `pip install -r requirements.txt`

---

## What You Get (FREE Tier)

- ✅ 50-100 local keywords with confidence scores
- ✅ Common questions people ask
- ✅ Rising trends in your area
- ✅ Pain points and unmet needs
- ✅ Content marketing opportunities
- ✅ Business opportunity suggestions
- ✅ Actionable recommendations
- ✅ Beautiful HTML report
- ✅ CSV/JSON exports for further analysis

**Total cost: $0**

---

## Want More?

Read the full [README.md](README.md) for:
- Detailed configuration options
- Adding paid data sources
- Understanding confidence scores
- Advanced customization
- API reference

---

Made with ❤️ for local businesses
