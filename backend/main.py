#
# backend/main.py - Now powered by Google Gemini!
#
import os
import logging
import psycopg2
import warnings
import time
from functools import lru_cache
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI # CHANGED: Import Gemini
from langchain.prompts import PromptTemplate
from langchain.schema.runnable import Runnable
from langchain.schema import StrOutputParser

# --- 1. CONFIGURATION ---
# Load environment variables from the .env file in the parent directory
dotenv_path = os.path.join(os.path.dirname(__file__), '..', 'read files', '.env')
load_dotenv(dotenv_path=dotenv_path)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Get database config
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT")
}

# The "map" of your database that you will show to the AI
DATABASE_SCHEMA = """
Table: argo_floats (contains metadata for each float)
  platform_number VARCHAR(20) PRIMARY KEY,
  project_name VARCHAR(255),
  pi_name VARCHAR(255),
  launch_date TIMESTAMP,
  launch_latitude REAL,
  launch_longitude REAL
);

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
);
"""

# --- 2. FASTAPI APP INITIALIZATION ---
app = FastAPI(
    title="FloatChat AI API",
    description="An API for querying Argo oceanographic data using natural language and structured endpoints.",
    version="2.0.0"
)

# Pydantic model for request body validation. Ensures 'question' is always a string.
class ChatRequest(BaseModel):
    question: str

# Pydantic model for oceanographic analysis requests
class AnalysisRequest(BaseModel):
    data_type: str  # "temperature_profile", "salinity_profile", "both_profiles"
    platform_number: str
    cycle_number: int
    data_csv: str  # CSV formatted data string
    
class AnalysisResponse(BaseModel):
    analysis: str
    data_type: str
    platform_number: str
    cycle_number: int
    performance: dict

# Pydantic models for structured endpoints
class ProfileResponse(BaseModel):
    platform_number: str
    cycle_number: int
    profile_date: str
    latitude: float
    longitude: float
    pres: List[float]
    temp: Optional[List[float]] = None
    psal: Optional[List[float]] = None

class FloatMetadata(BaseModel):
    platform_number: str
    project_name: str
    pi_name: str
    launch_date: str
    launch_latitude: float
    launch_longitude: float

# --- 3. LANGCHAIN AI SETUP (The "Brain") ---

# The Prompt Template is the instruction manual for the AI.
# It tells the AI its role, gives it the database schema for context,
# and provides the user's question.
prompt_template = PromptTemplate.from_template(
"""### ROLE & TASK ###
You are an expert-level PostgreSQL data analyst and a query generation machine. Your sole purpose is to generate a single, precise, and efficient PostgreSQL query to answer the user's question based on the provided database schema, instructions, and examples.

### INSTRUCTIONS & CONSTRAINTS ###
1.  **SQL Only:** Your output MUST be ONLY the raw SQL query. Do not include any explanations, comments, or markdown like ` ```sql `.
2.  **Joins:** When data from both `argo_floats` and `argo_profiles` is needed, join them on `platform_number`.
3.  **Array Handling (`unnest`):** The `pres` (pressure), `temp` (temperature), and `psal` (salinity) columns are arrays. To query individual measurements, you MUST use the `unnest` function. See examples below.
4.  **Text Matching:** Use `ILIKE` for case-insensitive text searches (e.g., on `project_name`).
5.  **Date/Time Queries:** Use standard SQL functions like `DATE_TRUNC`, `EXTRACT`, or `BETWEEN` for date/time filtering on `launch_date` and `profile_date`.
6.  **Geographical Queries:** `latitude` and `longitude` are standard `REAL` types. Use operators like `<`, `>`, and `BETWEEN` for spatial filtering.
7.  **Safety:** NEVER generate queries that modify the database (e.g., `INSERT`, `UPDATE`, `DELETE`, `DROP`).

### FEW-SHOT EXAMPLES ###

# Example 1: Simple array query
- User Question: "What is the highest temperature recorded for float 1902673?"
- Correct SQL Query:
  SELECT MAX(t)
  FROM argo_profiles, unnest(temp) as t
  WHERE platform_number = '1902673';

# Example 2: Join and date filtering
- User Question: "Show me the project name and all cycle numbers for floats launched after January 1, 2022."
- Correct SQL Query:
  SELECT f.project_name, p.cycle_number
  FROM argo_floats f
  JOIN argo_profiles p ON f.platform_number = p.platform_number
  WHERE f.launch_date > '2022-01-01';

# Example 3: Complex array query with condition
- User Question: "Find the average temperature for float 1902673 where the pressure was greater than 500 dbar."
- Correct SQL Query:
  SELECT AVG(t.temp_val)
  FROM argo_profiles p, unnest(p.pres, p.temp) AS t(pres_val, temp_val)
  WHERE p.platform_number = '1902673' AND t.pres_val > 500;

### DATABASE SCHEMA ###
{schema}

### USER QUESTION ###
{question}

### SQL QUERY ###
"""
)

# --- CHANGED: Initialize the LLM to use Google Gemini Pro ---
# We are replacing ChatOllama with ChatGoogleGenerativeAI.
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Separate LLM instance for analysis with higher temperature for creativity
analysis_llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0.3,  # Slightly higher for more engaging explanations
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# The "chain" connects the prompt, the model, and an output parser.
# It's like an assembly line: Prompt -> LLM -> Clean Text Output
sql_chain: Runnable = prompt_template | llm | StrOutputParser()

# Analysis prompt template for oceanographic data interpretation
analysis_prompt_template = PromptTemplate.from_template(
"""### ROLE ###
You are a world-class oceanographer and data analyst with decades of experience interpreting marine data. Your expertise includes physical oceanography, marine chemistry, and ocean-atmosphere interactions.

### TASK ###
Analyze the provided oceanographic profile data and provide a concise, insightful interpretation that would be valuable to both students and researchers. Your analysis should be educational yet accessible.

### ANALYSIS GUIDELINES ###
1. **Length**: Keep your analysis to 3-4 sentences maximum
2. **Focus**: Identify and explain the most significant oceanographic features
3. **Language**: Use clear, engaging language that educates without overwhelming
4. **Scientific Accuracy**: Base interpretations on established oceanographic principles
5. **Context**: Consider typical ocean conditions and what makes this profile interesting or typical

### KEY FEATURES TO IDENTIFY (when present) ###
- **Mixed Layer**: Surface layer with uniform properties due to wind mixing
- **Thermocline/Halocline**: Zones of rapid temperature/salinity change
- **Deep Water Characteristics**: Properties of water masses below the thermocline
- **Unusual Features**: Inversions, intrusions, or other anomalies
- **Seasonal/Regional Context**: What these measurements tell us about the location and time

### DATA TO ANALYZE ###
**Profile Type**: {data_type}
**Location**: Float {platform_number}, Cycle {cycle_number}
**Data**:
{data_csv}

### EXPERT ANALYSIS ###
"""
)

# Analysis chain for oceanographic interpretation
analysis_chain: Runnable = analysis_prompt_template | analysis_llm | StrOutputParser()

@lru_cache(maxsize=256)
def run_ai_analysis(data_type: str, platform_number: str, cycle_number: int, data_csv: str):
    """
    Cached function to generate expert analysis using the specialized analysis chain.
    This avoids re-running the AI for the same data profile.
    """
    return analysis_chain.invoke({
        "data_type": data_type,
        "platform_number": platform_number,
        "cycle_number": cycle_number,
        "data_csv": data_csv
    })

# --- CACHING FUNCTION ---
@lru_cache(maxsize=128)
def run_ai_query(question: str):
    """
    Cached AI query function to avoid re-running identical questions.
    """
    try:
        # Generate SQL using the AI chain
        ai_start_time = time.time()
        generated_sql = sql_chain.invoke({
            "schema": DATABASE_SCHEMA,
            "question": question
        })
        ai_duration = time.time() - ai_start_time
        
        # Execute the database query
        db_start_time = time.time()
        conn = psycopg2.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            cur.execute(generated_sql)
            results = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
        conn.close()
        db_duration = time.time() - db_start_time
        
        return {
            "query": generated_sql,
            "columns": columns,
            "data": results,
            "performance": {
                "ai_generation_seconds": round(ai_duration, 3),
                "db_query_seconds": round(db_duration, 3),
                "total_seconds": round(ai_duration + db_duration, 3)
            }
        }
    except Exception as e:
        raise e


# --- 4. API ENDPOINT DEFINITIONS ---

@app.post("/api/v1/chat")
async def get_chat_response(request: ChatRequest):
    """
    Enhanced chat endpoint with performance metrics and caching.
    """
    logging.info(f"Received question: {request.question}")
    
    try:
        # Use the cached AI query function
        result = run_ai_query(request.question)
        logging.info(f"Query returned {len(result['data'])} rows in {result['performance']['total_seconds']}s")
        return result

    except psycopg2.Error as db_error:
        logging.error(f"Database error: {db_error}")
        raise HTTPException(status_code=400, detail=f"Database error: {db_error}")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        raise HTTPException(status_code=500, detail=f"An internal server error occurred: {e}")

@app.get("/api/v1/profile/{platform_number}/{cycle_number}")
async def get_profile_data(
    platform_number: str, 
    cycle_number: int, 
    variable: str = Query("temp", description="Variable to retrieve: 'temp', 'psal', or 'both'")
):
    """
    Get specific profile data for a float and cycle number.
    Fast, structured endpoint that bypasses AI generation.
    """
    try:
        start_time = time.time()
        conn = psycopg2.connect(**DB_CONFIG)
        
        # Build query based on variable selection
        if variable == "both":
            query = """
            SELECT platform_number, cycle_number, profile_date, latitude, longitude, pres, temp, psal
            FROM argo_profiles 
            WHERE platform_number = %s AND cycle_number = %s
            """
        elif variable == "temp":
            query = """
            SELECT platform_number, cycle_number, profile_date, latitude, longitude, pres, temp
            FROM argo_profiles 
            WHERE platform_number = %s AND cycle_number = %s
            """
        elif variable == "psal":
            query = """
            SELECT platform_number, cycle_number, profile_date, latitude, longitude, pres, psal
            FROM argo_profiles 
            WHERE platform_number = %s AND cycle_number = %s
            """
        else:
            raise HTTPException(status_code=400, detail="Variable must be 'temp', 'psal', or 'both'")
        
        with conn.cursor() as cur:
            cur.execute(query, (platform_number, cycle_number))
            result = cur.fetchone()
            columns = [desc[0] for desc in cur.description]
        
        conn.close()
        duration = time.time() - start_time
        
        if not result:
            raise HTTPException(status_code=404, detail="Profile not found")
        
        # Format the response
        response_data = dict(zip(columns, result))
        response_data["performance"] = {"db_query_seconds": round(duration, 3)}
        
        return response_data

    except psycopg2.Error as db_error:
        logging.error(f"Database error: {db_error}")
        raise HTTPException(status_code=400, detail=f"Database error: {db_error}")

@app.get("/api/v1/floats")
async def get_all_floats(limit: int = Query(100, description="Maximum number of floats to return")):
    """
    Get metadata for all floats with optional limit.
    """
    try:
        start_time = time.time()
        conn = psycopg2.connect(**DB_CONFIG)
        
        query = """
        SELECT platform_number, project_name, pi_name, launch_date, launch_latitude, launch_longitude
        FROM argo_floats 
        ORDER BY launch_date DESC
        LIMIT %s
        """
        
        with conn.cursor() as cur:
            cur.execute(query, (limit,))
            results = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
        
        conn.close()
        duration = time.time() - start_time
        
        return {
            "columns": columns,
            "data": results,
            "count": len(results),
            "performance": {"db_query_seconds": round(duration, 3)}
        }

    except psycopg2.Error as db_error:
        logging.error(f"Database error: {db_error}")
        raise HTTPException(status_code=400, detail=f"Database error: {db_error}")

@app.get("/api/v1/floats/{platform_number}/cycles")
async def get_float_cycles(platform_number: str):
    """
    Get all cycle numbers and dates for a specific float.
    """
    try:
        start_time = time.time()
        conn = psycopg2.connect(**DB_CONFIG)
        
        query = """
        SELECT cycle_number, profile_date, latitude, longitude
        FROM argo_profiles 
        WHERE platform_number = %s
        ORDER BY cycle_number
        """
        
        with conn.cursor() as cur:
            cur.execute(query, (platform_number,))
            results = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
        
        conn.close()
        duration = time.time() - start_time
        
        if not results:
            raise HTTPException(status_code=404, detail="Float not found")
        
        return {
            "platform_number": platform_number,
            "columns": columns,
            "data": results,
            "cycle_count": len(results),
            "performance": {"db_query_seconds": round(duration, 3)}
        }

    except psycopg2.Error as db_error:
        logging.error(f"Database error: {db_error}")
        raise HTTPException(status_code=400, detail=f"Database error: {db_error}")

@app.post("/api/v1/analyze")
async def analyze_oceanographic_data(request: AnalysisRequest):
    """
    AI-powered analysis of oceanographic profile data.
    Provides expert interpretation of temperature/salinity profiles.
    """
    try:
        start_time = time.time()
        
        analysis_result = run_ai_analysis(**request.dict())
        
        duration = time.time() - start_time
        
        logging.info(f"Generated analysis for {request.platform_number} cycle {request.cycle_number} in {duration:.2f}s")
        
        return {
            "analysis": analysis_result.strip(),
            "data_type": request.data_type,
            "platform_number": request.platform_number,
            "cycle_number": request.cycle_number,
            "performance": {
                "ai_analysis_seconds": round(duration, 3)
            }
        }
        
    except Exception as e:
        logging.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")

@app.get("/api/v1/health")
async def health_check():
    """
    Simple health check endpoint.
    """
    try:
        # Test database connection
        conn = psycopg2.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
        conn.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "ai_model": "gemini-1.5-flash",
            "cache_info": {
                "hits": run_ai_query.cache_info().hits,
                "misses": run_ai_query.cache_info().misses,
                "maxsize": run_ai_query.cache_info().maxsize,
                "currsize": run_ai_query.cache_info().currsize
            }
        }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# --- 5. HOW TO RUN THE SERVER ---
# Make sure you have added your Google API key to the .env file:
# GOOGLE_API_KEY="your_actual_api_key_here"
# Then open your terminal in the 'backend' directory and run:
# uvicorn main:app --reload
