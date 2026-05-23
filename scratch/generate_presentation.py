import os
import sys

# Try importing pptx, install it if missing
try:
    import pptx
except ImportError:
    print("python-pptx not found. Installing it now...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-pptx"])
    import pptx

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def create_presentation():
    prs = Presentation()
    
    # Set to widescreen 16:9 ratio
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Colors
    bg_color = RGBColor(26, 26, 26)       # Dark Charcoal
    title_color = RGBColor(96, 165, 250)   # Vibrant Blue
    body_color = RGBColor(220, 220, 220)   # Off-White
    accent_color = RGBColor(52, 211, 153)  # Emerald Green
    muted_color = RGBColor(156, 163, 175)  # Medium Grey
    
    # Helper to apply background color
    def set_bg(slide):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = bg_color

    # Helper to add standard title to slide
    def add_title(slide, text):
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.8))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = text
        p.font.name = "Arial"
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = title_color
        return title_box

    # Layout 6 is blank slide layout
    blank_layout = prs.slide_layouts[6]
    
    # -------------------------------------------------------------
    # SLIDE 1: Title Slide
    # -------------------------------------------------------------
    slide1 = prs.slides.add_slide(blank_layout)
    set_bg(slide1)
    
    title_box = slide1.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.333), Inches(3.5))
    tf = title_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    # Main Title
    p1 = tf.paragraphs[0]
    p1.text = "StudyMate AI"
    p1.font.name = "Arial"
    p1.font.size = Pt(56)
    p1.font.bold = True
    p1.font.color.rgb = title_color
    p1.alignment = PP_ALIGN.LEFT
    p1.space_after = Pt(10)
    
    # Subtitle
    p2 = tf.add_paragraph()
    p2.text = "An Intelligent Local Study Companion for High-Retention Learning"
    p2.font.name = "Arial"
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = accent_color
    p2.alignment = PP_ALIGN.LEFT
    p2.space_after = Pt(25)
    
    # Presenter Details
    p3 = tf.add_paragraph()
    p3.text = "Overcoming Information Overload, the Forgetting Curve, and Cloud Data Privacy Concerns"
    p3.font.name = "Arial"
    p3.font.size = Pt(15)
    p3.font.color.rgb = muted_color
    p3.alignment = PP_ALIGN.LEFT
    
    p4 = tf.add_paragraph()
    p4.text = "Core Engine: local SM-2 Spaced Repetition | Stateful Multi-Format Quizzes | Hybrid Retrieval Search"
    p4.font.name = "Arial"
    p4.font.size = Pt(14)
    p4.font.italic = True
    p4.font.color.rgb = muted_color
    p4.alignment = PP_ALIGN.LEFT

    # -------------------------------------------------------------
    # SLIDE 2: Problem Statement
    # -------------------------------------------------------------
    slide2 = prs.slides.add_slide(blank_layout)
    set_bg(slide2)
    add_title(slide2, "Problem Statement: Real-Life Learning Challenges")
    
    content_box = slide2.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.0))
    tf = content_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    points = [
        ("Passive Reading & Information Overload (Active Recall Deficit)", 
         "Students spend hours highlight-rereading textbooks, which leads to a false illusion of competence. Generating practice flashcards or quizzes manually is slow and tedious, preventing active recall."),
        ("The Ebbinghaus Forgetting Curve", 
         "Without mathematically timed reviews, learners forget up to 80% of new information within days. Standard study trackers are calendar-static; they fail to adapt to a student's confidence rating."),
        ("Fragmented Search & Focus Disruption", 
         "Scrolling through massive PDF chapters to resolve conceptual gaps breaks study flow. Pausing to look up definitions online introduces distractions, leading to fragmented learning."),
        ("Data Privacy Concerns & Subscription Barriers", 
         "Uploading proprietary textbooks, research drafts, or private study materials to third-party cloud-based AI engines raises data privacy concerns, requires internet, and incurs subscription costs.")
    ]
    
    for idx, (head, desc) in enumerate(points):
        p_head = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p_head.text = f"• {head}"
        p_head.font.name = "Arial"
        p_head.font.size = Pt(18)
        p_head.font.bold = True
        p_head.font.color.rgb = accent_color
        p_head.space_after = Pt(2)
        if idx > 0:
            p_head.space_before = Pt(14)
            
        p_desc = tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = "Arial"
        p_desc.font.size = Pt(14)
        p_desc.font.color.rgb = body_color
        p_desc.space_after = Pt(2)
        p_desc.level = 1

    # -------------------------------------------------------------
    # SLIDE 3: How We Fixed Them
    # -------------------------------------------------------------
    slide3 = prs.slides.add_slide(blank_layout)
    set_bg(slide3)
    add_title(slide3, "Proposed Solution: Systematic Learning Upgrades")
    
    content_box = slide3.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.0))
    tf = content_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    fixes = [
        ("Automated Active Recall Generation", 
         "Converts uploaded documents into interactive Multiple-Choice, True-False, and Short-Answer practice assessments instantly, forcing active recall with no manual creation overhead."),
        ("SuperMemo-2 (SM-2) Spaced Repetition", 
         "Integrates a relational SM-2 algorithm scheduler. Adjusts next-review intervals (1d, 6d, or interval * EF) based on user recall ratings (0-5), tackling the forgetting curve directly."),
        ("Hybrid Keyword-Semantic Search & Context Actions", 
         "Combines BM25 query proximity search and vector retrieval to find references instantly. Left-click right-click bindings let students highlight any PDF text to instantly explain it or convert to flashcard."),
        ("Local-First Secure Offline Engine", 
         "Orchestrates Llama 3.2:3b locally via Ollama and SQLite3. Resolves privacy threats by processing all PDFs and user data locally on the machine, with zero cloud dependency.")
    ]
    
    for idx, (head, desc) in enumerate(fixes):
        p_head = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p_head.text = f"• {head}"
        p_head.font.name = "Arial"
        p_head.font.size = Pt(18)
        p_head.font.bold = True
        p_head.font.color.rgb = title_color
        p_head.space_after = Pt(2)
        if idx > 0:
            p_head.space_before = Pt(14)
            
        p_desc = tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = "Arial"
        p_desc.font.size = Pt(14)
        p_desc.font.color.rgb = body_color
        p_desc.space_after = Pt(2)
        p_desc.level = 1

    # -------------------------------------------------------------
    # SLIDE 4: Technologies Used
    # -------------------------------------------------------------
    slide4 = prs.slides.add_slide(blank_layout)
    set_bg(slide4)
    add_title(slide4, "System Technology Stack")
    
    # Left column: Tech Stack Description
    col1 = slide4.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(5.5), Inches(5.0))
    tf1 = col1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
    
    techs = [
        ("Frontend / UI Framework", "CustomTkinter (Python wrapper for styling native tk widgets with dark/light themes, rounded canvas boundaries, and pack/grid layouts)."),
        ("Programming Language & Environment", "Python 3.10 with standard asynchronous threading workers for non-blocking UI executions during API calls."),
        ("Local Large Language Model (LLM)", "Ollama API running Llama 3.2 (3-billion parameter model) for offline semantic grading, explanations, and flashcard generates.")
    ]
    
    for idx, (head, desc) in enumerate(techs):
        p_head = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
        p_head.text = f"• {head}"
        p_head.font.name = "Arial"
        p_head.font.size = Pt(16)
        p_head.font.bold = True
        p_head.font.color.rgb = title_color
        p_head.space_after = Pt(2)
        if idx > 0:
            p_head.space_before = Pt(12)
            
        p_desc = tf1.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = "Arial"
        p_desc.font.size = Pt(13)
        p_desc.font.color.rgb = body_color
        p_desc.space_after = Pt(2)
        p_desc.level = 1

    # Right column: Data & Storage
    col2 = slide4.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.5), Inches(5.0))
    tf2 = col2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    
    techs_right = [
        ("Database & Persistence Layer", "SQLite3 relational storage engine. Maintains structured schemas for document tokens, chat messages, SRS cards, and quiz attempts."),
        ("Text Processing & PDF Extracting", "pdfplumber and PyPDF2 libraries integrated with clean regular expression tokenizers for AI text outputs."),
        ("Hybrid Scoring & Reranking Models", "BM25 keyterm relevance scoring combined with semantic vector distance scores for document retrieval queries.")
    ]
    
    for idx, (head, desc) in enumerate(techs_right):
        p_head = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
        p_head.text = f"• {head}"
        p_head.font.name = "Arial"
        p_head.font.size = Pt(16)
        p_head.font.bold = True
        p_head.font.color.rgb = accent_color
        p_head.space_after = Pt(2)
        if idx > 0:
            p_head.space_before = Pt(12)
            
        p_desc = tf2.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = "Arial"
        p_desc.font.size = Pt(13)
        p_desc.font.color.rgb = body_color
        p_desc.space_after = Pt(2)
        p_desc.level = 1

    # -------------------------------------------------------------
    # SLIDE 5: Key Features
    # -------------------------------------------------------------
    slide5 = prs.slides.add_slide(blank_layout)
    set_bg(slide5)
    add_title(slide5, "Key Features & Implementation Details")
    
    content_box = slide5.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.0))
    tf = content_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    feats = [
        ("SuperMemo-2 (SM-2) Spaced Repetition Engine", 
         "Calculates next card reviews dynamically using repetitions counters, intervals (1d, 6d, or interval * EF), and difficulty Ease Factors (floor of 1.3 for hard reviews)."),
        ("Stateful Dynamic Quiz & Asynchronous Grading", 
         "Supports Multiple Choice, True-False, and Short Answer formats. Runs LLM evaluations in bg thread workers with live progress bars and automatic offline keyword-overlap fallbacks."),
        ("Hybrid BM25 Keyword Search & Reranking", 
         "Refactored search engine using BM25 query weights, term proximity boost multipliers (for words matching in tight groups), and header matches weighting boosts."),
        ("Highlighted Text Preview Context Actions", 
         "Interactive document manager text pane binding right-click events to instantly explain definitions or generate new flashcard tokens to the database database.")
    ]
    
    for idx, (head, desc) in enumerate(feats):
        p_head = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p_head.text = f"• {head}"
        p_head.font.name = "Arial"
        p_head.font.size = Pt(18)
        p_head.font.bold = True
        p_head.font.color.rgb = title_color
        p_head.space_after = Pt(2)
        if idx > 0:
            p_head.space_before = Pt(14)
            
        p_desc = tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = "Arial"
        p_desc.font.size = Pt(14)
        p_desc.font.color.rgb = body_color
        p_desc.space_after = Pt(2)
        p_desc.level = 1

    # -------------------------------------------------------------
    # SLIDE 6: Future Enhancements
    # -------------------------------------------------------------
    slide6 = prs.slides.add_slide(blank_layout)
    set_bg(slide6)
    add_title(slide6, "Proposed Future Enhancements")
    
    content_box = slide6.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.0))
    tf = content_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    futures = [
        ("Multi-Device Database Synchronizing", 
         "Implementation of decentralized SQLite synchronization protocols to allow offline file transfers and study progress merging between laptop and mobile apps."),
        ("Pre-bundled Local Vector Database", 
         "Pack a lightweight local vector storage database (such as pre-compiled ChromaDB binary files) to ensure seamless semantic search out-of-the-box on all target systems."),
        ("Dynamic Multi-Model Orchestration", 
         "Develop intelligent query routing mechanisms that swap local models (e.g. Qwen-Math for calculation scripts, CodeLlama for programming code, Llama-3 for history summaries) dynamically based on tasks."),
        ("Peer-to-Peer Collaborative Study Rooms", 
         "Build local network discovery models allowing users on the same WiFi network to host shared study rooms, compete in timed quizzes, and exchange deck files.")
    ]
    
    for idx, (head, desc) in enumerate(futures):
        p_head = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p_head.text = f"• {head}"
        p_head.font.name = "Arial"
        p_head.font.size = Pt(18)
        p_head.font.bold = True
        p_head.font.color.rgb = accent_color
        p_head.space_after = Pt(2)
        if idx > 0:
            p_head.space_before = Pt(14)
            
        p_desc = tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = "Arial"
        p_desc.font.size = Pt(14)
        p_desc.font.color.rgb = body_color
        p_desc.space_after = Pt(2)
        p_desc.level = 1

    # -------------------------------------------------------------
    # SLIDE 7: Conclusion
    # -------------------------------------------------------------
    slide7 = prs.slides.add_slide(blank_layout)
    set_bg(slide7)
    add_title(slide7, "Conclusion")
    
    content_box = slide7.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.333), Inches(4.5))
    tf = content_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    concls = [
        "StudyMate AI proves that fully private, offline study engines using local AI are highly practical on standard computers.",
        "Automating active recall quizzes, spaced repetition scheduling, and hybrid keyterm indexes increases academic efficiency.",
        "Stateful implementation of SM-2 spaced repetitions, interactive quiz evaluations, and BM25 hybrid search builds a complete high-retention study platform.",
        "The architecture remains highly modular, cleanly separating UI components, database operations, mathematical scoring, and AI endpoints."
    ]
    
    for idx, text in enumerate(concls):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = f"✔  {text}"
        p.font.name = "Arial"
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = title_color
        p.space_after = Pt(5)
        if idx > 0:
            p.space_before = Pt(16)
            
        p.level = 0
        
    p_thank = tf.add_paragraph()
    p_thank.text = "Thank you! Open to questions from the panel."
    p_thank.font.name = "Arial"
    p_thank.font.size = Pt(18)
    p_thank.font.bold = True
    p_thank.font.color.rgb = accent_color
    p_thank.space_before = Pt(40)
    
    # Save the presentation
    output_filename = "StudyMateAI_Presentation_V2.pptx"
    prs.save(output_filename)
    print(f"Presentation saved successfully as {output_filename}")

if __name__ == '__main__':
    create_presentation()
