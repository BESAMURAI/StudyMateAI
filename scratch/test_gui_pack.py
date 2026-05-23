import tkinter as tk
import customtkinter as ctk

root = ctk.CTk()
root.geometry("1200x800")

# Setup parent frame like main.py
quiz_container = ctk.CTkFrame(root, fg_color="transparent")
quiz_container.pack(fill="both", expand=True, padx=8, pady=(0, 8))

quiz_interactive_frame = ctk.CTkFrame(quiz_container)
quiz_interactive_frame.pack(fill="both", expand=True)

# Pack layout
header_frame = ctk.CTkFrame(quiz_interactive_frame, fg_color="red")
header_frame.pack(side="top", fill="x", padx=20, pady=(15, 5))
lbl = ctk.CTkLabel(header_frame, text="Question 1 of 10")
lbl.pack(side="left")

pb = ctk.CTkProgressBar(quiz_interactive_frame, width=400)
pb.pack(side="top", fill="x", padx=20, pady=(0, 15))

q_box = ctk.CTkTextbox(quiz_interactive_frame, height=80, font=ctk.CTkFont(size=15, weight="bold"), wrap="word")
q_box.pack(side="top", fill="x", padx=20, pady=5)
q_box.insert("1.0", "Multiple Choice: What is Junaid's current educational background?")

nav_buttons_frame = ctk.CTkFrame(quiz_interactive_frame, fg_color="blue")
nav_buttons_frame.pack(side="bottom", fill="x", pady=15, padx=20)
back_btn = ctk.CTkButton(nav_buttons_frame, text="◀ Back")
back_btn.pack(side="left")

input_container = ctk.CTkFrame(quiz_interactive_frame, fg_color="green")
input_container.pack(side="top", fill="both", expand=True, padx=30, pady=10)

# Short Answer widgets
lbl_ans = ctk.CTkLabel(input_container, text="Your Answer:", font=ctk.CTkFont(size=12, weight="bold"))
lbl_ans.pack(anchor="w", pady=(0, 5))
quiz_entry = ctk.CTkTextbox(input_container, height=120, font=ctk.CTkFont(size=13), wrap="word")
quiz_entry.pack(fill="both", expand=True)

def update_geom():
    root.update()
    print("quiz_interactive_frame:", quiz_interactive_frame.winfo_width(), "x", quiz_interactive_frame.winfo_height())
    print("input_container:", input_container.winfo_width(), "x", input_container.winfo_height())
    print("quiz_entry:", quiz_entry.winfo_width(), "x", quiz_entry.winfo_height())
    root.destroy()

root.after(100, update_geom)
root.mainloop()
