import tkinter as tk
import customtkinter as ctk

root = ctk.CTk()
root.geometry("1200x800")

# Setup parent frame like main.py
quiz_container = ctk.CTkFrame(root, fg_color="transparent")
quiz_container.pack(fill="both", expand=True, padx=8, pady=(0, 8))

quiz_interactive_frame = ctk.CTkFrame(quiz_container)
quiz_interactive_frame.pack(fill="both", expand=True)

# Grid layout
quiz_interactive_frame.grid_columnconfigure(0, weight=1)
quiz_interactive_frame.grid_rowconfigure(0, weight=0) # header_frame
quiz_interactive_frame.grid_rowconfigure(1, weight=0) # pb
quiz_interactive_frame.grid_rowconfigure(2, weight=0) # q_box
quiz_interactive_frame.grid_rowconfigure(3, weight=1) # input_container (expands)
quiz_interactive_frame.grid_rowconfigure(4, weight=0) # nav_buttons_frame

header_frame = ctk.CTkFrame(quiz_interactive_frame, fg_color="red") # red to debug
header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(15, 5))
lbl = ctk.CTkLabel(header_frame, text="Question 1 of 10")
lbl.pack(side="left")

pb = ctk.CTkProgressBar(quiz_interactive_frame, width=400)
pb.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 15))

q_box = ctk.CTkTextbox(quiz_interactive_frame, height=80, font=ctk.CTkFont(size=15, weight="bold"), wrap="word")
q_box.grid(row=2, column=0, sticky="ew", padx=20, pady=5)
q_box.insert("1.0", "Multiple Choice: What is Junaid's current educational background?")

input_container = ctk.CTkFrame(quiz_interactive_frame, fg_color="green") # green to debug
input_container.grid(row=3, column=0, sticky="nsew", padx=30, pady=10)

# Short Answer widgets
lbl_ans = ctk.CTkLabel(input_container, text="Your Answer:", font=ctk.CTkFont(size=12, weight="bold"))
lbl_ans.pack(anchor="w", pady=(0, 5))
quiz_entry = ctk.CTkTextbox(input_container, height=120, font=ctk.CTkFont(size=13), wrap="word")
quiz_entry.pack(fill="both", expand=True)

nav_buttons_frame = ctk.CTkFrame(quiz_interactive_frame, fg_color="blue") # blue to debug
nav_buttons_frame.grid(row=4, column=0, sticky="ew", pady=15, padx=20)
back_btn = ctk.CTkButton(nav_buttons_frame, text="◀ Back")
back_btn.pack(side="left")

def update_geom():
    root.update()
    print("quiz_interactive_frame:", quiz_interactive_frame.winfo_width(), "x", quiz_interactive_frame.winfo_height())
    print("input_container:", input_container.winfo_width(), "x", input_container.winfo_height())
    print("quiz_entry:", quiz_entry.winfo_width(), "x", quiz_entry.winfo_height())
    root.destroy()

root.after(100, update_geom)
root.mainloop()
