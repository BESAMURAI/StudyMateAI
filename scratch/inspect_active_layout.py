import sys
import os
sys.path.append('c:/Users/junai/Documents/StudyMateAI')

import tkinter as tk
import customtkinter as ctk
from main import StudyMateAI

app = StudyMateAI()

# Setup dummy questions
app.quiz_questions = [
    {
        'question': "Multiple Choice: What is Junaid Naseer's field of study?",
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

# Make window visible and process all events
app.root.update_idletasks()
app.root.update()

# Dump widget hierarchy of the quiz tab
def dump_widget(w, indent=0):
    w.update_idletasks()
    w.update()
    print("  " * indent + f"{w.__class__.__name__} ({w.winfo_name()}): size={w.winfo_width()}x{w.winfo_height()}, visible={w.winfo_viewable()}, x={w.winfo_x()}, y={w.winfo_y()}")
    for child in w.winfo_children():
        dump_widget(child, indent + 1)

print("--- WIDGET TREE ---")
dump_widget(app.quiz_interactive_frame)

app.root.destroy()
