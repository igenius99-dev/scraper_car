#!/usr/bin/env python3
"""
Carfax Helix API Scraper
Uses the discovered helix.carfax.com API endpoint to scrape all pages
"""

import requests
import json
import time
from datetime import datetime
from urllib.parse import urlparse, parse_qs, urlencode

class CarfaxHelixScraper:
    def __init__(self):
        self.session = requests.Session()
        # Headers based on the discovered API
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.carfax.com/',
            'Origin': 'https://www.carfax.com',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'cross-site',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache'
        })
        self.cars_data = []
        self.api_base_url = "https://helix.carfax.com/search/v2/vehicles"
    
    def extract_search_params_from_url(self, url):
        """Extract search parameters from the Carfax URL"""
        # Example: https://www.carfax.com/Used-Acura-ADX_w10920
        parsed = urlparse(url)
        path_parts = parsed.path.strip('/').split('/')
        
        if len(path_parts) >= 1:
            # Handle different URL formats
            if path_parts[0].startswith('Used-'):
                make_model = path_parts[0][5:]  # Remove 'Used-' prefix
            elif len(path_parts) >= 2 and path_parts[0] == 'Used':
                make_model = path_parts[1]
            else:
                make_model = path_parts[0]
            
            # Split make and model
            parts = make_model.split('-', 1)
            if len(parts) >= 2:
                make = parts[0]
                model = parts[1].split('_')[0]  # Remove suffix like "_w10920"
                return {
                    'make': make,
                    'model': model,
                    'vehicleCondition': 'USED'
                }
        
        return {}
    
    def build_api_params(self, search_params, page=1, rows=24):
        """Build API parameters based on the discovered endpoint"""
        # Default parameters based on the discovered URL
        params = {
            'zip': '85281',  # Default zip, can be overridden
            'radius': 3000,
            'sort': 'BEST',
            'certified': 'false',
            'vehicleCondition': 'USED',
            'rows': rows,
            'mpgCombinedMin': 0,
            'page': page,
            'dynamicRadius': 'false',
            'fetchImageLimit': 6,
            'tpPositions': '1,2,3'
        }
        
        # Add search parameters
        params.update(search_params)
        
        # Add urlInfo if we have make and model
        if 'make' in search_params and 'model' in search_params:
            params['urlInfo'] = f"{search_params['make']}-{search_params['model']}_w10920"
        
        return params
    
    def extract_cars_from_response(self, data):
        """Extract car data from API response"""
        cars = []
        
        if not isinstance(data, dict) or 'listings' not in data:
            return cars
        
        for listing in data['listings']:
            if not isinstance(listing, dict):
                continue
            
            # Extract dealer information
            dealer = listing.get('dealer', {})
            
            # Extract car data
            car_data = {
                'vin': listing.get('vin', ''),
                'year': str(listing.get('year', '')),
                'make': listing.get('make', ''),
                'model': listing.get('model', ''),
                'trim': listing.get('trim', ''),
                'sub_trim': listing.get('subTrim', ''),
                'price': self.format_price(listing.get('currentPrice', '')),
                'list_price': self.format_price(listing.get('listPrice', '')),
                'mileage': self.format_mileage(listing.get('mileage', '')),
                'location': f"{dealer.get('city', '')}, {dealer.get('state', '')}",
                'dealer': dealer.get('name', ''),
                'dealer_address': f"{dealer.get('address', '')}, {dealer.get('city', '')}, {dealer.get('state', '')} {dealer.get('zip', '')}",
                'dealer_phone': dealer.get('phone', ''),
                'dealer_rating': dealer.get('dealerAverageRating', ''),
                'dealer_review_count': dealer.get('dealerReviewCount', ''),
                'exterior_color': listing.get('exteriorColor', ''),
                'interior_color': listing.get('interiorColor', ''),
                'engine': listing.get('engine', ''),
                'displacement': listing.get('displacement', ''),
                'transmission': listing.get('transmission', ''),
                'drivetrain': listing.get('drivetype', ''),
                'fuel_type': listing.get('fuel', ''),
                'mpg_city': listing.get('mpgCity', ''),
                'mpg_highway': listing.get('mpgHighway', ''),
                'body_style': listing.get('bodytype', ''),
                'vehicle_condition': listing.get('vehicleCondition', ''),
                'stock_number': listing.get('stockNumber', ''),
                'listing_url': listing.get('vdpUrl', ''),
                'image_url': self.get_image_url(listing.get('images', {})),
                'image_count': listing.get('imageCount', ''),
                'top_options': listing.get('topOptions', []),
                'no_accidents': listing.get('noAccidents', ''),
                'service_records': listing.get('serviceRecords', ''),
                'first_seen': listing.get('firstSeen', ''),
                'distance_to_dealer': listing.get('distanceToDealer', ''),
                'record_type': listing.get('recordType', ''),
                'advantage': listing.get('advantage', ''),
                'scraped_at': datetime.now().isoformat()
            }
            
            # Add monthly payment estimate if available
            monthly_payment = listing.get('monthlyPaymentEstimate', {})
            if monthly_payment:
                car_data['monthly_payment'] = {
                    'amount': monthly_payment.get('monthlyPayment', ''),
                    'down_payment': monthly_payment.get('downPaymentAmount', ''),
                    'loan_amount': monthly_payment.get('loanAmount', ''),
                    'interest_rate': monthly_payment.get('interestRate', ''),
                    'term_months': monthly_payment.get('termInMonths', '')
                }
            
            # Add accident and service history
            accident_history = listing.get('accidentHistory', {})
            if accident_history:
                car_data['accident_history'] = {
                    'text': accident_history.get('text', ''),
                    'summary': accident_history.get('accidentSummary', [])
                }
            
            service_history = listing.get('serviceHistory', {})
            if service_history:
                car_data['service_history'] = {
                    'text': service_history.get('text', ''),
                    'count': service_history.get('number', ''),
                    'history': service_history.get('history', [])
                }
            
            if car_data['vin']:
                cars.append(car_data)
        
        return cars
    
    def get_image_url(self, images_data):
        """Extract the best image URL from images data"""
        if not isinstance(images_data, dict):
            return ''
        
        # Try to get the first photo
        first_photo = images_data.get('firstPhoto', {})
        if first_photo:
            return first_photo.get('medium', first_photo.get('large', ''))
        
        # Fallback to base URL
        base_url = images_data.get('baseUrl', '')
        if base_url:
            return f"{base_url}1/344x258"
        
        return ''
    
    def format_price(self, price):
        """Format price consistently"""
        if not price:
            return ''
        
        if isinstance(price, (int, float)):
            return f"${price:,.0f}"
        
        price_str = str(price)
        if '$' not in price_str and price_str.isdigit():
            return f"${price_str}"
        
        return price_str
    
    def format_mileage(self, mileage):
        """Format mileage consistently"""
        if not mileage:
            return ''
        
        if isinstance(mileage, (int, float)):
            return f"{mileage:,.0f} miles"
        
        mileage_str = str(mileage)
        if 'miles' not in mileage_str.lower() and mileage_str.isdigit():
            return f"{mileage_str} miles"
        
        return mileage_str
    
    def scrape_page(self, search_params, page=1, rows=24):
        """Scrape a single page from the API"""
        try:
            params = self.build_api_params(search_params, page, rows)
            
            print(f"Fetching page {page} with {rows} results...")
            print(f"API URL: {self.api_base_url}")
            print(f"Parameters: {params}")
            
            response = self.session.get(self.api_base_url, params=params, timeout=10)
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                print(f"Response headers: {dict(response.headers)}")
                
                # The requests library should handle gzip decompression automatically
                # But let's try to get the raw content first
                try:
                    # Try to get JSON directly
                    data = response.json()
                    cars = self.extract_cars_from_response(data)
                    print(f"Found {len(cars)} cars on page {page}")
                    return cars, data
                except json.JSONDecodeError as e:
                    print(f"JSON decode error: {e}")
                    
                    # Try manual decompression - check for Brotli compression
                    content_encoding = response.headers.get('content-encoding', '')
                    print(f"Content encoding: {content_encoding}")
                    
                    if content_encoding == 'br':
                        # Brotli compression
                        try:
                            import brotli
                            content = brotli.decompress(response.content).decode('utf-8')
                            print(f"Brotli decompressed content length: {len(content)}")
                            print(f"Content preview: {content[:200]}...")
                            
                            data = json.loads(content)
                            cars = self.extract_cars_from_response(data)
                            print(f"Found {len(cars)} cars on page {page}")
                            return cars, data
                        except ImportError:
                            print("Brotli library not installed. Install with: pip install brotli")
                            return [], None
                        except Exception as brotli_error:
                            print(f"Brotli decompression error: {brotli_error}")
                            return [], None
                    elif content_encoding == 'gzip':
                        # Gzip compression
                        import gzip
                        try:
                            content = gzip.decompress(response.content).decode('utf-8')
                            print(f"Gzip decompressed content length: {len(content)}")
                            print(f"Content preview: {content[:200]}...")
                            
                            data = json.loads(content)
                            cars = self.extract_cars_from_response(data)
                            print(f"Found {len(cars)} cars on page {page}")
                            return cars, data
                        except Exception as gzip_error:
                            print(f"Gzip decompression error: {gzip_error}")
                            return [], None
                    else:
                        print(f"Unknown compression: {content_encoding}")
                        print(f"Raw response bytes: {response.content[:100]}")
                        return [], None
            else:
                print(f"Error: {response.status_code} - {response.text[:500]}")
                return [], None
                
        except requests.RequestException as e:
            print(f"Request error: {e}")
            return [], None
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            return [], None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return [], None
    
    def scrape_all_pages(self, search_params, max_pages=50, rows=24):
        """Scrape all pages of results"""
        all_cars = []
        page = 1
        
        while page <= max_pages:
            print(f"\n--- Page {page} ---")
            
            cars, response_data = self.scrape_page(search_params, page, rows)
            
            if not cars:
                print(f"No cars found on page {page}, stopping...")
                break
            
            all_cars.extend(cars)
            
            # Check if we've reached the last page
            if response_data and 'facets' in response_data:
                # Look for total count in facets or other indicators
                total_count = 0
                for facet_name, facet_data in response_data['facets'].items():
                    if isinstance(facet_data, dict) and 'facets' in facet_data:
                        for facet in facet_data['facets']:
                            if facet.get('name') == 'Used':
                                total_count = facet.get('value', 0)
                                break
                
                if total_count > 0:
                    total_pages = (total_count + rows - 1) // rows
                    print(f"Total results: {total_count}, Total pages: {total_pages}")
                    
                    if page >= total_pages:
                        print("Reached last page, stopping...")
                        break
            
            page += 1
            
            # Be respectful - add delay between requests
            time.sleep(2)
        
        return all_cars
    
    def save_to_json(self, cars_data, filename='carfax_helix_cars_data.json'):
        """Save car data to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(cars_data, f, indent=2, ensure_ascii=False)
            print(f"Data saved to {filename}")
        except Exception as e:
            print(f"Error saving to JSON: {e}")
    
    def run(self, url, max_pages=50, rows=24):
        """Main method to run the scraper"""
        print("Starting Carfax Helix API Scraper...")
        print(f"Target URL: {url}")
        print("-" * 60)
        
        # Extract search parameters
        search_params = self.extract_search_params_from_url(url)
        print(f"Extracted search parameters: {search_params}")
        
        if not search_params:
            print("Could not extract search parameters from URL")
            return []
        
        # Scrape all pages
        all_cars = self.scrape_all_pages(search_params, max_pages, rows)
        
        # Remove duplicates based on VIN
        unique_cars = []
        seen_vins = set()
        for car in all_cars:
            if car['vin'] and car['vin'] not in seen_vins:
                unique_cars.append(car)
                seen_vins.add(car['vin'])
        
        print("-" * 60)
        print(f"Scraping completed!")
        print(f"Total cars found: {len(unique_cars)}")
        
        # Save to JSON file
        self.save_to_json(unique_cars)
        
        # Display summary
        print(f"\nCars Data Summary:")
        for i, car in enumerate(unique_cars[:5], 1):
            print(f"{i}. {car['year']} {car['make']} {car['model']} {car['trim']} - {car['price']} - {car['mileage']} - {car['location']}")
        
        if len(unique_cars) > 5:
            print(f"... and {len(unique_cars) - 5} more cars")
        
        return unique_cars

def main():
    # Target URL
    url = "https://www.carfax.com/Used-Acura-ADX_w10920"
    
    # Create scraper instance and run
    scraper = CarfaxHelixScraper()
    cars_data = scraper.run(url, max_pages=10, rows=24)  # Adjust max_pages as needed
    
    # Additional console output
    print(f"\nAll cars data has been saved to 'carfax_helix_cars_data.json'")
    print(f"Total cars scraped: {len(cars_data)}")

if __name__ == "__main__":
    main()
