# 🌊 FloatChat - AI-Powered Oceanographic Data Analysis

An advanced Python-based system for processing, storing, and querying Argo oceanographic float data using natural language with **Google Gemini Pro AI**. This project provides tools to import NetCDF oceanographic data into PostgreSQL and interact with it through conversational AI queries.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?logo=postgresql&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-4285F4?logo=google&logoColor=white)
![NetCDF](https://img.shields.io/badge/NetCDF-scientific_data-green)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🔬 About Argo Program

The [Argo Program](https://argo.ucsd.edu/) is a global network of autonomous robotic floats that collect temperature, salinity, and pressure data from the world's oceans. These floats dive to depths of up to 2000 meters and surface every 10 days to transmit data via satellite.

## ✨ Features

- **🤖 AI-Powered Queries**: Ask questions in natural language using Google Gemini Pro
- **📥 Data Import**: Process NetCDF files from Argo floats into PostgreSQL
- **🗄️ Database Storage**: Efficient PostgreSQL storage with optimized schema
- **🌐 RESTful API**: Modern FastAPI backend for data access
- **🔍 Smart Data Exploration**: Natural language queries like "Show me temperature data for float 1902673"
- **📊 Data Visualization**: Traditional Python analysis tools included
- **📈 Statistical Analysis**: Temperature and salinity profiling capabilities
- **🗺️ Geographic Analysis**: Spatial data visualization support
- **🔄 Batch Processing**: Handle multiple float datasets efficiently
- **💰 Free AI Processing**: No-cost AI with Google Gemini Pro (free tier)
- **⚡ Real-time Responses**: Fast API responses with automatic documentation

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/NexionisJake/Floatchat.git
   cd Floatchat
   ```

2. **Set up Python virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install backend dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. **Install analysis tools dependencies**
   ```bash
4. **Install analysis tools dependencies**
   ```bash
   cd "read files"
   pip install -r requirements.txt
   ```

5. **Set up PostgreSQL database**
   ```bash
   # Create database and user
   sudo -u postgres psql
   CREATE DATABASE argo_data;
   CREATE USER nexion WITH PASSWORD 'nexion';
   GRANT ALL PRIVILEGES ON DATABASE argo_data TO nexion;
   \q
   ```

6. **Configure environment variables**
   ```bash
   # Create .env file in "read files/" directory
   # Add your database credentials and Google Gemini API key
   ```

7. **Get Google Gemini API Key (Free)**
   - Visit https://aistudio.google.com/
   - Sign in with Google account
   - Create a new API key
   - Add it to your .env file

## � Quick Start

### 1. Import Argo Data
```bash
cd "read files"
python argo_importer.py
```

### 2. Start the AI-Powered API Server
```bash
cd backend
uvicorn main:app --reload
```
🌐 **Access Points:**
- **API Server**: http://127.0.0.1:8000
- **Interactive API Docs**: http://127.0.0.1:8000/docs
- **Alternative Docs**: http://127.0.0.1:8000/redoc

### 3. Query Data with Natural Language! 🗣️

**Example Questions You Can Ask:**
```bash
# How many floats are in the database?
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "How many floats are in the database?"}'

# Show me all platform numbers
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "Show me all platform numbers"}'

# Get temperature and salinity data for a specific float
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "Show me temperature and salinity data for float 1902673"}'

# Find launch locations
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "What are the launch locations of all floats?"}'
```

### 4. Traditional Data Analysis (Optional)
```bash
cd "read files"
python argo_data_viewer.py  # Interactive analysis tool
python read_nc_files.py     # Quick NetCDF inspection
```

## 📁 Project Structure

```
Floatchat/
├── backend/                      # FastAPI AI Backend
│   ├── main.py                  # FastAPI application
│   ├── requirements.txt         # Backend dependencies
│   ├── test_api.py             # API testing script
│   ├── test_curl.sh            # Curl testing examples
│   └── README.md               # Backend documentation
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
| `backend/main.py` | AI-powered FastAPI backend | Primary API server for natural language queries |
| `argo_importer.py` | Import NetCDF data to PostgreSQL | Run first to populate database |
| `argo_data_viewer.py` | Interactive data analysis and visualization | Traditional analysis tool |
| `read_nc_files.py` | Direct NetCDF file inspection | Quick data preview |

## 📊 Data Schema

The project uses a normalized PostgreSQL schema:

- **argo_floats**: Float metadata (platform, launch info, PI details)
- **argo_profiles**: Profile data (temperature, salinity, pressure measurements)

## 🔧 Configuration

### Environment Setup

Create a `.env` file in the `read files/` directory:

```env
# Database Configuration
DB_NAME=argo_data
DB_USER=nexion
DB_PASSWORD=nexion
DB_HOST=localhost
DB_PORT=5432

# Google Gemini API Key (Get free at https://aistudio.google.com/)
GOOGLE_API_KEY=your_gemini_api_key_here
```

### Google Gemini API Setup (Free!)

1. **Visit Google AI Studio**: https://aistudio.google.com/
2. **Sign in** with your Google account
3. **Create API Key**: Click "Get API Key" → "Create API Key"
4. **Copy the key** and add it to your `.env` file
5. **Free Tier**: 15 requests per minute, 1,500 requests per day

**No credit card required!** The free tier is perfect for development and testing.

## 📈 Example Analysis

### AI-Powered Natural Language Queries 🤖

Once your API server is running, you can ask questions in plain English:

```bash
# Start the API server
cd backend && uvicorn main:app --reload

# Example conversations with your data:
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "How many floats are in the database?"}'
# Response: {"query": "SELECT COUNT(*) FROM argo_floats;", "data": [[2]]}

curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "Show me the launch locations of all floats"}'
# Response: Returns latitude/longitude data

curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "What are the platform numbers?"}'
# Response: {"data": [["1902670"], ["1902673"]]}
```

### Traditional Python Analysis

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

- [**Beginner's Guide**](BEGINNER_GUIDE.md) - Complete setup and usage guide
- [**Backend API Documentation**](backend/README.md) - FastAPI and Gemini integration details
- [**Google Gemini API**](https://ai.google.dev/docs) - Official Gemini documentation
- [**Argo Data Format**](https://argo.ucsd.edu/data/data-format/) - Official data format documentation
- [**NetCDF4-Python**](https://unidata.github.io/netcdf4-python/) - NetCDF library documentation
- [**FastAPI Docs**](https://fastapi.tiangolo.com/) - FastAPI framework documentation

## 🐛 Troubleshooting

Common issues and solutions:

### API Issues
- **"Connection refused"**: Make sure the FastAPI server is running (`uvicorn main:app --reload`)
- **"Google API key not found"**: Check your `.env` file has `GOOGLE_API_KEY=your_key_here`
- **"Rate limit exceeded"**: Free tier allows 15 requests/minute - wait a moment and try again

### Database Issues
- **Database connection errors**: Check PostgreSQL service and credentials in `.env`
- **Import errors**: Ensure virtual environment is activated and packages installed
- **"Table does not exist"**: Run `python argo_importer.py` first to create tables

### General Issues
- **NetCDF file errors**: Verify file paths and permissions in `raw data/` folder
- **Memory issues**: Process files in smaller batches
- **Module not found**: Make sure you're in the virtual environment (`source .venv/bin/activate`)

See [BEGINNER_GUIDE.md](BEGINNER_GUIDE.md) for detailed troubleshooting.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [**Argo Program**](https://argo.ucsd.edu/) for providing open oceanographic data
- [**Google**](https://ai.google.dev/) for the free Gemini Pro API
- [**GDAC**](https://www.seanoe.org/data/00311/42182/) for data distribution
- [**FastAPI**](https://fastapi.tiangolo.com/) for the amazing web framework
- Climate and ocean research community for their invaluable work

---

**Made with ❤️ for ocean and climate research | Powered by 🤖 Google Gemini Pro**
