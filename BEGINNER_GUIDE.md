# 🌊 Argo Oceanographic Data Analysis Project - Beginner's Guide

Welcome to the Argo oceanographic data analysis project! This guide will help you understand what this project does, how it's organized, and how to run everything on your computer using VS Code.

## 📋 Table of Contents
1. [What is This Project?](#what-is-this-project)
2. [Directory Structure Explained](#directory-structure-explained)
3. [Prerequisites & Setup](#prerequisites--setup)
4. [Step-by-Step Installation Guide](#step-by-step-installation-guide)
5. [How to Run the Python Scripts](#how-to-run-the-python-scripts)
6. [Understanding Each Script](#understanding-each-script)
7. [Troubleshooting Common Issues](#troubleshooting-common-issues)
8. [Next Steps](#next-steps)

---

## 🤔 What is This Project?

This project analyzes **Argo oceanographic data**. Argo is a global network of robotic floats that collect data about ocean temperature, salinity, and pressure. These floats dive deep into the ocean and surface periodically to transmit data via satellite.

**What this project does:**
- Reads oceanographic data from NetCDF files (a scientific data format)
- Stores the data in a PostgreSQL database
- Provides tools to visualize and analyze ocean data
- Helps scientists understand ocean conditions and climate patterns

---

## 📁 Directory Structure Explained

Let's break down what each folder and file does:

```
SIH/                                    # Main project folder
├── idea/                              # Project documentation and images
│   └── ss/
│       └── wow factors.png           # Screenshots or presentation materials
│
├── raw data/                         # Original oceanographic data files
│   ├── 1902670_meta.nc              # Metadata for float 1902670
│   └── 1902673/                     # Data for float 1902673
│       ├── 1902673_meta.nc          # Float metadata
│       ├── 1902673_prof.nc          # Profile data (temperature, salinity, etc.)
│       ├── 1902673_tech.nc          # Technical data
│       └── profiles/                # Individual profile files
│           ├── D1902673_001.nc      # Descent profiles (D = Down)
│           ├── R1902673_059.nc      # Real-time profiles (R = Real-time)
│           └── ... (many more files)
│
├── raw data/read files/              # Helper scripts for reading raw data
│   ├── 1902670_meta.py              # Script to read specific float metadata
│   └── requirements.txt             # Required Python packages
│
└── read files/                       # Main Python scripts
    ├── argo_importer.py             # Imports data from NetCDF to database
    ├── argo_data_viewer.py          # Views and analyzes stored data
    ├── read_nc_files.py             # Simple NetCDF file reader
    ├── .env                         # Database connection settings
    └── requirements.txt             # Python packages needed
```

### File Types Explained:
- **`.nc` files**: NetCDF (Network Common Data Form) - scientific data format
- **`.py` files**: Python scripts that process and analyze data
- **`.env` file**: Contains sensitive configuration (database passwords, etc.)
- **`requirements.txt`**: Lists all Python packages needed to run the scripts

---

## 🛠️ Prerequisites & Setup

Before you start, make sure you have:

### Required Software:
1. **Python 3.8+** - Programming language used for this project
2. **VS Code** - Code editor (you already have this!)
3. **PostgreSQL** - Database to store the oceanographic data
4. **Git** - For version control (optional but recommended)

### VS Code Extensions (Recommended):
- Python extension by Microsoft
- PostgreSQL extension by Microsoft (for database viewing)
- Python Environment Manager

---

## 🚀 Step-by-Step Installation Guide

### Step 1: Install Python
```bash
# Check if Python is installed
python3 --version

# If not installed, install Python (Ubuntu/Debian):
sudo apt update
sudo apt install python3 python3-pip python3-venv

# For other systems, download from: https://python.org/downloads/
```

### Step 2: Install PostgreSQL
```bash
# Install PostgreSQL (Ubuntu/Debian):
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create a database user
sudo -u postgres psql
# In PostgreSQL shell:
CREATE USER nexion WITH PASSWORD 'nexion';
CREATE DATABASE argo_data OWNER nexion;
GRANT ALL PRIVILEGES ON DATABASE argo_data TO nexion;
\q
```

### Step 3: Set Up Python Virtual Environment
```bash
# Navigate to your project directory
cd "/home/nexion/Desktop/SIH"

# Create a virtual environment
python3 -m venv .venv

# Activate the virtual environment
source .venv/bin/activate

# You should see (.venv) in your terminal prompt
```

### Step 4: Install Required Python Packages
```bash
# Make sure you're in the virtual environment (you should see (.venv))
# Install packages from requirements.txt
cd "read files"
pip install -r requirements.txt

# Also install additional packages that might be needed
pip install python-dotenv matplotlib seaborn pandas xarray
```

### Step 5: Configure VS Code for Python
1. Open VS Code in your project folder:
   ```bash
   code "/home/nexion/Desktop/SIH"
   ```

2. **Select Python Interpreter:**
   - Press `Ctrl+Shift+P`
   - Type "Python: Select Interpreter"
   - Choose the interpreter from your `.venv` folder:
     `/home/nexion/Desktop/SIH/.venv/bin/python`

3. **Verify Setup:**
   - Open any `.py` file
   - You should see `(.venv)` in the bottom status bar

---

## ▶️ How to Run the Python Scripts

### Method 1: Using VS Code's Integrated Terminal

1. **Open Terminal in VS Code:**
   - Press `Ctrl+`` (backtick) or go to Terminal → New Terminal

2. **Make sure virtual environment is active:**
   ```bash
   # If not activated, run:
   source .venv/bin/activate
   
   # Navigate to scripts directory
   cd "read files"
   ```

3. **Run individual scripts:**
   ```bash
   # Read NetCDF files directly
   python read_nc_files.py
   
   # Import data to database (run this first!)
   python argo_importer.py
   
   # View and analyze data
   python argo_data_viewer.py
   ```

### Method 2: Using VS Code's Run Button

1. Open any Python file (e.g., `argo_data_viewer.py`)
2. Click the "▶️" (Run Python File) button in the top-right corner
3. Or press `F5` to run with debugger

### Method 3: Running Individual Lines (Interactive)

1. Open a Python file
2. Select code you want to run
3. Press `Shift+Enter` to run selected code in Python interactive window

---

## 📖 Understanding Each Script

### 1. `read_nc_files.py` - Simple Data Reader
**What it does:** Reads NetCDF files and displays their contents
**When to use:** To quickly inspect what's in the raw data files

```bash
python read_nc_files.py
```

**Expected output:** Information about ocean measurements, coordinates, and metadata

### 2. `argo_importer.py` - Data Import Tool
**What it does:** 
- Reads NetCDF files from the `raw data` folder
- Processes and cleans the data
- Stores it in PostgreSQL database

**When to use:** First time setup or when you have new data files

```bash
python argo_importer.py
```

**Expected output:** 
- Connection confirmation
- Progress messages as data is imported
- Summary of imported records

### 3. `argo_data_viewer.py` - Analysis and Visualization
**What it does:**
- Connects to the database
- Provides interactive menus to explore data
- Creates visualizations and summaries
- Generates reports

**When to use:** After importing data, for analysis and exploration

```bash
python argo_data_viewer.py
```

**Expected output:** Interactive menu with options to view data, create plots, etc.

---

## 🔧 Troubleshooting Common Issues

### Issue 1: "Module not found" Error
**Error:** `ModuleNotFoundError: No module named 'netCDF4'`

**Solution:**
```bash
# Make sure virtual environment is activated
source .venv/bin/activate

# Install missing packages
pip install netCDF4 psycopg2-binary numpy pandas matplotlib seaborn python-dotenv xarray
```

### Issue 2: Database Connection Error
**Error:** `psycopg2.OperationalError: could not connect to server`

**Solution:**
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Start PostgreSQL if not running
sudo systemctl start postgresql

# Verify database exists
sudo -u postgres psql -l
```

### Issue 3: Permission Denied on Files
**Error:** `PermissionError: [Errno 13] Permission denied`

**Solution:**
```bash
# Check file permissions
ls -la "/home/nexion/Desktop/SIH/raw data/"

# Fix permissions if needed
chmod -R 755 "/home/nexion/Desktop/SIH/raw data/"
```

### Issue 4: Python Interpreter Not Found in VS Code
**Solution:**
1. Press `Ctrl+Shift+P`
2. Type "Python: Select Interpreter"
3. Choose `/home/nexion/Desktop/SIH/.venv/bin/python`

### Issue 5: Virtual Environment Not Activating
**Solution:**
```bash
# Recreate virtual environment
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r "read files/requirements.txt"
```

---

## 🎯 Running Your First Analysis

Here's a complete workflow to get started:

### Step 1: Set Up Environment
```bash
# Open terminal in VS Code (Ctrl+`)
cd "/home/nexion/Desktop/SIH"
source .venv/bin/activate
cd "read files"
```

### Step 2: Import Data (First Time Only)
```bash
python argo_importer.py
```
Wait for this to complete. It will process all NetCDF files and store them in the database.

### Step 3: Explore Your Data
```bash
python argo_data_viewer.py
```
Use the interactive menu to:
- View database summary
- List available floats
- Create temperature/salinity plots
- Generate reports

### Step 4: Quick Data Inspection
```bash
python read_nc_files.py
```
This shows raw data from NetCDF files without database requirements.

---

## 📊 What You Can Do With This Data

Once everything is running, you can:

1. **View Float Trajectories:** See where ocean floats have traveled
2. **Temperature Profiles:** Analyze how temperature changes with depth
3. **Salinity Analysis:** Study ocean salinity patterns
4. **Time Series:** Track changes over time
5. **Geographic Analysis:** Compare data from different ocean regions

---

## 🔍 VS Code Tips for This Project

### Useful Keyboard Shortcuts:
- `Ctrl+`` - Open/close terminal
- `F5` - Run current Python file with debugger
- `Shift+Enter` - Run selected code in interactive window
- `Ctrl+Shift+P` - Command palette

### Recommended VS Code Settings:
Add to your VS Code settings.json:
```json
{
    "python.defaultInterpreterPath": "/home/nexion/Desktop/SIH/.venv/bin/python",
    "python.terminal.activateEnvironment": true,
    "files.associations": {
        "*.nc": "plaintext"
    }
}
```

### Debugging Tips:
1. Set breakpoints by clicking left margin of code lines
2. Use `print()` statements to see variable values
3. Check the "Problems" panel (Ctrl+Shift+M) for syntax errors

---

## 📚 Understanding the Data

### What are Argo Floats?
- Robotic instruments that drift in the ocean
- They dive to 2000m depth, then surface
- Collect temperature, salinity, and pressure data
- Transmit data via satellite every 10 days

### Data Types in This Project:
- **Meta files**: Information about the float itself
- **Profile files**: Vertical measurements (surface to depth)
- **Tech files**: Technical/diagnostic information
- **Individual profiles**: Single measurement cycles

### Key Measurements:
- **Temperature**: Ocean temperature at different depths
- **Salinity**: Salt content of seawater
- **Pressure**: Water pressure (indicates depth)
- **Location**: Latitude and longitude coordinates
- **Date/Time**: When measurements were taken

---

## 🚀 Next Steps

Once you're comfortable with the basics:

1. **Modify the scripts** to analyze specific regions or time periods
2. **Add new visualization types** (maps, 3D plots, animations)
3. **Connect additional data sources** (satellite data, weather data)
4. **Create web interfaces** using Flask or Django
5. **Implement machine learning** for pattern recognition

### Learning Resources:
- [Argo Program Overview](https://argo.ucsd.edu/)
- [NetCDF4 Python Tutorial](https://unidata.github.io/netcdf4-python/)
- [PostgreSQL Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- [Matplotlib Plotting Guide](https://matplotlib.org/stable/tutorials/index.html)

---

## 📞 Getting Help

If you encounter issues:

1. **Check the terminal output** for specific error messages
2. **Review this guide** for common solutions
3. **Check file permissions** and paths
4. **Verify PostgreSQL is running** and accessible
5. **Ensure virtual environment is activated**

### Debug Commands:
```bash
# Check Python environment
which python
pip list

# Check database connection
psql -h localhost -U nexion -d argo_data -c "SELECT version();"

# Check file accessibility
ls -la "/home/nexion/Desktop/SIH/raw data/"

# Test imports
python -c "import netCDF4, psycopg2, numpy; print('All imports successful!')"
```

---

## 🎉 Congratulations!

You now have a complete guide to working with this oceanographic data analysis project. Start with the simple scripts and gradually work your way up to more complex analyses. Remember to always activate your virtual environment before running any Python scripts!

**Happy coding and ocean exploring! 🌊🐍**
