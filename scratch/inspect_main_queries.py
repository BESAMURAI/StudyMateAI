with open('c:/Users/junai/Documents/StudyMateAI/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for idx, line in enumerate(lines):
    if 'get_all_documents' in line or 'get_document_stats' in line:
        print(f"main.py:{idx+1}: {line.strip()}")
