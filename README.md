# Carfax Car Scraper

A working scraper that gets all cars from all pages on Carfax using their API.

## Quick Start

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the scraper:**

   ```bash
   python carfax_helix_scraper.py
   ```

3. **Results:**
   - Data saved to `carfax_helix_cars_data.json`
   - Scrapes all available pages automatically
   - Extracts comprehensive car information

## Files

- `carfax_helix_scraper.py` - The working scraper
- `carfax_helix_cars_data.json` - Scraped data output
- `requirements.txt` - Dependencies

## How It Works

Uses the discovered Carfax API endpoint:

```
https://helix.carfax.com/search/v2/vehicles
```

Automatically handles pagination by incrementing the `page` parameter until no more results are found.

## Customization

Edit the URL in `main()` function to scrape different car makes/models:

```python
url = "https://www.carfax.com/Used-Acura-ADX_w10920"  # Change this
```
