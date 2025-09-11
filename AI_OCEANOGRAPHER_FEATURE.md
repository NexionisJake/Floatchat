# AI Oceanographer Feature

This document describes the new AI-powered analysis feature for oceanographic profile data.

## Overview

The new `/api/v1/analyze` endpoint provides expert interpretation of oceanographic profile data. It uses a specialized AI model to analyze temperature and salinity profiles and generate a concise, insightful interpretation.

## API Endpoint

`POST /api/v1/analyze`

### Request Body

The endpoint expects a JSON body with the following structure:

```json
{
  "data_type": "temperature_profile",
  "platform_number": "1902673",
  "cycle_number": 1,
  "data_csv": "pressure,temperature\n1,20.5\n2,20.4\n3,20.3"
}
```

- `data_type`: The type of data to analyze. Can be `"temperature_profile"`, `"salinity_profile"`, or `"both_profiles"`.
- `platform_number`: The platform number of the Argo float.
- `cycle_number`: The cycle number of the profile.
- `data_csv`: A CSV formatted string of the profile data.

### Response Body

The endpoint returns a JSON object with the analysis and other information:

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

- `analysis`: The expert analysis of the profile data.
- `data_type`: The type of data that was analyzed.
- `platform_number`: The platform number of the Argo float.
- `cycle_number`: The cycle number of the profile.
- `performance`: The time it took to generate the analysis.

## How it works

The feature uses a dedicated AI model (`gemini-1.5-flash`) with a specialized prompt to generate the analysis. The prompt instructs the AI to act as a world-class oceanographer and provide a concise, insightful interpretation of the data. The endpoint also uses a cache to avoid re-running the AI for the same data profile.