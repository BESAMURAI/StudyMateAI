with open('c:/Users/junai/Documents/StudyMateAI/study_tools.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for idx, line in enumerate(lines):
    if 'def parse_quiz_text' in line:
        print(f"Line {idx+1}: {line.strip()}")
