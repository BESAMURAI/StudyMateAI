import sys
sys.path.append('c:/Users/junai/Documents/StudyMateAI')
from study_tools import StudyToolsGenerator
from ai_engine import AIEngine

engine = AIEngine()
tools = StudyToolsGenerator(engine)

raw_quiz = """
Question 1: Multiple Choice: What is Junaid's current educational background?
Type: Short Answer
Correct Answer: Bachelor's Degree
Explanation: Junaid is studying Bachelor's.
"""

questions = tools.parse_quiz_text(raw_quiz)
print("Parsed questions:")
for idx, q in enumerate(questions):
    print(f"Question {idx+1}:")
    print("  Type:", q['type'])
    print("  Question:", repr(q['question']))
    print("  Options:", q['options'])
    print("  Correct Answer:", repr(q['correct_answer']))
    print("  Explanation:", repr(q['explanation']))
