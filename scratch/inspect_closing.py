with open('c:/Users/junai/Documents/StudyMateAI/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for idx, line in enumerate(lines):
    if 'WM_DELETE_WINDOW' in line or 'on_closing' in line or 'close' in line.lower() or 'destroy' in line:
        print(f"Line {idx+1}: {line.strip()}")
