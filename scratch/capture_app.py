import os
import sys
import time
from PIL import ImageGrab

project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_dir not in sys.path:
    sys.path.append(project_dir)

from main import StudyMateAI

# Run GUI
app = StudyMateAI()
app.root.geometry("800x600+50+50")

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
time.sleep(1) # Allow GUI to draw

# Get window position and size
x = app.root.winfo_rootx()
y = app.root.winfo_rooty()
w = app.root.winfo_width()
h = app.root.winfo_height()

# Grab screen bounds
bbox = (x, y, x + w, y + h)
screenshot = ImageGrab.grab(bbox)

# Save screenshot to artifact directory
artifact_dir = r"C:\Users\junai\.gemini\antigravity\brain\4232ae2e-43c9-4001-a5ad-6b99642669f0"
out_path = os.path.join(artifact_dir, "gui_debug.png")
screenshot.save(out_path)
print(f"Screenshot saved to {out_path}")

app.root.destroy()
