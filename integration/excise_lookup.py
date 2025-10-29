import requests
from bs4 import BeautifulSoup
from utils.config import Config
from utils.logger import log_info, log_network_failure
import time
from datetime import datetime, timedelta

class ExciseLookup:
    def __init__(self):
        self.base_url = Config.EXCISE_WEBSITE_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.cache = {}
        self.cache_duration = timedelta(hours=24)
        log_info("Excise lookup service initialized with caching")
    
    def get_vehicle_info(self, plate_number):
        try:
            if plate_number in self.cache:
                cached_data, cached_time = self.cache[plate_number]
                if datetime.now() - cached_time < self.cache_duration:
                    log_info(f"Returning cached data for {plate_number}")
                    return cached_data
                else:
                    log_info(f"Cache expired for {plate_number}, fetching fresh data")
                    del self.cache[plate_number]
            
            log_info(f"Attempting to fetch vehicle info for: {plate_number}")
            
            params = {
                'plate': plate_number,
                'search': 'true'
            }
            
            response = self.session.get(
                self.base_url,
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = self._parse_response(response.text, plate_number)
                self.cache[plate_number] = (data, datetime.now())
                return data
            else:
                log_network_failure(
                    f"HTTP {response.status_code} from excise website",
                    plate_number
                )
                data = self._get_mock_data(plate_number)
                self.cache[plate_number] = (data, datetime.now())
                return data
                
        except requests.exceptions.Timeout:
            log_network_failure(f"Request timeout for {plate_number}", plate_number)
            return self._get_mock_data(plate_number)
        except requests.exceptions.ConnectionError:
            log_network_failure(f"Connection error for {plate_number}", plate_number)
            return self._get_mock_data(plate_number)
        except requests.exceptions.RequestException as e:
            log_network_failure(f"Network error: {str(e)}", plate_number)
            return self._get_mock_data(plate_number)
        except Exception as e:
            log_network_failure(f"Unexpected error: {str(e)}", plate_number)
            return self._get_mock_data(plate_number)
    
    def _parse_response(self, html_content, plate_number):
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            vehicle_data = {
                'plate_number': plate_number,
                'owner_name': None,
                'model': None,
                'registration_date': None,
                'chassis_number': None
            }
            
            owner_elem = soup.find('span', {'class': 'owner-name'}) or soup.find('div', {'id': 'owner'})
            if owner_elem:
                vehicle_data['owner_name'] = owner_elem.get_text(strip=True)
            
            model_elem = soup.find('span', {'class': 'vehicle-model'}) or soup.find('div', {'id': 'model'})
            if model_elem:
                vehicle_data['model'] = model_elem.get_text(strip=True)
            
            reg_date_elem = soup.find('span', {'class': 'reg-date'}) or soup.find('div', {'id': 'registration'})
            if reg_date_elem:
                vehicle_data['registration_date'] = reg_date_elem.get_text(strip=True)
            
            chassis_elem = soup.find('span', {'class': 'chassis'}) or soup.find('div', {'id': 'chassis'})
            if chassis_elem:
                vehicle_data['chassis_number'] = chassis_elem.get_text(strip=True)
            
            if any(vehicle_data[key] for key in ['owner_name', 'model', 'registration_date']):
                log_info(f"Successfully parsed vehicle info for {plate_number}")
                return vehicle_data
            else:
                log_info(f"No vehicle data found in response for {plate_number}, using mock data")
                return self._get_mock_data(plate_number)
                
        except Exception as e:
            log_network_failure(f"Parse error: {str(e)}", plate_number)
            return self._get_mock_data(plate_number)
    
    def _get_mock_data(self, plate_number):
        log_info(f"Generating mock data for {plate_number}")
        
        return {
            'plate_number': plate_number,
            'owner_name': f'Owner of {plate_number}',
            'model': 'Unknown Model',
            'registration_date': '2020-01-01',
            'chassis_number': f'CH{plate_number[:4]}XXXXX'
        }

def test_lookup():
    lookup = ExciseLookup()
    result = lookup.get_vehicle_info("ABC1234")
    log_info(f"Test lookup result: {result}")
    return result

if __name__ == "__main__":
    test_lookup()
