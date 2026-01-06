# Asana RL Seed Data Simulation

This repository contains a realistic, research-grade seed dataset generator for simulating an enterprise Asana workspace.  
The dataset is designed to support reinforcement learning (RL) environments for evaluating and training computer-use AI agents on real-world project management workflows.

The simulation represents a large B2B SaaS organization (5,000–10,000 employees) using Asana for Engineering, Marketing, and Operations workflows.


## Overview

Modern AI agents increasingly interact with enterprise software such as Asana to execute workflows, manage tasks, and automate processes.  
The effectiveness of such agents depends heavily on the realism of the underlying environment and data.

This project focuses on:
- High-fidelity relational modeling of Asana entities
- Realistic task, project, and team distributions
- Temporal and relational consistency
- Avoiding synthetic shortcuts that harm generalization

The generated SQLite database mirrors real Asana usage patterns, including incomplete tasks, overdue items, sparse comments, and heterogeneous workflows.

## Repository Structure

├── schema.sql # SQLite DDL
├── requirements.txt # Python dependencies
├── .env.example # Configuration template
├── src/
│ ├── main.py 
│ ├── generators/ # Data generation logic
│ ├── utils/ # Helpers (DB init, randomness, dates)
│ ├── scrapers/ # External data methodology
│ └── models/ # Data model placeholders
├── prompts/ # LLM prompt templates (documentation)
└── output/
└── asana_simulation.sqlite


---

## Setup Instructions

# 1.Create a virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env

# Run the full pipeline:
python src/main.py


This will:

-- Initialize the SQLite schema
-- Generate organization, teams, and users
-- Generate projects and workflow sections
-- Generate tasks, subtasks, comments, and tags
-- Persist the final dataset to:

output/asana_simulation.sqlite

# Reproducibility

Randomness is centrally controlled through a global seed to ensure reproducible dataset generation across runs.
Re-running the pipeline on a fresh database yields deterministic results.

# Output

The final SQLite database contains:

Realistic organizational structure

Multiple workflow types (Engineering, Marketing, Operations)

Sparse comments and tags

Incomplete, overdue, and unassigned tasks

Referential and temporal consistency

The database can be explored using standard SQLite tools such as DB Browser for SQLite.