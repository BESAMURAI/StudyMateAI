import os
import sys
import tkinter as tk
import customtkinter as ctk

project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_dir not in sys.path:
    sys.path.append(project_dir)

from main import StudyMateAI

# Run Tkinter in headless mode
app = StudyMateAI()
app.root.withdraw() # Hide window

# Set up mock questions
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

# Force rendering
app.quiz_view_mode = "interactive"
app.render_interactive_quiz()

# Update idle tasks to compute geometry
app.root.update_idletasks()

print("====================================")
print("QUIZ FRAME LAYOUT DEBUG INFO")
print("====================================")
print(f"quiz_interactive_frame geometry: {app.quiz_interactive_frame.winfo_width()}x{app.quiz_interactive_frame.winfo_height()}")

def print_children(widget, indent=""):
    pack_info = widget.pack_info() if widget.winfo_manager() == 'pack' else 'grid/place'
    print(f"{indent}{widget.__class__.__name__}: geometry={widget.winfo_width()}x{widget.winfo_height()}, pack_info={pack_info}")
    for child in widget.winfo_children():
        print_children(child, indent + "  ")

print_children(app.quiz_interactive_frame)

app.root.destroy()
