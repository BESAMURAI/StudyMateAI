import os

files = ['main.py', 'database_manager.py', 'pdf_processor.py', 'study_tools.py', 'ai_engine.py']
for f_name in files:
    path = os.path.join('c:/Users/junai/Documents/StudyMateAI', f_name)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        for idx, line in enumerate(lines):
            if 'study_score' in line:
                print(f"{f_name}:{idx+1}: {line.strip()}")
