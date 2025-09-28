# Carfax Tempe Area Scraper

A simple scraper that searches for cars within 200 miles of Tempe, Arizona using the Carfax API.

## Quick Start

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Edit the configuration file:**

   Edit `config.json` to set your desired make and model:

   ```json
   {
     "search_config": {
       "make": "Honda",
       "model": "Civic",
       "max_pages": 10,
       "rows_per_page": 24
     },
     "location_config": {
       "zip_code": "85281",
       "city": "Tempe",
       "state": "AZ",
       "radius_miles": 200
     },
     "output_config": {
       "save_to_json": true,
       "filename": "carfax_search_results.json"
     }
   }
   ```

3. **Run the scraper:**
   ```bash
   python carfax_tempe_scraper.py
   ```

## Results

- Data saved to `carfax_search_results.json` (single file, replaced with each search)
- Searches within 200 miles of Tempe, AZ (85281)
- Shows distance from Tempe for each car
- Extracts comprehensive car information

## Configuration

### `search_config`

- `make`: Car manufacturer (e.g., "Honda")
- `model`: Car model (e.g., "Civic")
- `max_pages`: Maximum pages to scrape
- `rows_per_page`: Results per page

### `location_config`

- `zip_code`: Search center zip code
- `city`: City name
- `state`: State abbreviation
- `radius_miles`: Search radius in miles

### `output_config`

- `save_to_json`: Whether to save results
- `filename`: Output filename (single file, replaced with each search)

## Files

- `carfax_tempe_scraper.py` - Main scraper script
- `config.json` - Configuration file
- `carfax_search_results.json` - Output file (created after running)
- `requirements.txt` - Dependencies

## Usage

Simply edit the `make` and `model` in `config.json` and run the scraper. Each search replaces the previous results in the same JSON file.
