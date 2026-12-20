# Intelligent Operation Theatre Scheduler
Maria Khan (2025382), Adeen Amir (2025061) | AI-211

Terminal-based Python application, no GUI or notebook. Open this folder in VS Code.

    py -m pip install -r requirements.txt
    py main.py
    py experiments.py
    py test_solver.py

Synthetic CSV files in data/ contain surgery IDs, surgeons, team sizes, theatre capacities and slot labels. The CSV files load automatically at startup. Option 7 checks the selected schedule directly. To change the input dataset, edit the CSV files in data/ before starting the program. Repair releases the minimum number of unaffected assignments necessary for feasibility and clears user locks after success. Experiments use 30 seeded synthetic cases; results.csv contains individual measurements. Nodes count recursive calls; backtracks count failed subtrees and propagation rejections. Runtime varies by machine.

The CLI replaces the Streamlit interface proposed originally. Confirm this change with the instructor. Final IEEE report, group number, GitHub URL and actual contribution statements must be completed before submission. AI assistance was used to generate and test code; authors must review and disclose actual use.

Run commands from this project folder because simple relative paths are used. Experiments use NumPy seed 211 and save three PNG graphs with a dark background. The updated random generator changes the benchmark instances; use the new results for the report. Only pandas, numpy, matplotlib and standard-library time are imported, apart from local project modules.
