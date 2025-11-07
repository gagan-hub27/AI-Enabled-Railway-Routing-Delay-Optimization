# AI-Enabled Railway Routing & Delay Optimization

## Project Overview
This project uses historic train schedule and delay data to predict train delays and recommend route choices to minimise overall delay and cost.

## Folder Structure
railrouting-project/
│
├── data/
│ ├── stations.csv
│ ├── segments.csv
│ ├── schedule.csv
│ └── delay_history.csv
│
├── models/
│ ├── model.py
│ └── optimization.py
│
├── loaders/
│ └── data_loader.py
│
├── features/
│ └── features.py
│
├── dashboard/
│ └── dashboard_app.py
│
├── network.py
├── requirements.txt
└── README.md