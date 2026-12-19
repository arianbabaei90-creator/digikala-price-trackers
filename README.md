# Digikala Price Tracker

A small project I built to track smartphone prices on Digikala without opening the website every day.

The idea is simple: scrape product prices periodically, store every snapshot in PostgreSQL, show the latest prices in a simple web page / JSON API, and generate a multi-sheet Excel report for deeper analysis.

## What it does

- Scrapes Samsung phone listings from Digikala's search API
- Stores products and price history in PostgreSQL
- Uses SQL window functions to compare today's price with the previous snapshot
- Exposes the latest 20 products through FastAPI (HTML table + JSON endpoint)
- Generates an Excel report with 5 sheets: summary, important price changes, model analysis, memory analysis, and all data
- Runs with Docker Compose so the database, API, and scraper come up together

## Tech stack

- Python 3.12
- FastAPI
- PostgreSQL + SQLAlchemy
- Pandas + OpenPyXL
- Requests + Schedule
- Docker / Docker Compose

## Project layout

- `hard.py` – scraper and database writer
- `api.py` – FastAPI app for live table and JSON output
- `report.ipynb` – Pandas analysis and Excel report generator
- `db.py` – shared SQLAlchemy engine
- `postgres.sql` – table definitions for the first startup
- `docker-compose.yml` – database, API, and scraper services

## Running with Docker

1. Copy `.env.example` to `.env` and set your database credentials.
2. Start everything:

```bash
docker compose up -d --build