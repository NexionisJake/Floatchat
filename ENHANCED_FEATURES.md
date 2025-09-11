# Enhanced Features

This document describes the new and enhanced features of the FloatChat AI API.

## New Endpoints

The API has been updated with several new endpoints to provide more structured access to the Argo data and new AI-powered analysis capabilities.

### Health Check

- **Endpoint:** `GET /api/v1/health`
- **Description:** A simple health check endpoint to verify the status of the API, database connection, and AI model.

### Get All Floats

- **Endpoint:** `GET /api/v1/floats`
- **Description:** Get metadata for all floats with an optional limit.
- **Query Parameters:**
  - `limit` (optional, default: 100): Maximum number of floats to return.

### Get Float Cycles

- **Endpoint:** `GET /api/v1/floats/{platform_number}/cycles`
- **Description:** Get all cycle numbers and dates for a specific float.

### Get Profile Data

- **Endpoint:** `GET /api/v1/profile/{platform_number}/{cycle_number}`
- **Description:** Get specific profile data for a float and cycle number. This is a fast, structured endpoint that bypasses AI generation.
- **Query Parameters:**
  - `variable` (optional, default: "temp"): Variable to retrieve. Can be `"temp"`, `"psal"`, or `"both"`.

### AI-Powered Analysis

- **Endpoint:** `POST /api/v1/analyze`
- **Description:** AI-powered analysis of oceanographic profile data. Provides expert interpretation of temperature/salinity profiles. See `AI_OCEANOGRAPHER_FEATURE.md` for more details.

## Enhanced Chat Endpoint

The existing `/api/v1/chat` endpoint has been enhanced with performance metrics and caching.

- **Caching:** The endpoint now uses an in-memory cache to avoid re-running identical questions.
- **Performance Metrics:** The response now includes performance metrics, such as the time it took to generate the SQL query and execute it.

## Improved AI Model

The AI model for the chat endpoint has been updated to use a more advanced prompt with few-shot examples to improve the accuracy and efficiency of the generated SQL queries.