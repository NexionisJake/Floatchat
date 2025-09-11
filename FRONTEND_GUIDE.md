# Frontend Guide

This guide provides instructions for frontend developers on how to interact with the new and enhanced features of the FloatChat AI API.

## Health Check

Before making any other requests, you can use the health check endpoint to verify that the API is running and connected to the database.

**Request:**
```
GET /api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "ai_model": "gemini-1.5-flash",
  "cache_info": {
    "hits": 0,
    "misses": 0,
    "maxsize": 128,
    "currsize": 0
  }
}
```

## Getting a List of Floats

To get a list of all available Argo floats, use the `/api/v1/floats` endpoint.

**Request:**
```
GET /api/v1/floats?limit=10
```

**Response:**
```json
{
  "columns": [
    "platform_number",
    "project_name",
    "pi_name",
    "launch_date",
    "launch_latitude",
    "launch_longitude"
  ],
  "data": [
    [
      "1902673",
      "ARVOR-I",
      "PI_NAME",
      "2022-01-01T00:00:00",
      -34.5,
      -45.5
    ]
  ],
  "count": 1,
  "performance": {
    "db_query_seconds": 0.012
  }
}
```

## Getting Cycles for a Float

Once you have a `platform_number`, you can get all the cycles for that float.

**Request:**
```
GET /api/v1/floats/1902673/cycles
```

**Response:**
```json
{
  "platform_number": "1902673",
  "columns": [
    "cycle_number",
    "profile_date",
    "latitude",
    "longitude"
  ],
  "data": [
    [
      1,
      "2022-01-11T00:00:00",
      -34.6,
      -45.6
    ]
  ],
  "cycle_count": 1,
  "performance": {
    "db_query_seconds": 0.008
  }
}
```

## Getting Profile Data

With a `platform_number` and `cycle_number`, you can get the actual profile data.

**Request:**
```
GET /api/v1/profile/1902673/1?variable=both
```

**Response:**
```json
{
  "platform_number": "1902673",
  "cycle_number": 1,
  "profile_date": "2022-01-11T00:00:00",
  "latitude": -34.6,
  "longitude": -45.6,
  "pres": [1, 2, 3],
  "temp": [20.5, 20.4, 20.3],
  "psal": [35.1, 35.1, 35.1],
  "performance": {
    "db_query_seconds": 0.005
  }
}
```

## AI-Powered Analysis

To get an AI-powered analysis of a profile, you need to send the data to the `/api/v1/analyze` endpoint.

**Request:**
```
POST /api/v1/analyze
Content-Type: application/json

{
  "data_type": "temperature_profile",
  "platform_number": "1902673",
  "cycle_number": 1,
  "data_csv": "pressure,temperature\n1,20.5\n2,20.4\n3,20.3"
}
```

**Response:**
```json
{
  "analysis": "The mixed layer extends to approximately 50 dbar, below which a sharp thermocline indicates a transition to colder, deeper water. The profile is typical for this region during the summer months.",
  "data_type": "temperature_profile",
  "platform_number": "1902673",
  "cycle_number": 1,
  "performance": {
    "ai_analysis_seconds": 1.234
  }
}
```

## Chat Endpoint

The chat endpoint `/api/v1/chat` remains the same, but the response now includes performance metrics.

**Request:**
```
POST /api/v1/chat
Content-Type: application/json

{
  "question": "What is the latest temperature recorded by float 1902673?"
}
```

**Response:**
```json
{
  "query": "SELECT temp[array_upper(temp, 1)] FROM argo_profiles WHERE platform_number = '1902673' ORDER BY profile_date DESC LIMIT 1;",
  "columns": ["temp"],
  "data": [[20.3]],
  "performance": {
    "ai_generation_seconds": 0.5,
    "db_query_seconds": 0.01,
    "total_seconds": 0.51
  }
}
```