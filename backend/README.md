# 🤖 FloatChat AI Backend

This is the FastAPI backend for the FloatChat AI application that provides natural language querying for Argo oceanographic data using **Google Gemini Pro** - a state-of-the-art, free AI model.

## 🚀 Features

- **🤖 Natural Language Queries**: Ask questions in plain English
- **⚡ FastAPI Framework**: Modern, fast web API with automatic documentation
- **🔗 Google Gemini Pro Integration**: Free AI model with excellent performance
- **🗄️ PostgreSQL Integration**: Direct database connectivity for oceanographic data
- **📖 Auto-Generated Docs**: Interactive API documentation at `/docs`
- **🔄 Hot Reload**: Automatic server restart during development

## 📋 Prerequisites

- **Google Gemini API Key** (free from Google AI Studio)
- PostgreSQL database with Argo data  
- Python 3.8+

## 🛠️ Setup Instructions

### 1. Get Your Free Gemini API Key

1. Visit https://aistudio.google.com/
2. Sign in with your Google account
3. Click "Get API Key" → "Create API Key in new project"
4. Copy the generated API key (starts with "AIza...")

### 2. Environment Variables

Add your API key to the `.env` file in the `read files` directory:

```bash
# Database Configuration
DB_NAME=argo_data
DB_USER=nexion
DB_PASSWORD=nexion
DB_HOST=localhost
DB_PORT=5432

# Google Gemini API Key
GOOGLE_API_KEY=AIzaSyABC123_your_actual_key_here
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Server

```bash
cd backend
uvicorn main:app --reload
```

The server will start on http://127.0.0.1:8000

## Key Features

✅ **100% Free** - Gemini Pro is free up to 1,500 requests/day  
✅ **Lightning Fast** - Cloud-based processing  
✅ **State-of-the-art** - Google's latest AI model  
✅ **No Local Resources** - No GPU or large model files needed  
✅ **High Accuracy** - Excellent for SQL generation tasks  
✅ **Easy Setup** - Just add API key and go!

## API Endpoints

### POST /api/v1/chat

Send a natural language question about the Argo data and get a SQL query result.

**Request Body:**
```json
{
  "question": "Your natural language question here"
}
```

**Response:**
```json
{
  "query": "Generated SQL query",
  "columns": ["column1", "column2", ...],
  "data": [["row1col1", "row1col2", ...], ["row2col1", "row2col2", ...]]
}
```

## Testing

Run the test script to verify the API is working:

```bash
python test_api.py
```

## API Documentation

Once the server is running, you can access:
- Interactive API docs: http://127.0.0.1:8000/docs
- ReDoc documentation: http://127.0.0.1:8000/redoc

## Database Schema

The AI is aware of the following database structure:

```sql
Table: argo_floats (contains metadata for each float)
  platform_number VARCHAR(20) PRIMARY KEY,
  project_name VARCHAR(255),
  pi_name VARCHAR(255),
  launch_date TIMESTAMP,
  launch_latitude REAL,
  launch_longitude REAL

Table: argo_profiles (contains data for each measurement cycle)
  id SERIAL PRIMARY KEY,
  platform_number VARCHAR(20) REFERENCES argo_floats(platform_number),
  cycle_number INTEGER,
  profile_date TIMESTAMP,
  latitude REAL,
  longitude REAL,
  pres REAL[], -- Array of pressure readings (dbar)
  temp REAL[], -- Array of temperature readings (°C)
  psal REAL[]  -- Array of salinity readings (PSU)
```

## Example Questions

- "Show me all platform numbers"
- "What are the temperature readings for float 1902673?"
- "Find all profiles with salinity measurements above 35 PSU"
- "Show me the launch locations of all floats"
