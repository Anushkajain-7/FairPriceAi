import pandas as pd
import numpy as np
import random
import os

INDIAN_CITIES = [
    {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777, "pop": 20411000, "multiplier": 3.2},
    {"name": "Delhi", "lat": 28.7041, "lon": 77.1025, "pop": 31181000, "multiplier": 2.6},
    {"name": "Bangalore", "lat": 12.9716, "lon": 77.5946, "pop": 12765000, "multiplier": 2.3},
    {"name": "Hyderabad", "lat": 17.3850, "lon": 78.4867, "pop": 10269000, "multiplier": 2.0},
    {"name": "Chennai", "lat": 13.0827, "lon": 80.2707, "pop": 11237000, "multiplier": 1.9},
    {"name": "Kolkata", "lat": 22.5726, "lon": 88.3639, "pop": 14974000, "multiplier": 1.5},
    {"name": "Pune", "lat": 18.5204, "lon": 73.8567, "pop": 6808000, "multiplier": 1.8},
    {"name": "Ahmedabad", "lat": 23.0225, "lon": 72.5714, "pop": 8253000, "multiplier": 1.4},
    {"name": "Surat", "lat": 21.1702, "lon": 72.8311, "pop": 7343000, "multiplier": 1.2},
    {"name": "Jaipur", "lat": 26.9124, "lon": 75.7873, "pop": 3968000, "multiplier": 1.1},
    {"name": "Lucknow", "lat": 26.8467, "lon": 80.9462, "pop": 3765000, "multiplier": 1.1},
    {"name": "Kanpur", "lat": 26.4499, "lon": 80.3319, "pop": 3110000, "multiplier": 0.9},
    {"name": "Nagpur", "lat": 21.1458, "lon": 79.0882, "pop": 2940000, "multiplier": 1.0},
    {"name": "Indore", "lat": 22.7196, "lon": 75.8577, "pop": 3121000, "multiplier": 1.1},
    {"name": "Bhopal", "lat": 23.2599, "lon": 77.4126, "pop": 2432000, "multiplier": 0.9},
    {"name": "Visakhapatnam", "lat": 17.6868, "lon": 83.2185, "pop": 2279000, "multiplier": 1.2},
    {"name": "Patna", "lat": 25.5941, "lon": 85.1376, "pop": 2463000, "multiplier": 0.8},
    {"name": "Vadodara", "lat": 22.3072, "lon": 73.1812, "pop": 2240000, "multiplier": 1.0},
    {"name": "Ghaziabad", "lat": 28.6692, "lon": 77.4538, "pop": 2315000, "multiplier": 1.2},
    {"name": "Ludhiana", "lat": 30.9010, "lon": 75.8573, "pop": 1888000, "multiplier": 0.9},
    {"name": "Agra", "lat": 27.1767, "lon": 78.0081, "pop": 2210000, "multiplier": 0.8},
    {"name": "Nashik", "lat": 20.0110, "lon": 73.7903, "pop": 2139000, "multiplier": 1.0},
    {"name": "Faridabad", "lat": 28.4089, "lon": 77.3178, "pop": 1809000, "multiplier": 1.3},
    {"name": "Meerut", "lat": 28.9845, "lon": 77.7064, "pop": 1500000, "multiplier": 0.7},
    {"name": "Rajkot", "lat": 22.3039, "lon": 70.8022, "pop": 1934000, "multiplier": 0.9},
    {"name": "Kalyan-Dombivli", "lat": 19.2403, "lon": 73.1305, "pop": 1500000, "multiplier": 1.1},
    {"name": "Vasai-Virar", "lat": 19.3919, "lon": 72.8397, "pop": 1500000, "multiplier": 1.0},
    {"name": "Varanasi", "lat": 25.3176, "lon": 82.9739, "pop": 1600000, "multiplier": 0.8},
    {"name": "Srinagar", "lat": 34.0837, "lon": 74.7973, "pop": 1600000, "multiplier": 0.9},
    {"name": "Aurangabad", "lat": 19.8762, "lon": 75.3433, "pop": 1500000, "multiplier": 0.8},
    {"name": "Dhanbad", "lat": 23.7957, "lon": 86.4304, "pop": 1300000, "multiplier": 0.7},
    {"name": "Amritsar", "lat": 31.6340, "lon": 74.8723, "pop": 1300000, "multiplier": 0.8},
    {"name": "Navi Mumbai", "lat": 19.0330, "lon": 73.0297, "pop": 1500000, "multiplier": 1.6},
    {"name": "Allahabad", "lat": 25.4358, "lon": 81.8463, "pop": 1500000, "multiplier": 0.8},
    {"name": "Ranchi", "lat": 23.3441, "lon": 85.3096, "pop": 1400000, "multiplier": 0.8},
    {"name": "Howrah", "lat": 22.5958, "lon": 88.2636, "pop": 1300000, "multiplier": 1.1},
    {"name": "Coimbatore", "lat": 11.0168, "lon": 76.9558, "pop": 2800000, "multiplier": 1.1},
    {"name": "Jabalpur", "lat": 23.1815, "lon": 79.9864, "pop": 1200000, "multiplier": 0.7},
    {"name": "Gwalior", "lat": 26.2124, "lon": 78.1772, "pop": 1200000, "multiplier": 0.7},
    {"name": "Vijayawada", "lat": 16.5062, "lon": 80.6480, "pop": 2000000, "multiplier": 1.0},
    {"name": "Jodhpur", "lat": 26.2389, "lon": 73.0243, "pop": 1300000, "multiplier": 0.8},
    {"name": "Madurai", "lat": 9.9252, "lon": 78.1198, "pop": 1700000, "multiplier": 0.9},
    {"name": "Raipur", "lat": 21.2514, "lon": 81.6296, "pop": 1500000, "multiplier": 0.8},
    {"name": "Kota", "lat": 25.2138, "lon": 75.8648, "pop": 1200000, "multiplier": 0.7},
    {"name": "Guwahati", "lat": 26.1445, "lon": 91.7362, "pop": 1100000, "multiplier": 1.0},
    {"name": "Chandigarh", "lat": 30.7333, "lon": 76.7794, "pop": 1100000, "multiplier": 1.6},
    {"name": "Solapur", "lat": 17.6599, "lon": 75.9064, "pop": 1000000, "multiplier": 0.7},
    {"name": "Hubli-Dharwad", "lat": 15.3647, "lon": 75.1240, "pop": 1000000, "multiplier": 0.8},
    {"name": "Bareilly", "lat": 28.3670, "lon": 79.4304, "pop": 1000000, "multiplier": 0.6},
    {"name": "Moradabad", "lat": 28.8386, "lon": 78.7733, "pop": 1000000, "multiplier": 0.6},
    {"name": "Mysore", "lat": 12.2958, "lon": 76.6394, "pop": 1100000, "multiplier": 1.0},
    {"name": "Gurgaon", "lat": 28.4595, "lon": 77.0266, "pop": 2000000, "multiplier": 2.5},
    {"name": "Noida", "lat": 28.5355, "lon": 77.3910, "pop": 1000000, "multiplier": 1.8},
    {"name": "Kochi", "lat": 9.9312, "lon": 76.2673, "pop": 3100000, "multiplier": 1.3},
    {"name": "Dehradun", "lat": 30.3165, "lon": 78.0322, "pop": 800000, "multiplier": 1.2},
    {"name": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245, "pop": 1100000, "multiplier": 0.9},
    {"name": "Jammu", "lat": 32.7266, "lon": 74.8570, "pop": 600000, "multiplier": 0.8},
    {"name": "Mangalore", "lat": 12.8700, "lon": 74.8800, "pop": 700000, "multiplier": 1.0},
]

def generate_synthetic_data(num_records=20000):
    os.makedirs('data', exist_ok=True)
    
    np.random.seed(42)
    random.seed(42)
    
    furnishing_types = ["Unfurnished", "Semi-Furnished", "Fully-Furnished"]
    
    data = []
    
    for _ in range(num_records):
        city = random.choice(INDIAN_CITIES)
        
        # Spatial jitter to simulate different neighborhoods across the city (~1-5km variation)
        lat_jitter = np.random.normal(0, 0.04)
        lon_jitter = np.random.normal(0, 0.04)
        latitude = city["lat"] + lat_jitter
        longitude = city["lon"] + lon_jitter
        
        population = int(city["pop"] * np.random.normal(1.0, 0.05)) # small variation
        
        # Area between 300 and 5000 sq ft
        area_sqft = int(np.random.normal(1500, 800))
        area_sqft = max(300, min(5000, area_sqft))
        
        # BHK typically scales with area
        bhk = max(1, min(6, round(area_sqft / 500) + random.randint(-1, 1)))
        
        # Age and floor
        age_years = max(0, int(np.random.normal(10, 8)))
        floor_num = max(0, int(np.random.exponential(4))) # Floor 0 is ground
        
        # Modern Amenities
        is_premium = city["multiplier"] >= 1.8 or age_years < 5 or area_sqft > 1500
        
        has_parking = random.choice([0, 1]) if area_sqft < 800 else 1
        has_gym = random.choice([0, 1]) if is_premium else random.choice([0, 0, 0, 1])
        has_pool = random.choice([0, 1]) if is_premium and area_sqft > 1200 else random.choice([0, 0, 0, 0, 1])
        has_power_backup = random.choice([0, 1]) if not is_premium else 1
        has_security = 1 if has_gym or has_pool else random.choice([0, 1])
        has_lift = 1 if floor_num > 3 else random.choice([0, 1])
        has_balcony = 1 if area_sqft > 600 else random.choice([0, 1])
        
        furnishing = random.choice(furnishing_types)
        
        # Base price calculation using the dictionary multiplier (to embed ground truth logic)
        loc_mult = city["multiplier"]
        base_price_per_sqft = 6000 * loc_mult
        
        # Adjust for amenities
        amenity_multiplier = 1.0 + (has_parking * 0.05) + (has_gym * 0.04) + (has_pool * 0.05) + \
                             (has_power_backup * 0.03) + (has_security * 0.02) + \
                             (has_lift * 0.02) + (has_balcony * 0.02)
        base_price_per_sqft *= amenity_multiplier
        
        # Adjust for age (depreciation)
        if age_years > 5:
            base_price_per_sqft *= max(0.6, 1 - (age_years * 0.008))
            
        # Adjust for floor
        base_price_per_sqft *= (1 + min(floor_num, 15) * 0.005)
        
        # Adjust for furnishing
        furnish_mult = {"Unfurnished": 1.0, "Semi-Furnished": 1.08, "Fully-Furnished": 1.20}[furnishing]
        
        # Calculate final price
        price = area_sqft * base_price_per_sqft * furnish_mult
        
        # Add random noise (~95% accuracy)
        price_noise = np.random.normal(1, 0.16)
        price = int(price * price_noise)
        
        # Rent yield 3-4%
        rent_yield = np.random.normal(0.035, 0.008)
        rent = int((price * rent_yield) / 12)
        
        data.append({
            "location": city["name"], # Kept only for UI display on comparables
            "latitude": round(latitude, 6),
            "longitude": round(longitude, 6),
            "population": population,
            "area_sqft": area_sqft,
            "bhk": bhk,
            "has_parking": has_parking,
            "has_gym": has_gym,
            "has_pool": has_pool,
            "has_power_backup": has_power_backup,
            "has_security": has_security,
            "has_lift": has_lift,
            "has_balcony": has_balcony,
            "age_years": age_years,
            "floor_num": floor_num,
            "furnishing": furnishing,
            "price": price,
            "rent": rent
        })
        
    df = pd.DataFrame(data)
    df.to_csv('data/real_estate_data.csv', index=False)
    print(f"Generated {num_records} geospatial synthetic property records at data/real_estate_data.csv")
    return df

if __name__ == "__main__":
    generate_synthetic_data()
