#
# backend/main.py - Now powered by Google Gemini!
#
import os
import logging
import psycopg2
import warnings
from fastapi import FastAPI, HTTPException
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
    description="An API for querying Argo oceanographic data using natural language."
)

# Pydantic model for request body validation. Ensures 'question' is always a string.
class ChatRequest(BaseModel):
    question: str

# --- 3. LANGCHAIN AI SETUP (The "Brain") ---

# The Prompt Template is the instruction manual for the AI.
# It tells the AI its role, gives it the database schema for context,
# and provides the user's question.
prompt_template = PromptTemplate.from_template(
    """
    You are a PostgreSQL expert. Your task is to write a precise and efficient SQL query to answer the user's question based on the provided database schema.

    - Respond with ONLY the SQL query. Do not add any explanation, preamble, or markdown formatting.
    - If the question asks for a location, provide latitude and longitude.
    - If the question involves measurements like temperature or salinity, remember they are stored in arrays (`temp`, `psal`). You might need to unnest them or use array functions if the query requires it.

    ## Database Schema:
    {schema}

    ## User's Question:
    {question}

    SQL Query:
    """
)

# --- CHANGED: Initialize the LLM to use Google Gemini Pro ---
# We are replacing ChatOllama with ChatGoogleGenerativeAI.
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# The "chain" connects the prompt, the model, and an output parser.
# It's like an assembly line: Prompt -> LLM -> Clean Text Output
sql_chain: Runnable = prompt_template | llm | StrOutputParser()


# --- 4. API ENDPOINT DEFINITION ---

@app.post("/api/v1/chat")
async def get_chat_response(request: ChatRequest):
    """
    This is the main API endpoint. It orchestrates the Text-to-SQL process.
    """
    logging.info(f"Received question: {request.question}")
    
    try:
        # Step A: Generate the SQL query using the LangChain RAG pipeline
        generated_sql = sql_chain.invoke({
            "schema": DATABASE_SCHEMA,
            "question": request.question
        })
        logging.info(f"Generated SQL: {generated_sql}")

        # Step B: Execute the generated SQL securely
        conn = psycopg2.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            cur.execute(generated_sql)
            results = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
        conn.close()

        logging.info(f"Query returned {len(results)} rows.")
        return {"query": generated_sql, "columns": columns, "data": results}

    except psycopg2.Error as db_error:
        logging.error(f"Database error: {db_error}")
        raise HTTPException(status_code=400, detail=f"Database error: {db_error}")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        raise HTTPException(status_code=500, detail=f"An internal server error occurred: {e}")

# --- 5. HOW TO RUN THE SERVER ---
# Make sure you have added your Google API key to the .env file:
# GOOGLE_API_KEY="your_actual_api_key_here"
# Then open your terminal in the 'backend' directory and run:
# uvicorn main:app --reload
