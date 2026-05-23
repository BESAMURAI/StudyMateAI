import sys
import os
sys.path.append('c:/Users/junai/Documents/StudyMateAI')

import tkinter as tk
import customtkinter as ctk
from main import StudyMateAI

# Create the app instance
app = StudyMateAI()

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

# Call render_interactive_quiz
app.render_interactive_quiz()

# Update idle tasks to compute geometry
app.root.update()

print("Interactive frame height:", app.quiz_interactive_frame.winfo_height())
print("Interactive frame children:")
for child in app.quiz_interactive_frame.winfo_children():
    print(f"- {child}: class={child.__class__.__name__}, grid_info={child.grid_info()}, size={child.winfo_width()}x{child.winfo_height()}")
    if isinstance(child, ctk.CTkFrame):
        print(f"  Frame children:")
        for subchild in child.winfo_children():
            print(f"    - {subchild}: class={subchild.__class__.__name__}, size={subchild.winfo_width()}x{subchild.winfo_height()}")

# Close the app
app.root.destroy()
