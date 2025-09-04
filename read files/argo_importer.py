#
#  argo_importer_fixed.py - Fixed version for your specific Argo data format
#
import os
import glob
import logging
import argparse
import netCDF4
import numpy as np
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime, timedelta
from dotenv import load_dotenv

# --- CONFIGURATION ---

# Load environment variables from .env file
load_dotenv()

# Set up professional logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Database connection details from environment variables
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME", "argo_data"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "password"),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432")
}

# The reference date for JULD (Julian Day) in Argo files
ARGO_REFERENCE_DATE = datetime(1950, 1, 1)


def create_tables(conn: psycopg2.extensions.connection) -> None:
    """Creates the necessary tables in the PostgreSQL database if they don't exist."""
    logging.info("Creating database tables if they don't exist...")
    with conn.cursor() as cur:
        # Table for float metadata (one entry per float)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS argo_floats (
                platform_number VARCHAR(20) PRIMARY KEY,
                project_name VARCHAR(255),
                pi_name VARCHAR(255),
                launch_date TIMESTAMP,
                launch_latitude REAL,
                launch_longitude REAL,
                float_owner VARCHAR(255),
                operating_institution VARCHAR(255),
                platform_type VARCHAR(255),
                float_serial_no VARCHAR(255)
            );
        """)
        # Table for profile data (one entry per profile/cycle)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS argo_profiles (
                id SERIAL PRIMARY KEY,
                platform_number VARCHAR(20),
                cycle_number INTEGER,
                profile_date TIMESTAMP,
                latitude REAL,
                longitude REAL,
                pres REAL[],
                temp REAL[],
                psal REAL[],
                UNIQUE(platform_number, cycle_number),
                FOREIGN KEY (platform_number) REFERENCES argo_floats(platform_number) DEFERRABLE INITIALLY DEFERRED
            );
        """)
    conn.commit()
    logging.info("Tables created successfully.")


def get_string_from_char_array(char_array) -> str | None:
    """Helper function to convert a NetCDF char array to a Python string."""
    if char_array is None or char_array.size == 0:
        return None
    
    try:
        # Handle different types of char arrays
        if isinstance(char_array, np.ma.MaskedArray):
            if char_array.mask.all():
                return None
            char_array = char_array.data
        
        if isinstance(char_array, np.ndarray):
            if char_array.ndim == 0:
                return str(char_array).strip()
            elif char_array.ndim == 1:
                # Convert to string and strip
                result = ''.join([c.decode('utf-8') if isinstance(c, bytes) else str(c) for c in char_array if c != b''])
                return result.strip() if result else None
            else:
                # Multi-dimensional array, flatten first
                flat = char_array.flatten()
                result = ''.join([c.decode('utf-8') if isinstance(c, bytes) else str(c) for c in flat if c != b''])
                return result.strip() if result else None
        
        return str(char_array).strip() if char_array else None
    except Exception as e:
        logging.warning(f"Error converting char array to string: {e}")
        return None


def get_platform_number(char_array) -> str | None:
    """Extract platform number from char array, handling the specific format."""
    try:
        if char_array is None or char_array.size == 0:
            return None
            
        # Handle different array shapes
        if isinstance(char_array, np.ma.MaskedArray):
            char_array = char_array.data
        
        if isinstance(char_array, np.ndarray):
            if char_array.ndim == 1:
                # Single dimensional array - convert to string
                result = ''.join([c.decode('utf-8') if isinstance(c, bytes) else str(c) for c in char_array if c not in [b'', '--']])
            elif char_array.ndim == 2:
                # Multi-dimensional - take first row only
                first_row = char_array[0] if len(char_array) > 0 else []
                result = ''.join([c.decode('utf-8') if isinstance(c, bytes) else str(c) for c in first_row if c not in [b'', '--']])
            else:
                # Flatten and take first valid sequence
                flat = char_array.flatten()
                result = ''.join([c.decode('utf-8') if isinstance(c, bytes) else str(c) for c in flat[:8] if c not in [b'', '--']])
        else:
            result = str(char_array)
        
        # Clean up the result - extract only the numeric platform number
        platform_num = ''.join(c for c in result if c.isdigit())
        
        # Return first 7-8 digits (typical platform number length)
        return platform_num[:8] if platform_num else None
        
    except Exception as e:
        logging.warning(f"Error extracting platform number: {e}")
        return None


def process_meta_file(filepath: str, conn: psycopg2.extensions.connection) -> None:
    """Process a metadata file and insert float information."""
    logging.info(f"Processing metadata file: {os.path.basename(filepath)}")
    
    try:
        with netCDF4.Dataset(filepath, 'r') as nc_file:
            platform_number = get_platform_number(nc_file.variables['PLATFORM_NUMBER'][:])
            if not platform_number:
                logging.warning(f"Could not extract platform number from {filepath}")
                return
            
            # Extract launch date
            launch_date = None
            if 'LAUNCH_DATE' in nc_file.variables:
                launch_date_str = get_string_from_char_array(nc_file.variables['LAUNCH_DATE'][:])
                if launch_date_str and len(launch_date_str) >= 8:
                    try:
                        # Format: YYYYMMDDHHMMSS or YYYYMMDD
                        if len(launch_date_str) >= 14:
                            launch_date = datetime.strptime(launch_date_str[:14], '%Y%m%d%H%M%S')
                        else:
                            launch_date = datetime.strptime(launch_date_str[:8], '%Y%m%d')
                    except ValueError as e:
                        logging.warning(f"Could not parse launch date '{launch_date_str}': {e}")
            
            # Insert float metadata
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO argo_floats (
                        platform_number, project_name, pi_name, launch_date,
                        launch_latitude, launch_longitude, float_owner, operating_institution,
                        platform_type, float_serial_no
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (platform_number) DO UPDATE SET
                        project_name = EXCLUDED.project_name,
                        pi_name = EXCLUDED.pi_name,
                        launch_date = EXCLUDED.launch_date,
                        launch_latitude = EXCLUDED.launch_latitude,
                        launch_longitude = EXCLUDED.launch_longitude,
                        float_owner = EXCLUDED.float_owner,
                        operating_institution = EXCLUDED.operating_institution,
                        platform_type = EXCLUDED.platform_type,
                        float_serial_no = EXCLUDED.float_serial_no;
                """, (
                    platform_number,
                    get_string_from_char_array(nc_file.variables.get('PROJECT_NAME', [None])[:]),
                    get_string_from_char_array(nc_file.variables.get('PI_NAME', [None])[:]),
                    launch_date,
                    float(nc_file.variables['LAUNCH_LATITUDE'][:]) if 'LAUNCH_LATITUDE' in nc_file.variables else None,
                    float(nc_file.variables['LAUNCH_LONGITUDE'][:]) if 'LAUNCH_LONGITUDE' in nc_file.variables else None,
                    get_string_from_char_array(nc_file.variables.get('FLOAT_OWNER', [None])[:]),
                    get_string_from_char_array(nc_file.variables.get('OPERATING_INSTITUTION', [None])[:]),
                    get_string_from_char_array(nc_file.variables.get('PLATFORM_TYPE', [None])[:]),
                    get_string_from_char_array(nc_file.variables.get('FLOAT_SERIAL_NO', [None])[:])
                ))
            
            conn.commit()
            logging.info(f"Successfully processed metadata for float {platform_number}")
            
    except Exception as e:
        logging.error(f"Error processing metadata file {filepath}: {e}", exc_info=True)
        conn.rollback()


def ensure_float_exists(platform_number: str, conn: psycopg2.extensions.connection) -> None:
    """Ensure a float entry exists in argo_floats table."""
    try:
        with conn.cursor() as cur:
            # Check if float exists
            cur.execute("SELECT COUNT(*) FROM argo_floats WHERE platform_number = %s", (platform_number,))
            if cur.fetchone()[0] == 0:
                # Create a minimal float record
                cur.execute("""
                    INSERT INTO argo_floats (platform_number)
                    VALUES (%s)
                    ON CONFLICT (platform_number) DO NOTHING;
                """, (platform_number,))
                logging.info(f"Created minimal float record for platform {platform_number}")
        conn.commit()
    except Exception as e:
        logging.warning(f"Error ensuring float exists for {platform_number}: {e}")


def process_profile_file(filepath: str, conn: psycopg2.extensions.connection) -> None:
    """Process a profile file (either individual profile or multi-profile file)."""
    logging.info(f"Processing profile file: {os.path.basename(filepath)}")
    
    try:
        with netCDF4.Dataset(filepath, 'r') as nc_file:
            # Check if required variables exist
            required_vars = ['PLATFORM_NUMBER', 'CYCLE_NUMBER', 'JULD', 'LATITUDE', 'LONGITUDE', 'PRES', 'TEMP', 'PSAL']
            missing_vars = [var for var in required_vars if var not in nc_file.variables]
            if missing_vars:
                logging.warning(f"Missing required variables {missing_vars} in {filepath}")
                return
            
            platform_number = get_platform_number(nc_file.variables['PLATFORM_NUMBER'][:])
            if not platform_number:
                logging.warning(f"Could not extract platform number from {filepath}")
                return
            
            # Ensure float record exists
            ensure_float_exists(platform_number, conn)
            
            # Get dimensions
            n_prof = len(nc_file.dimensions.get('N_PROF', []))
            if n_prof == 0:
                logging.warning(f"No profiles found in {filepath}")
                return
            
            # Get profile data
            cycle_numbers = nc_file.variables['CYCLE_NUMBER'][:]
            julian_days = nc_file.variables['JULD'][:]
            latitudes = nc_file.variables['LATITUDE'][:]
            longitudes = nc_file.variables['LONGITUDE'][:]
            pres = nc_file.variables['PRES'][:]
            temp = nc_file.variables['TEMP'][:]
            psal = nc_file.variables['PSAL'][:]
            
            profiles_to_insert = []
            
            for i in range(n_prof):
                # Convert Julian day to datetime
                try:
                    profile_date = ARGO_REFERENCE_DATE + timedelta(days=float(julian_days[i]))
                except (ValueError, TypeError):
                    logging.warning(f"Invalid Julian day {julian_days[i]} in profile {i}")
                    continue
                
                # Handle measurements - convert masked values to None
                pres_list = []
                temp_list = []
                psal_list = []
                
                if n_prof == 1:
                    # Single profile file
                    pres_data = pres[0] if pres.ndim > 1 else pres
                    temp_data = temp[0] if temp.ndim > 1 else temp
                    psal_data = psal[0] if psal.ndim > 1 else psal
                else:
                    # Multi-profile file
                    pres_data = pres[i]
                    temp_data = temp[i]
                    psal_data = psal[i]
                
                for j in range(len(pres_data)):
                    pres_val = None if np.ma.is_masked(pres_data[j]) or np.isnan(pres_data[j]) else float(pres_data[j])
                    temp_val = None if np.ma.is_masked(temp_data[j]) or np.isnan(temp_data[j]) else float(temp_data[j])
                    psal_val = None if np.ma.is_masked(psal_data[j]) or np.isnan(psal_data[j]) else float(psal_data[j])
                    
                    pres_list.append(pres_val)
                    temp_list.append(temp_val)
                    psal_list.append(psal_val)
                
                profiles_to_insert.append((
                    platform_number,
                    int(cycle_numbers[i]),
                    profile_date,
                    float(latitudes[i]),
                    float(longitudes[i]),
                    pres_list,
                    temp_list,
                    psal_list,
                ))
            
            # Insert profiles
            if profiles_to_insert:
                with conn.cursor() as cur:
                    execute_values(
                        cur,
                        """
                        INSERT INTO argo_profiles (
                            platform_number, cycle_number, profile_date, latitude, longitude,
                            pres, temp, psal
                        ) VALUES %s
                        ON CONFLICT (platform_number, cycle_number) DO UPDATE SET
                            profile_date = EXCLUDED.profile_date,
                            latitude = EXCLUDED.latitude,
                            longitude = EXCLUDED.longitude,
                            pres = EXCLUDED.pres,
                            temp = EXCLUDED.temp,
                            psal = EXCLUDED.psal;
                        """,
                        profiles_to_insert
                    )
                
                conn.commit()
                logging.info(f"Successfully processed {len(profiles_to_insert)} profiles from {os.path.basename(filepath)}")
            
    except Exception as e:
        logging.error(f"Error processing profile file {filepath}: {e}", exc_info=True)
        conn.rollback()


def main() -> None:
    """Main function to connect to DB, find .nc files, and process them."""
    parser = argparse.ArgumentParser(description="Process Argo .nc files and load them into a PostgreSQL database.")
    parser.add_argument("data_directory", type=str, help="Path to the directory containing your .nc files.")
    args = parser.parse_args()

    conn = None
    try:
        logging.info("Connecting to the PostgreSQL database...")
        conn = psycopg2.connect(**DB_CONFIG)

        create_tables(conn)

        # Find all .nc files recursively
        nc_files = glob.glob(os.path.join(args.data_directory, '**', '*.nc'), recursive=True)
        
        if not nc_files:
            logging.warning(f"No .nc files found in '{args.data_directory}'. Please check the path.")
            return

        logging.info(f"Found {len(nc_files)} .nc files to process.")
        
        # Separate files by type
        meta_files = [f for f in nc_files if '_meta.nc' in f]
        prof_files = [f for f in nc_files if '_prof.nc' in f]
        individual_profiles = [f for f in nc_files if f not in meta_files and f not in prof_files and not f.endswith('_tech.nc')]
        
        logging.info(f"File breakdown: {len(meta_files)} metadata, {len(prof_files)} multi-profile, {len(individual_profiles)} individual profiles")
        
        # Process metadata files first
        for meta_file in meta_files:
            process_meta_file(meta_file, conn)
        
        # Process profile files
        for prof_file in prof_files:
            process_profile_file(prof_file, conn)
        
        # Process individual profile files
        for profile_file in individual_profiles:
            process_profile_file(profile_file, conn)

        logging.info("All files processed successfully.")

    except psycopg2.OperationalError as e:
        logging.critical(f"Database connection error: {e}")
        logging.critical("Please check your database configuration and ensure PostgreSQL is running.")
    except Exception as e:
        logging.critical(f"An unexpected error occurred in the main process: {e}", exc_info=True)
    finally:
        if conn:
            conn.close()
            logging.info("Database connection closed.")


if __name__ == '__main__':
    main()
