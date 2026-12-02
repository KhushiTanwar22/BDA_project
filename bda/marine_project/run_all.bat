@echo off
pip install -r requirements.txt
python generate_data.py
python analysis.py
streamlit run dashboard.py
