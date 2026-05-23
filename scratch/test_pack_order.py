import os
import sys
import time

project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_dir not in sys.path:
    sys.path.append(project_dir)

from main import StudyMateAI

app = StudyMateAI()
app.root.geometry("800x600")

# Setup mock quiz
app.quiz_questions = [
    {
        'question': "What is Junaid's current educational background?",
        'type': "Short Answer",
        'options': None,
        'correct_answer': "Bachelor of Computer Applications",
        'explanation': "Junaid is studying BCA."
    }
]
app.quiz_current_q_idx = 0
app.quiz_user_answers = {}

# Switch to quiz tab and render
app.tabview.set("📚 Study Tools")
app.content_tabview.set("❓ Quiz")
app.quiz_view_mode = "interactive"
app.render_interactive_quiz()

# Update GUI
app.root.update()
app.root.update_idletasks()

print("====================================")
print("GEOMETRIES:")
print("====================================")
print(f"quiz_interactive_frame: {app.quiz_interactive_frame.winfo_geometry()}")

for child in app.quiz_interactive_frame.winfo_children():
    print(f"Child {child.__class__.__name__}: geometry={child.winfo_geometry()}, manager={child.winfo_manager()}")
    if hasattr(child, 'winfo_children'):
        for sub_child in child.winfo_children():
            print(f"  Sub-child {sub_child.__class__.__name__}: geometry={sub_child.winfo_geometry()}, manager={sub_child.winfo_manager()}")

app.root.destroy()
