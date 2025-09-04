# 🌊 Argo Oceanographic Data Analysis Project

A comprehensive Python-based system for processing, storing, and analyzing Argo oceanographic float data. This project provides tools to import NetCDF oceanographic data into PostgreSQL and create interactive visualizations for climate and ocean research.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?logo=postgresql&logoColor=white)
![NetCDF](https://img.shields.io/badge/NetCDF-scientific_data-green)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🔬 About Argo Program

The [Argo Program](https://argo.ucsd.edu/) is a global network of autonomous robotic floats that collect temperature, salinity, and pressure data from the world's oceans. These floats dive to depths of up to 2000 meters and surface every 10 days to transmit data via satellite.

## ✨ Features

- **📥 Data Import**: Process NetCDF files from Argo floats
- **🗄️ Database Storage**: Efficient PostgreSQL storage with optimized schema
- **📊 Data Visualization**: Interactive plots and analysis tools
- **🔍 Data Exploration**: Query and filter oceanographic data
- **📈 Statistical Analysis**: Temperature and salinity profiling
- **🗺️ Geographic Analysis**: Spatial data visualization
- **🔄 Batch Processing**: Handle multiple float datasets

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/argo-oceanographic-analysis.git
   cd argo-oceanographic-analysis
   ```

2. **Set up Python virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   cd "read files"
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**
   ```bash
   # Create database and user
   sudo -u postgres psql
   CREATE DATABASE argo_data;
   CREATE USER your_username WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE argo_data TO your_username;
   \q
   ```

5. **Configure environment variables**
   ```bash
   # Copy and edit the .env file
   cp "read files/.env.example" "read files/.env"
   # Edit .env with your database credentials
   ```

## 📖 Usage

### 1. Import Argo Data
```bash
cd "read files"
python argo_importer.py
```

### 2. Explore Data
```bash
python argo_data_viewer.py
```

### 3. Quick Data Inspection
```bash
python read_nc_files.py
```

## 📁 Project Structure

```
argo-oceanographic-analysis/
├── raw data/                     # Original NetCDF data files
│   ├── 1902670_meta.nc          # Float metadata
│   └── 1902673/                 # Float 1902673 data
│       ├── 1902673_meta.nc      # Metadata
│       ├── 1902673_prof.nc      # Profile data
│       ├── 1902673_tech.nc      # Technical data
│       └── profiles/            # Individual profile files
├── read files/                   # Python analysis scripts
│   ├── argo_importer.py         # Data import utility
│   ├── argo_data_viewer.py      # Interactive data viewer
│   ├── read_nc_files.py         # NetCDF file reader
│   ├── requirements.txt         # Python dependencies
│   └── .env                     # Database configuration
├── BEGINNER_GUIDE.md            # Comprehensive setup guide
├── README.md                    # This file
└── .gitignore                   # Git ignore rules
```

## 🛠️ Scripts Overview

| Script | Purpose | Usage |
|--------|---------|-------|
| `argo_importer.py` | Import NetCDF data to PostgreSQL | Run first to populate database |
| `argo_data_viewer.py` | Interactive data analysis and visualization | Main analysis tool |
| `read_nc_files.py` | Direct NetCDF file inspection | Quick data preview |

## 📊 Data Schema

The project uses a normalized PostgreSQL schema:

- **argo_floats**: Float metadata (platform, launch info, PI details)
- **argo_profiles**: Profile data (temperature, salinity, pressure measurements)

## 🔧 Configuration

Edit the `.env` file in the `read files/` directory:

```env
DB_NAME=argo_data
DB_USER=your_username
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

## 📈 Example Analysis

```python
from argo_data_viewer import ArgoDataViewer

# Initialize viewer
viewer = ArgoDataViewer()
viewer.connect()

# Show database summary
viewer.show_database_summary()

# Create temperature profile plot
viewer.plot_temperature_profiles()

# Generate analysis report
viewer.generate_report()
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📚 Documentation

- [Beginner's Guide](BEGINNER_GUIDE.md) - Complete setup and usage guide
- [Argo Data Format](https://argo.ucsd.edu/data/data-format/) - Official data format documentation
- [NetCDF4-Python](https://unidata.github.io/netcdf4-python/) - NetCDF library documentation

## 🐛 Troubleshooting

Common issues and solutions:

- **Database connection errors**: Check PostgreSQL service and credentials
- **Import errors**: Ensure virtual environment is activated and packages installed
- **NetCDF file errors**: Verify file paths and permissions
- **Memory issues**: Process files in smaller batches

See [BEGINNER_GUIDE.md](BEGINNER_GUIDE.md) for detailed troubleshooting.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Argo Program](https://argo.ucsd.edu/) for providing open oceanographic data
- [GDAC](https://www.seanoe.org/data/00311/42182/) for data distribution
- Climate and ocean research community

## 📞 Support

For questions and support:
- Open an issue on GitHub
- Check the [Beginner's Guide](BEGINNER_GUIDE.md)
- Review existing issues and discussions

---

**Made with ❤️ for ocean and climate research**
