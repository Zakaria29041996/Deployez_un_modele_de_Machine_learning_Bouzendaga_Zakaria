-- Dataset complet utilisé pour l’entraînement.
-- Les colonnes sont chargées en TEXT volontairement, puis peuvent être typées
-- dans une vue ou une table transformée lors du Feature Engineering.
CREATE TABLE IF NOT EXISTS building_dataset (
    ose_building_id TEXT,
    data_year TEXT,
    building_type TEXT,
    primary_property_type TEXT,
    property_name TEXT,
    address TEXT,
    city TEXT,
    state TEXT,
    zip_code TEXT,
    tax_parcel_identification_number TEXT,
    council_district_code TEXT,
    neighborhood TEXT,
    latitude TEXT,
    longitude TEXT,
    year_built TEXT,
    number_of_buildings TEXT,
    number_of_floors TEXT,
    property_gfa_total TEXT,
    property_gfa_parking TEXT,
    property_gfa_building TEXT,
    list_of_all_property_use_types TEXT,
    largest_property_use_type TEXT,
    largest_property_use_type_gfa TEXT,
    second_largest_property_use_type TEXT,
    second_largest_property_use_type_gfa TEXT,
    third_largest_property_use_type TEXT,
    third_largest_property_use_type_gfa TEXT,
    years_energy_star_certified TEXT,
    energy_star_score TEXT,
    site_eui_kbtu_sf TEXT,
    site_eui_wn_kbtu_sf TEXT,
    source_eui_kbtu_sf TEXT,
    source_eui_wn_kbtu_sf TEXT,
    site_energy_use_kbtu TEXT,
    site_energy_use_wn_kbtu TEXT,
    steam_use_kbtu TEXT,
    electricity_kwh TEXT,
    electricity_kbtu TEXT,
    natural_gas_therms TEXT,
    natural_gas_kbtu TEXT,
    default_data TEXT,
    comments TEXT,
    compliance_status TEXT,
    outlier TEXT,
    total_ghg_emissions TEXT,
    ghg_emissions_intensity TEXT,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Trace complète des données reçues par le modèle.
CREATE TABLE IF NOT EXISTS prediction_requests (
    id BIGSERIAL PRIMARY KEY,
    features JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Sortie du modèle associée à sa requête d’entrée.
CREATE TABLE IF NOT EXISTS predictions (
    id BIGSERIAL PRIMARY KEY,
    request_id BIGINT NOT NULL UNIQUE REFERENCES prediction_requests(id) ON DELETE CASCADE,
    predicted_site_energy_kbtu DOUBLE PRECISION NOT NULL,
    model_name TEXT NOT NULL DEFAULT 'elasticnet-energy-model',
    model_version TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_prediction_requests_created_at
    ON prediction_requests(created_at);

CREATE INDEX IF NOT EXISTS idx_predictions_request_id
    ON predictions(request_id);
