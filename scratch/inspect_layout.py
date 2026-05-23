import tkinter as tk
import customtkinter as ctk
import sys
import os

# Make sure study tools modules are importable
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from main import StudyMateAI

def run_diagnostics():
    # Initialize the app
    app = StudyMateAI()
    root = app.root
    
    # Set size and map the window
    root.geometry("1200x800")
    root.update_idletasks()
    root.deiconify()
    
    # Mock some quiz attempts (3 correct, 7 incorrect)
    attempts = []
    for i in range(10):
        is_correct = (i < 3)
        attempts.append({
            'question_text': f"Question {i+1} text contents here...",
            'question_type': "Short Answer",
            'user_answer': "Correct Answer" if is_correct else "Wrong Answer",
            'correct_answer': "Correct Answer",
            'score': 100.0 if is_correct else 0.0,
            'feedback': f"Feedback for question {i+1}."
        })
        
    # Render quiz results
    app.render_quiz_results(30.0, 3, 10, attempts)
    
    # Update layout
    root.update()
    
    # Dump widget tree with sizes
    print("--- Widget Tree Dump ---")
    def dump_widgets(widget, name_path="", indent=0):
        name = widget.winfo_name()
        klass = widget.__class__.__name__
        w = widget.winfo_width()
        h = widget.winfo_height()
        x = widget.winfo_x()
        y = widget.winfo_y()
        manager = widget.winfo_manager()
        path = f"{name_path}/{klass}({name})"
        print(f"{'  ' * indent}{path} - Size: {w}x{h} at ({x}, {y}) - Managed by: {manager}")
        for child in widget.winfo_children():
            dump_widgets(child, path, indent + 1)
            
    dump_widgets(app.quiz_interactive_frame)
    root.destroy()

if __name__ == '__main__':
    run_diagnostics()
