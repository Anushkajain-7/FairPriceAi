// Number formatting utility
const formatCurrency = (number) => {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 0
    }).format(number);
};

// Open-Meteo Geocoding Elements
const locationInput = document.getElementById('location');
const latInput = document.getElementById('geo_lat');
const lonInput = document.getElementById('geo_lon');
const popInput = document.getElementById('geo_pop');
const suggestionsBox = document.getElementById('location_suggestions');

// DOM Elements
const form = document.getElementById('prediction-form');
const btn = document.getElementById('predict-btn');
const btnText = btn.querySelector('span');
const spinner = document.getElementById('btn-spinner');
const dashboard = document.getElementById('dashboard');
const emptyState = document.getElementById('empty-state');

const estPrice = document.getElementById('est-price');
const priceBand = document.getElementById('price-band');
const estRent = document.getElementById('est-rent');
const rentBand = document.getElementById('rent-band');
const comparablesGrid = document.getElementById('comparables-grid');

const modelName = document.getElementById('model-name');
const modelAccuracy = document.getElementById('model-accuracy');
const rationaleCompsCount = document.getElementById('rationale-comps-count');

let debounceTimer;
let isLocationSelected = false;

locationInput.addEventListener('input', (e) => {
    isLocationSelected = false; // Reset selection flag if they type
    latInput.value = '';
    lonInput.value = '';
    popInput.value = '';

    clearTimeout(debounceTimer);
    const query = e.target.value.trim();

    if (query.length < 3) {
        suggestionsBox.classList.add('hide');
        return;
    }

    debounceTimer = setTimeout(async () => {
        try {
            const res = await fetch(`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(query)}&count=5&language=en&format=json&country_code=IN`);
            const data = await res.json();

            suggestionsBox.innerHTML = '';
            if (data.results && data.results.length > 0) {
                data.results.forEach(result => {
                    const div = document.createElement('div');
                    div.className = 'suggestion-item';
                    const name = result.name;
                    const admin1 = result.admin1 || '';
                    const display = admin1 ? `${name}, ${admin1}` : name;

                    div.textContent = display;
                    div.onclick = () => {
                        locationInput.value = display;
                        latInput.value = result.latitude;
                        lonInput.value = result.longitude;
                        popInput.value = result.population || 100000;
                        isLocationSelected = true;
                        suggestionsBox.classList.add('hide');
                    };
                    suggestionsBox.appendChild(div);
                });
                suggestionsBox.classList.remove('hide');
            } else {
                const div = document.createElement('div');
                div.className = 'suggestion-item';
                div.style.color = 'var(--text-muted)';
                div.textContent = 'No locations found. Try a different search.';
                suggestionsBox.appendChild(div);
                suggestionsBox.classList.remove('hide');
            }
        } catch (err) {
            console.error("Geocoding failed:", err);
        }
    }, 400);
});

// Close suggestions on outside click
document.addEventListener('click', (e) => {
    if (!locationInput.contains(e.target) && !suggestionsBox.contains(e.target)) {
        suggestionsBox.classList.add('hide');
    }
});

// Handle form submission
form.addEventListener('submit', async (e) => {
    e.preventDefault();

    // Set loading state
    btn.disabled = true;
    btnText.textContent = 'Analyzing...';
    spinner.classList.remove('hide');

    // Gather data
    const formData = new FormData(form);
    const requestData = {
        location: locationInput.value,
        latitude: parseFloat(latInput.value),
        longitude: parseFloat(lonInput.value),
        population: parseInt(popInput.value),
        area_sqft: parseInt(formData.get('area_sqft')),
        bhk: parseInt(formData.get('bhk')),
        has_parking: document.getElementById('has_parking').checked ? 1 : 0,
        has_gym: document.getElementById('has_gym').checked ? 1 : 0,
        has_pool: document.getElementById('has_pool').checked ? 1 : 0,
        has_power_backup: document.getElementById('has_power_backup').checked ? 1 : 0,
        has_security: document.getElementById('has_security').checked ? 1 : 0,
        has_lift: document.getElementById('has_lift').checked ? 1 : 0,
        has_balcony: document.getElementById('has_balcony').checked ? 1 : 0,
        age_years: parseInt(formData.get('age_years')),
        floor_num: parseInt(formData.get('floor_num')),
        furnishing: formData.get('furnishing')
    };

    if (!isLocationSelected || isNaN(requestData.latitude) || isNaN(requestData.longitude)) {
        alert('Please select a valid location from the dropdown suggestions.');
        spinner.classList.add('hide');
        btn.disabled = false;
        btnText.textContent = 'Calculate Valuation';
        return;
    }

    try {
        // Mock delay for UI UX
        const mockDelay = new Promise(resolve => setTimeout(resolve, 800));

        // Fetch API
        const responsePromise = fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });

        const [, response] = await Promise.all([mockDelay, responsePromise]);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();

        // Update UI
        updateDashboard(result);

        // Toggle views
        if (dashboard.classList.contains('hide-content')) {
            emptyState.style.display = 'none';
            dashboard.classList.remove('hide-content');
            dashboard.style.position = 'relative';
            dashboard.style.visibility = 'visible';
        }

    } catch (error) {
        console.error("Prediction failed:", error);
        alert("Failed to analyze property. Ensure the backend is running.");
    } finally {
        // Reset loading state
        btn.disabled = false;
        btnText.textContent = 'Calculate Valuation';
        spinner.classList.add('hide');
    }
});

function updateDashboard(data) {
    // Top stats
    estPrice.textContent = formatCurrency(data.price.estimate);
    priceBand.textContent = `${formatCurrency(data.price.lower_bound)} - ${formatCurrency(data.price.upper_bound)} range`;

    estRent.textContent = formatCurrency(data.rent.estimate) + ' /mo';
    rentBand.textContent = `${formatCurrency(data.rent.lower_bound)} - ${formatCurrency(data.rent.upper_bound)} range`;

    // Model Info
    if (data.model_info) {
        modelName.textContent = data.model_info.name;
        modelAccuracy.textContent = data.model_info.accuracy_r2 + '%';
        rationaleCompsCount.textContent = data.comparables.length;
    }

    // Comparables
    comparablesGrid.innerHTML = '';

    data.comparables.forEach((comp, index) => {
        // Calculate dynamic animation delay
        const delay = index * 100;

        const amenities = [];
        if (comp.has_parking) amenities.push('Pkg');
        if (comp.has_gym) amenities.push('Gym');
        if (comp.has_pool) amenities.push('Pool');
        if (comp.has_power_backup) amenities.push('Pwr');
        if (comp.has_security) amenities.push('Sec');
        if (comp.has_lift) amenities.push('Lift');
        if (comp.has_balcony) amenities.push('Balc');
        const amenitiesStr = amenities.length > 0 ? amenities.join(', ') : 'Basic';

        const card = document.createElement('div');
        card.className = 'comp-card';
        card.style.animation = `fadeInUp 0.6s ease ${delay}ms both`;

        card.innerHTML = `
            <div class="comp-header">
                <div>
                    <div class="comp-price-tag">${formatCurrency(comp.price)}</div>
                    <div class="comp-rent-tag">${formatCurrency(comp.rent)}/mo</div>
                </div>
                <div style="text-align: right">
                    <div style="font-size: 0.85rem; color: var(--text-main); font-weight: 500">${comp.location}</div>
                    <div style="font-size: 0.75rem; color: var(--text-muted)">${comp.furnishing.split('-')[0]}</div>
                </div>
            </div>
            <div class="comp-body">
                <div class="comp-feature">
                    <span class="label">Area</span>
                    <span class="val">${comp.area_sqft} sqft</span>
                </div>
                <div class="comp-feature">
                    <span class="label">Config</span>
                    <span class="val">${comp.bhk} BHK</span>
                </div>
                <div class="comp-feature">
                    <span class="label">Age/Floor</span>
                    <span class="val">${comp.age_years}y / Flr ${comp.floor_num}</span>
                </div>
                <div class="comp-feature">
                    <span class="label">Amenities</span>
                    <span class="val">${amenitiesStr}</span>
                </div>
            </div>
        `;
        comparablesGrid.appendChild(card);
    });
}

// Add CSS keyframes dynamically for the cards
const style = document.createElement('style');
style.innerHTML = `
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;
document.head.appendChild(style);
