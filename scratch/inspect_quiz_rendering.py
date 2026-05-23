with open('c:/Users/junai/Documents/StudyMateAI/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
found = False
for idx, line in enumerate(lines):
    if 'def render_interactive_quiz' in line or 'def render_quiz_results' in line:
        print(f"Line {idx+1}: {line.strip()}")
