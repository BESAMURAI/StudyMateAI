import sys
import os
sys.path.append('c:/Users/junai/Documents/StudyMateAI')

import tkinter as tk
import customtkinter as ctk
from main import StudyMateAI

app = StudyMateAI()

# Mock a loaded document so setup allows quiz creation if needed
app.loaded_documents = [{'filename': 'test.pdf', 'text': 'Dummy content about Junaid.'}]

# Setup dummy questions
app.quiz_questions = [
    {
        'question': "Multiple Choice: What is Junaid's current educational background?",
        'type': "Short Answer",
        'options': None,
        'correct_answer': "Bachelor's Degree",
        'explanation': "He is studying Bachelor's."
    }
]
app.quiz_current_q_idx = 0
app.quiz_view_mode = "interactive"

# Pack/forget text box, pack interactive frame as in main.py
app.quiz_textbox.pack_forget()
app.quiz_interactive_frame.pack(fill="both", expand=True)

# Call render_interactive_quiz
app.render_interactive_quiz()

# Update geometry
app.root.update_idletasks()
app.root.update()

# Let's check size of widgets inside interactive frame
print("quiz_interactive_frame size:", app.quiz_interactive_frame.winfo_width(), "x", app.quiz_interactive_frame.winfo_height())
for child in app.quiz_interactive_frame.winfo_children():
    grid_info = child.pack_info() if hasattr(child, 'pack_info') else {}
    print(f"Child {child.__class__.__name__}: pack_info={child.pack_info()}, size={child.winfo_width()}x{child.winfo_height()}")
    if child == app.quiz_interactive_frame.winfo_children()[-1]: # last packed child is input_container
        print("  input_container children:")
        for subchild in child.winfo_children():
            print(f"    Subchild {subchild.__class__.__name__}: size={subchild.winfo_width()}x{subchild.winfo_height()}, visible={subchild.winfo_viewable()}")

app.root.destroy()
