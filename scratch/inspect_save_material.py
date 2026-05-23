with open('c:/Users/junai/Documents/StudyMateAI/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for idx, line in enumerate(lines):
    if 'save_study_material' in line:
        print(f"Line {idx+1}: {line.strip()}")
