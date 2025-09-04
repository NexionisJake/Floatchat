
import xarray as xr
import sys

def read_nc_files(files):
    """
    Reads a list of NetCDF files using xarray and prints their contents.

    Args:
        files (list): A list of absolute paths to the .nc files.
    """
    for file_path in files:
        try:
            print(f"--- Reading file: {file_path} ---")
            dataset = xr.open_dataset(file_path)
            print(dataset)
            print("\n" + "="*50 + "\n")
        except FileNotFoundError:
            print(f"Error: File not found at {file_path}", file=sys.stderr)
        except Exception as e:
            print(f"An error occurred while reading {file_path}: {e}", file=sys.stderr)
            print("Please ensure 'xarray' and its dependencies are installed.", file=sys.stderr)
            print("You can install it using: pip install xarray netcdf4", file=sys.stderr)

if __name__ == "__main__":
    # List of NetCDF files to read
    nc_files = [
        '/home/nexion/Desktop/SIH/raw data/1902670_meta.nc',
        '/home/nexion/Desktop/SIH/raw data/1902673/1902673_prof.nc',
        '/home/nexion/Desktop/SIH/raw data/1902673/1902673_tech.nc'
    ]
    read_nc_files(nc_files)
