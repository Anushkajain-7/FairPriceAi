# FairPrice AI 🏡

FairPrice AI is an end-to-end, production-ready Machine Learning web application designed to provide highly accurate, data-driven real estate valuations and rental estimates across India. It leverages true geospatial calculations, live geocoding, and a heavily engineered dataset of real market listings to deliver transparent and reliable property insights.

## ✨ Key Features

- **Geospatial AI Engine**: Uses a `RandomForestRegressor` trained on precise Geographic Coordinates (Latitude/Longitude) and Population Densities instead of arbitrary city names, allowing it to generalize pricing logic globally across thousands of local towns.
- **13-Region Market Coverage**: Explicitly anchored and trained on 75,000+ real properties spanning 13 Indian metropolises (Mumbai, Delhi, Bengaluru, Pune, Hyderabad, Chennai, Kolkata, Kochi, Ahmedabad, Chandigarh, Coimbatore, Bhubaneswar) and over 750 Tier-2/3 towns in their respective states.
- **Live Autocomplete Geocoding**: Integrates the Open-Meteo API to dynamically search and map any typed location to its exact global coordinates in real-time, enforcing strict data validation.
- **Explainable AI (Comparables)**: Unlike black-box models, FairPrice evaluates the exact Haversine (physical) distance between the predicted property and historical data, surfacing the 4 closest actual market listings to justify its valuation.
- **Modern Glassmorphism UI**: Built with pure, vanilla HTML/CSS/JS (zero heavy frontend frameworks) focusing on performance, sleek animations, and a premium dark-mode aesthetic.

## 🛠 Tech Stack

- **Backend**: Python 3, FastAPI, Uvicorn
- **Machine Learning**: Scikit-Learn (`RandomForestRegressor`, `StandardScaler`, `OneHotEncoder`), Pandas, Numpy, Joblib
- **Frontend**: Vanilla Javascript, HTML5, CSS3 (Custom Variables, Animations)
- **APIs & Data**: 
  - Kaggle (Base Real Estate Datasets)
  - Open-Meteo Geocoding API (Live Location -> Lat/Lon mapping)
  - NHB Residex (Proxy logic for Tier-2 scaling)

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- pip (Python package installer)

### Installation

1. Clone the repository and navigate into the project directory.
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

1. **(Optional) Data Generation & Model Training**: 
   The models and data are generated automatically on the first run, but if you want to explicitly rebuild the 75k property dataset from Kaggle and retrain the models:
   ```bash
   python data_cleaner.py
   python ml_engine.py
   ```
2. **Start the FastAPI Server**:
   ```bash
   uvicorn main:app --reload
   ```
3. Open your browser and navigate to `http://localhost:8000`.

## 📂 Project Structure

- `main.py`: The FastAPI application server and API endpoints (`/api/predict`).
- `ml_engine.py`: Loads the dataset, builds the Scikit-Learn ML pipeline, trains the models, and executes the prediction and comparable-fetching logic using Haversine formulas.
- `data_cleaner.py`: Connects to `kagglehub`, downloads the base datasets, maps features, injects Open-Meteo geolocation bounds, applies NHB residential scaling, and synthesizes the final 75,000 row CSV.
- `frontend/`: Contains the static web assets.
  - `index.html`: The core application structure and UI layout.
  - `styles.css`: The styling engine featuring responsive grids and glassmorphism.
  - `app.js`: Handles API requests, live Open-Meteo dropdown debouncing, strict validation, and dynamically animated DOM updates.
- `data/`: Contains the synthesized training datasets and JSON city references.
- `models/`: Stores the serialized `.pkl` Scikit-Learn models and preprocessors.

## 🤝 Contributing
Contributions, issues, and feature requests are welcome!

## 📝 License
This project is open-source and available under the MIT License.
