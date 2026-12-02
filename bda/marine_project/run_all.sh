#!/bin/bash
pip install -r requirements.txt
python3 generate_data.py
python3 analysis.py
streamlit run dashboard.py
