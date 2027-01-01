from pathlib import Path

import pandas as pd
import psycopg

from app.config import settings
from app.database import initialize_database


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "2016_Building_Energy_Benchmarking.csv"


def test_complete_dataset_imports_all_rows():
    initialize_database()
    dataset = pd.read_csv(DATASET_PATH)

    dsn = settings.database_url.replace("postgresql+psycopg://", "postgresql://")
    with psycopg.connect(dsn) as connection:
        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE building_dataset")
            with cursor.copy(
                "COPY building_dataset ("
                "ose_building_id,data_year,building_type,primary_property_type,property_name,address,city,state,zip_code,"
                "tax_parcel_identification_number,council_district_code,neighborhood,latitude,longitude,year_built,"
                "number_of_buildings,number_of_floors,property_gfa_total,property_gfa_parking,property_gfa_building,"
                "list_of_all_property_use_types,largest_property_use_type,largest_property_use_type_gfa,"
                "second_largest_property_use_type,second_largest_property_use_type_gfa,third_largest_property_use_type,"
                "third_largest_property_use_type_gfa,years_energy_star_certified,energy_star_score,site_eui_kbtu_sf,"
                "site_eui_wn_kbtu_sf,source_eui_kbtu_sf,source_eui_wn_kbtu_sf,site_energy_use_kbtu,"
                "site_energy_use_wn_kbtu,steam_use_kbtu,electricity_kwh,electricity_kbtu,natural_gas_therms,"
                "natural_gas_kbtu,default_data,comments,compliance_status,outlier,total_ghg_emissions,"
                "ghg_emissions_intensity) FROM STDIN WITH (FORMAT CSV, HEADER true)"
            ) as copy:
                with DATASET_PATH.open("rb") as csv_file:
                    copy.write(csv_file.read())

            row_count = cursor.execute(
                "SELECT count(*) FROM building_dataset"
            ).fetchone()[0]

    assert len(dataset) == 3376
    assert row_count == len(dataset)
