# Finance Flow Dashboard

A Python desktop application for tracking income, expenses, balance, and category-level spending through a clean Tkinter interface.

## Overview
Finance Flow Dashboard is a personal finance manager built in Python. It allows users to record income and expense entries, view category breakdowns, export transaction data, and monitor current balance through a simple desktop UI.

## Key features
- Add and delete income and expense entries
- Automatic balance, income, and expense summaries
- Category-based expense tracking
- Built-in input validation for amounts and dates
- JSON-based local data persistence
- TXT export for lightweight reporting
- Unit tests for parsing, formatting, and data persistence logic
- Responsive desktop interface built with Tkinter widgets and custom cards

## Tech stack
- Python 3
- Tkinter
- JSON for local storage
- unittest for testing

## Repository structure
```text
.
├── finance_flow_app.py
├── finance_data.json
├── finance_data.txt
├── tests/
│   └── test_finance_flow.py
└── assets/
```

## How to run
```bash
python finance_flow_app.py
```

## Run tests
```bash
python -m unittest discover -s tests
```

## What this project demonstrates
- Desktop application development in Python
- Data validation and clean user input handling
- Local persistence using structured JSON files
- Practical CRUD-style workflows for finance tracking
- Separation between UI behavior and core utility logic

## Suggested screenshots to add
Save 2 to 3 screenshots in `assets/` after you run the app:
- dashboard overview
- add income / add expense flow
- transaction history or category breakdown

## Interview talking points
- Built a Python GUI application instead of a console-only finance tracker.
- Added validation for user-entered dates and amounts to reduce bad input.
- Used JSON persistence so the app keeps state across sessions.
- Included tests to show reliability beyond the UI layer.

## Resume-ready summary
Developed a Python Tkinter finance dashboard for tracking income, expenses, balance, and category-level spending. Implemented input validation, JSON-based persistence, TXT export, and unit tests to support a reliable desktop workflow.
