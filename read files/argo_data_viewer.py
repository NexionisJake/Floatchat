#
# argo_data_viewer.py - Interactive viewer for Argo oceanographic data
#
import os
import psycopg2
import pandas as pd
import numpy as np
from datetime import datetime
from dotenv import load_dotenv
import matplotlib.pyplot as plt
import seaborn as sns

# Load environment variables
load_dotenv()

class ArgoDataViewer:
    def __init__(self):
        """Initialize the Argo data viewer with database connection."""
        self.db_config = {
            "dbname": os.getenv("DB_NAME", "argo_data"),
            "user": os.getenv("DB_USER", "postgres"),
            "password": os.getenv("DB_PASSWORD", "password"),
            "host": os.getenv("DB_HOST", "localhost"),
            "port": os.getenv("DB_PORT", "5432")
        }
        self.conn = None
    
    def connect(self):
        """Connect to the database."""
        try:
            self.conn = psycopg2.connect(**self.db_config)
            print("✅ Successfully connected to Argo database!")
            return True
        except Exception as e:
            print(f"❌ Error connecting to database: {e}")
            return False
    
    def disconnect(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            print("🔌 Database connection closed.")
    
    def show_database_summary(self):
        """Display a summary of the database contents."""
        print("\n" + "="*60)
        print("🌊 ARGO OCEANOGRAPHIC DATA SUMMARY")
        print("="*60)
        
        with self.conn.cursor() as cur:
            # Float summary
            cur.execute("SELECT COUNT(*) FROM argo_floats;")
            float_count = cur.fetchone()[0]
            print(f"\n📍 Total Argo Floats: {float_count}")
            
            # Profile summary
            cur.execute("SELECT COUNT(*) FROM argo_profiles;")
            profile_count = cur.fetchone()[0]
            print(f"📊 Total Profiles: {profile_count}")
            
            # Date range
            cur.execute("SELECT MIN(profile_date), MAX(profile_date) FROM argo_profiles;")
            date_range = cur.fetchone()
            if date_range[0] and date_range[1]:
                print(f"📅 Data Period: {date_range[0].strftime('%Y-%m-%d')} to {date_range[1].strftime('%Y-%m-%d')}")
            
            # Geographic range
            cur.execute("SELECT MIN(latitude), MAX(latitude), MIN(longitude), MAX(longitude) FROM argo_profiles;")
            geo_range = cur.fetchone()
            if all(geo_range):
                print(f"🌍 Geographic Range:")
                print(f"   Latitude: {geo_range[0]:.2f}°N to {geo_range[1]:.2f}°N")
                print(f"   Longitude: {geo_range[2]:.2f}°E to {geo_range[3]:.2f}°E")
    
    def show_float_details(self):
        """Display detailed information about each float."""
        print("\n" + "="*60)
        print("🚢 FLOAT DETAILS")
        print("="*60)
        
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT platform_number, project_name, pi_name, launch_date, 
                       launch_latitude, launch_longitude, platform_type, float_serial_no
                FROM argo_floats 
                ORDER BY platform_number;
            """)
            
            floats = cur.fetchall()
            
            for float_data in floats:
                print(f"\n🔵 Float {float_data[0]}:")
                print(f"   Project: {float_data[1] or 'N/A'}")
                print(f"   Principal Investigator: {float_data[2] or 'N/A'}")
                print(f"   Launch Date: {float_data[3].strftime('%Y-%m-%d %H:%M') if float_data[3] else 'N/A'}")
                print(f"   Launch Location: ({float_data[4]:.2f}°N, {float_data[5]:.2f}°E)" if float_data[4] and float_data[5] else "   Launch Location: N/A")
                print(f"   Platform Type: {float_data[6] or 'N/A'}")
                print(f"   Serial Number: {float_data[7] or 'N/A'}")
                
                # Get profile count for this float
                cur.execute("SELECT COUNT(*) FROM argo_profiles WHERE platform_number = %s;", (float_data[0],))
                profile_count = cur.fetchone()[0]
                print(f"   Total Profiles: {profile_count}")
    
    def show_profile_summary(self, platform_number=None, limit=10):
        """Display profile summary data."""
        print("\n" + "="*60)
        print("📈 PROFILE SUMMARY")
        print("="*60)
        
        with self.conn.cursor() as cur:
            if platform_number:
                query = """
                    SELECT platform_number, cycle_number, profile_date, latitude, longitude 
                    FROM argo_profiles 
                    WHERE platform_number = %s
                    ORDER BY cycle_number 
                    LIMIT %s;
                """
                cur.execute(query, (platform_number, limit))
                print(f"\nShowing profiles for Float {platform_number} (limit {limit}):")
            else:
                query = """
                    SELECT platform_number, cycle_number, profile_date, latitude, longitude 
                    FROM argo_profiles 
                    ORDER BY platform_number, cycle_number 
                    LIMIT %s;
                """
                cur.execute(query, (limit,))
                print(f"\nShowing all profiles (limit {limit}):")
            
            profiles = cur.fetchall()
            
            if profiles:
                print(f"{'Platform':<10} {'Cycle':<6} {'Date':<20} {'Latitude':<10} {'Longitude':<10}")
                print("-" * 66)
                
                for profile in profiles:
                    date_str = profile[2].strftime('%Y-%m-%d %H:%M') if profile[2] else 'N/A'
                    lat_str = f"{profile[3]:.3f}°N" if profile[3] else 'N/A'
                    lon_str = f"{profile[4]:.3f}°E" if profile[4] else 'N/A'
                    
                    print(f"{profile[0]:<10} {profile[1]:<6} {date_str:<20} {lat_str:<10} {lon_str:<10}")
            else:
                print("No profiles found.")
    
    def show_measurement_data(self, platform_number, cycle_number, depth_limit=20):
        """Display actual measurement data (pressure, temperature, salinity) for a specific profile."""
        print("\n" + "="*60)
        print(f"🌡️  MEASUREMENT DATA - Float {platform_number}, Cycle {cycle_number}")
        print("="*60)
        
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT profile_date, latitude, longitude, pres, temp, psal 
                FROM argo_profiles 
                WHERE platform_number = %s AND cycle_number = %s;
            """, (platform_number, cycle_number))
            
            result = cur.fetchone()
            
            if result:
                date, lat, lon, pres, temp, psal = result
                
                print(f"📅 Date: {date.strftime('%Y-%m-%d %H:%M:%S') if date else 'N/A'}")
                print(f"📍 Location: {lat:.4f}°N, {lon:.4f}°E" if lat and lon else "📍 Location: N/A")
                print(f"\n🔬 Measurements (showing top {depth_limit} levels):")
                print(f"{'Depth':<8} {'Pressure':<12} {'Temperature':<13} {'Salinity':<10}")
                print(f"{'(m)':<8} {'(dbar)':<12} {'(°C)':<13} {'(PSU)':<10}")
                print("-" * 50)
                
                # Convert arrays and display
                max_len = min(len(pres) if pres else 0, depth_limit)
                
                for i in range(max_len):
                    p = pres[i] if pres and i < len(pres) and pres[i] is not None else float('nan')
                    t = temp[i] if temp and i < len(temp) and temp[i] is not None else float('nan')
                    s = psal[i] if psal and i < len(psal) and psal[i] is not None else float('nan')
                    
                    # Approximate depth from pressure (rough conversion: 1 dbar ≈ 1 meter)
                    depth = p if not np.isnan(p) else 0
                    
                    p_str = f"{p:.2f}" if not np.isnan(p) else "N/A"
                    t_str = f"{t:.3f}" if not np.isnan(t) else "N/A"
                    s_str = f"{s:.3f}" if not np.isnan(s) else "N/A"
                    
                    print(f"{depth:<8.0f} {p_str:<12} {t_str:<13} {s_str:<10}")
            else:
                print(f"❌ No data found for Float {platform_number}, Cycle {cycle_number}")
    
    def export_to_csv(self, platform_number=None, filename=None):
        """Export data to CSV file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            if platform_number:
                filename = f"argo_float_{platform_number}_{timestamp}.csv"
            else:
                filename = f"argo_all_data_{timestamp}.csv"
        
        print(f"\n💾 Exporting data to {filename}...")
        
        try:
            with self.conn.cursor() as cur:
                if platform_number:
                    query = """
                        SELECT ap.platform_number, ap.cycle_number, ap.profile_date, 
                               ap.latitude, ap.longitude, af.project_name, af.pi_name,
                               ap.pres, ap.temp, ap.psal
                        FROM argo_profiles ap
                        JOIN argo_floats af ON ap.platform_number = af.platform_number
                        WHERE ap.platform_number = %s
                        ORDER BY ap.cycle_number;
                    """
                    cur.execute(query, (platform_number,))
                else:
                    query = """
                        SELECT ap.platform_number, ap.cycle_number, ap.profile_date, 
                               ap.latitude, ap.longitude, af.project_name, af.pi_name,
                               ap.pres, ap.temp, ap.psal
                        FROM argo_profiles ap
                        JOIN argo_floats af ON ap.platform_number = af.platform_number
                        ORDER BY ap.platform_number, ap.cycle_number;
                    """
                    cur.execute(query)
                
                # Fetch data and create DataFrame
                columns = ['platform_number', 'cycle_number', 'profile_date', 'latitude', 'longitude', 
                          'project_name', 'pi_name', 'pressure_array', 'temperature_array', 'salinity_array']
                
                data = cur.fetchall()
                df = pd.DataFrame(data, columns=columns)
                
                # Save to CSV
                df.to_csv(filename, index=False)
                print(f"✅ Data exported successfully! ({len(data)} profiles)")
                
        except Exception as e:
            print(f"❌ Error exporting data: {e}")
    
    def interactive_menu(self):
        """Display interactive menu for data exploration."""
        while True:
            print("\n" + "="*60)
            print("🌊 ARGO DATA VIEWER - INTERACTIVE MENU")
            print("="*60)
            print("1. Database Summary")
            print("2. Float Details")
            print("3. Profile Summary (All)")
            print("4. Profile Summary (Specific Float)")
            print("5. View Measurement Data")
            print("6. Export to CSV")
            print("7. Exit")
            print("-" * 60)
            
            try:
                choice = input("Select an option (1-7): ").strip()
                
                if choice == '1':
                    self.show_database_summary()
                
                elif choice == '2':
                    self.show_float_details()
                
                elif choice == '3':
                    limit = input("Enter number of profiles to show (default 10): ").strip()
                    limit = int(limit) if limit.isdigit() else 10
                    self.show_profile_summary(limit=limit)
                
                elif choice == '4':
                    platform = input("Enter platform number (e.g., 1902673): ").strip()
                    limit = input("Enter number of profiles to show (default 10): ").strip()
                    limit = int(limit) if limit.isdigit() else 10
                    self.show_profile_summary(platform_number=platform, limit=limit)
                
                elif choice == '5':
                    platform = input("Enter platform number (e.g., 1902673): ").strip()
                    cycle = input("Enter cycle number (e.g., 1): ").strip()
                    if platform and cycle.isdigit():
                        depth_limit = input("Enter depth limit (default 20): ").strip()
                        depth_limit = int(depth_limit) if depth_limit.isdigit() else 20
                        self.show_measurement_data(platform, int(cycle), depth_limit)
                    else:
                        print("❌ Invalid input. Please enter valid platform number and cycle number.")
                
                elif choice == '6':
                    platform = input("Enter platform number (leave empty for all data): ").strip()
                    filename = input("Enter filename (leave empty for auto-generated): ").strip()
                    platform = platform if platform else None
                    filename = filename if filename else None
                    self.export_to_csv(platform_number=platform, filename=filename)
                
                elif choice == '7':
                    print("👋 Thank you for using Argo Data Viewer!")
                    break
                
                else:
                    print("❌ Invalid option. Please select 1-7.")
                    
                input("\nPress Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                input("Press Enter to continue...")


def main():
    """Main function to run the Argo data viewer."""
    print("🌊 Welcome to Argo Oceanographic Data Viewer!")
    print("This tool helps you explore and analyze your imported Argo float data.")
    
    viewer = ArgoDataViewer()
    
    if viewer.connect():
        try:
            viewer.interactive_menu()
        finally:
            viewer.disconnect()
    else:
        print("❌ Could not connect to database. Please check your .env configuration.")


if __name__ == "__main__":
    main()




"""
1. Database Summary
    Shows total number of floats and profiles
    Data period coverage
    Geographic coverage (lat/lon ranges)
2. Float Details
    Complete metadata for each float
    Project information, PI name
    Launch date and location
    Platform type and serial numbers
    Profile counts per float
3. Profile Summary
    View profile listings (all or specific float)
    Cycle numbers, dates, and locations
    Customizable display limits
4. Measurement Data
    Detailed oceanographic measurements for specific profiles
    Pressure, temperature, and salinity arrays
    Depth-based display (pressure converted to approximate depth)
    Customizable depth limits
5. CSV Export
    Export data for specific floats or all data
    Includes metadata and measurement arrays
    Timestamped filenames
6. Interactive Menu
    User-friendly command-line interface
    Error handling and validation
    Clean, organized output with emojis
"""
