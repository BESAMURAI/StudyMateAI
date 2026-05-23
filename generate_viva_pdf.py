"""
Script to generate a comprehensive PDF explaining how StudyMateAI works
For Viva/Presentation purposes
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime

def create_viva_pdf():
    """Create a comprehensive PDF explaining StudyMateAI"""
    
    # Create PDF document
    filename = "StudyMateAI_Viva_Explanation.pdf"
    doc = SimpleDocTemplate(filename, pagesize=A4,
                          rightMargin=72, leftMargin=72,
                          topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    story = []
    
    # Define custom styles
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a2e'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Heading style
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#16213e'),
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold'
    )
    
    # Subheading style
    subheading_style = ParagraphStyle(
        'CustomSubHeading',
        parent=styles['Heading3'],
        fontSize=14,
        textColor=colors.HexColor('#0f3460'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )
    
    # Body style
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#000000'),
        spaceAfter=12,
        alignment=TA_JUSTIFY,
        leading=14
    )
    
    # Code style
    code_style = ParagraphStyle(
        'CustomCode',
        parent=styles['Code'],
        fontSize=9,
        textColor=colors.HexColor('#2d3748'),
        backColor=colors.HexColor('#f7fafc'),
        leftIndent=20,
        rightIndent=20,
        spaceAfter=10
    )
    
    # Cover Page
    story.append(Spacer(1, 2*inch))
    story.append(Paragraph("StudyMate AI", title_style))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("Intelligent PDF Study Assistant", 
                          ParagraphStyle('Subtitle', parent=styles['Heading2'], 
                                       fontSize=18, alignment=TA_CENTER,
                                       textColor=colors.HexColor('#4a5568'))))
    story.append(Spacer(1, 0.5*inch))
    story.append(Paragraph("Project Explanation Document", 
                          ParagraphStyle('Subtitle2', parent=styles['Normal'], 
                                       fontSize=14, alignment=TA_CENTER,
                                       textColor=colors.HexColor('#718096'))))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", 
                          ParagraphStyle('Date', parent=styles['Normal'], 
                                       fontSize=10, alignment=TA_CENTER,
                                       textColor=colors.HexColor('#a0aec0'))))
    story.append(PageBreak())
    
    # Table of Contents
    story.append(Paragraph("Table of Contents", heading_style))
    toc_items = [
        "1. Project Overview",
        "2. System Architecture",
        "3. Core Components",
        "4. How It Works - Step by Step",
        "5. Key Features",
        "6. Technical Implementation",
        "7. Data Flow",
        "8. AI Integration",
        "9. Database Schema",
        "10. User Interface"
    ]
    
    for item in toc_items:
        story.append(Paragraph(item, body_style))
        story.append(Spacer(1, 0.1*inch))
    
    story.append(PageBreak())
    
    # 1. Project Overview
    story.append(Paragraph("1. Project Overview", heading_style))
    story.append(Paragraph(
        "StudyMate AI is an intelligent study companion application that transforms PDF documents "
        "into interactive study materials using artificial intelligence. The system helps students "
        "process large amounts of academic content efficiently by providing AI-powered question-answering, "
        "automatic generation of study materials (flashcards, quizzes, summaries), and progress tracking.",
        body_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("Main Objectives:", subheading_style))
    objectives = [
        "• Extract and process text from PDF documents intelligently",
        "• Provide AI-powered Q&A system with source citations",
        "• Auto-generate study materials (flashcards, quizzes, summaries)",
        "• Track study progress and provide analytics",
        "• Work completely offline with local AI processing"
    ]
    for obj in objectives:
        story.append(Paragraph(obj, body_style))
    
    story.append(PageBreak())
    
    # 2. System Architecture
    story.append(Paragraph("2. System Architecture", heading_style))
    story.append(Paragraph(
        "StudyMate AI follows a modular architecture with clear separation of concerns. "
        "The application is built using Python and consists of five main modules that work together "
        "to provide a seamless study experience.",
        body_style))
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("Architecture Diagram:", subheading_style))
    
    # Architecture table
    arch_data = [
        ['Layer', 'Component', 'Purpose'],
        ['Presentation', 'main.py (GUI)', 'User interface using CustomTkinter'],
        ['Processing', 'pdf_processor.py', 'PDF text extraction and analysis'],
        ['AI Engine', 'ai_engine.py', 'Question answering and RAG implementation'],
        ['Study Tools', 'study_tools.py', 'Generate flashcards, quizzes, summaries'],
        ['Data Layer', 'database_manager.py', 'SQLite database for persistence']
    ]
    
    arch_table = Table(arch_data, colWidths=[1.2*inch, 2.5*inch, 3.3*inch])
    arch_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d3748')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f7fafc')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')])
    ]))
    story.append(arch_table)
    story.append(Spacer(1, 0.2*inch))
    
    story.append(PageBreak())
    
    # 3. Core Components
    story.append(Paragraph("3. Core Components", heading_style))
    
    # 3.1 PDF Processor
    story.append(Paragraph("3.1 PDF Processor (pdf_processor.py)", subheading_style))
    story.append(Paragraph(
        "The PDF Processor module handles all PDF file operations. It supports multiple PDF extraction "
        "libraries (pdfplumber, PyMuPDF, PyPDF2) and tries them in order of preference to ensure maximum "
        "compatibility. The module extracts text, identifies sections, handles tables, and cleans the "
        "extracted content for further processing.",
        body_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("Key Features:", body_style))
    features_pdf = [
        "• Multi-library support with automatic fallback",
        "• Table extraction and formatting",
        "• Section identification (chapters, headings)",
        "• Text cleaning and normalization",
        "• Document metadata extraction (pages, word count)"
    ]
    for feat in features_pdf:
        story.append(Paragraph(feat, body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    # 3.2 AI Engine
    story.append(Paragraph("3.2 AI Engine (ai_engine.py)", subheading_style))
    story.append(Paragraph(
        "The AI Engine is the brain of the application. It implements RAG (Retrieval Augmented Generation) "
        "for contextual question answering. The engine uses ChromaDB for vector-based semantic search and "
        "Ollama for local AI processing. It maintains conversation context and can handle both document-based "
        "questions and web searches.",
        body_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("Key Features:", body_style))
    features_ai = [
        "• RAG implementation with vector database (ChromaDB)",
        "• Semantic search for relevant context retrieval",
        "• Conversation history and context awareness",
        "• Web search integration with /web command",
        "• Question difficulty analysis",
        "• Fallback mechanisms when AI is unavailable"
    ]
    for feat in features_ai:
        story.append(Paragraph(feat, body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    # 3.3 Study Tools Generator
    story.append(Paragraph("3.3 Study Tools Generator (study_tools.py)", subheading_style))
    story.append(Paragraph(
        "This module generates various study materials from uploaded documents. It uses AI when available "
        "and falls back to rule-based methods. It can create flashcards, quizzes (multiple choice, true/false, "
        "short answer), and comprehensive summaries.",
        body_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("Generation Methods:", body_style))
    methods = [
        "• AI-Powered: Uses Ollama to generate intelligent, context-aware materials",
        "• Rule-Based: Extracts key phrases, definitions, and important sentences using pattern matching"
    ]
    for method in methods:
        story.append(Paragraph(method, body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    # 3.4 Database Manager
    story.append(Paragraph("3.4 Database Manager (database_manager.py)", subheading_style))
    story.append(Paragraph(
        "Manages all data persistence using SQLite. Tracks sessions, documents, questions, study materials, "
        "and analytics. Provides comprehensive statistics and progress tracking.",
        body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    # 3.5 Main Application
    story.append(Paragraph("3.5 Main Application (main.py)", subheading_style))
    story.append(Paragraph(
        "The main GUI application built with CustomTkinter. Provides a modern, tabbed interface with four main "
        "sections: Document Manager, AI Assistant, Study Tools, and Progress Tracker. Handles all user "
        "interactions and coordinates between modules.",
        body_style))
    
    story.append(PageBreak())
    
    # 4. How It Works - Step by Step
    story.append(Paragraph("4. How It Works - Step by Step", heading_style))
    
    steps = [
        ("Step 1: PDF Upload", 
         "User uploads PDF files through the Document Manager tab. The system supports both single file "
         "and bulk folder uploads."),
        ("Step 2: Text Extraction", 
         "PDF Processor extracts text using available libraries (pdfplumber → PyMuPDF → PyPDF2). "
         "Text is cleaned, normalized, and structured with page markers."),
        ("Step 3: Document Indexing", 
         "Extracted text is added to the knowledge base. If ChromaDB is available, documents are split "
         "into chunks and embedded into the vector database for semantic search."),
        ("Step 4: User Interaction", 
         "Users can ask questions in the AI Assistant tab. The system searches for relevant context using "
         "vector similarity or keyword matching."),
        ("Step 5: AI Response Generation", 
         "Relevant context is retrieved and sent to Ollama AI model along with the question. The AI generates "
         "a contextual answer with source citations."),
        ("Step 6: Study Material Generation", 
         "Users can generate flashcards, quizzes, or summaries. The system uses AI when available, "
         "otherwise falls back to rule-based extraction."),
        ("Step 7: Progress Tracking", 
         "All activities are logged to SQLite database: sessions, questions asked, materials generated, "
         "and time spent studying.")
    ]
    
    for i, (step_title, step_desc) in enumerate(steps, 1):
        story.append(Paragraph(f"{step_title}", subheading_style))
        story.append(Paragraph(step_desc, body_style))
        story.append(Spacer(1, 0.15*inch))
    
    story.append(PageBreak())
    
    # 5. Key Features
    story.append(Paragraph("5. Key Features", heading_style))
    
    feature_categories = [
        ("Smart PDF Processing", [
            "• Multiple PDF library support with automatic fallback",
            "• Intelligent text extraction preserving structure",
            "• Table extraction and formatting",
            "• Section and chapter identification",
            "• Bulk folder processing"
        ]),
        ("AI-Powered Q&A System", [
            "• Natural language question answering",
            "• RAG (Retrieval Augmented Generation) implementation",
            "• Semantic search using vector embeddings",
            "• Source citations with document references",
            "• Conversation context awareness",
            "• Web search integration (/web command)"
        ]),
        ("Auto-Generated Study Materials", [
            "• Flashcards: Key concepts and definitions",
            "• Quizzes: Multiple choice, true/false, short answer",
            "• Summaries: Comprehensive document overviews",
            "• AI-powered and rule-based generation",
            "• Multiple versions with navigation"
        ]),
        ("Progress Tracking", [
            "• Session analytics and time tracking",
            "• Document usage statistics",
            "• Question performance analysis",
            "• Learning pattern insights",
            "• Daily and weekly analytics"
        ]),
        ("User Experience", [
            "• Modern GUI with CustomTkinter",
            "• Tabbed interface for easy navigation",
            "• Real-time progress indicators",
            "• Threaded operations for responsiveness",
            "• Error handling and user feedback"
        ])
    ]
    
    for category, features in feature_categories:
        story.append(Paragraph(category, subheading_style))
        for feature in features:
            story.append(Paragraph(feature, body_style))
        story.append(Spacer(1, 0.15*inch))
    
    story.append(PageBreak())
    
    # 6. Technical Implementation
    story.append(Paragraph("6. Technical Implementation", heading_style))
    
    story.append(Paragraph("6.1 Technology Stack", subheading_style))
    tech_stack = [
        "• Python 3.8+ - Core programming language",
        "• CustomTkinter - Modern GUI framework",
        "• SQLite - Local database for data persistence",
        "• ChromaDB - Vector database for semantic search",
        "• Ollama - Local AI model execution",
        "• pdfplumber/PyMuPDF/PyPDF2 - PDF processing libraries",
        "• BeautifulSoup - Web scraping for /web command"
    ]
    for tech in tech_stack:
        story.append(Paragraph(tech, body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("6.2 RAG Implementation", subheading_style))
    story.append(Paragraph(
        "The system implements Retrieval Augmented Generation (RAG) for accurate question answering:",
        body_style))
    rag_steps = [
        "1. Documents are split into chunks (500 words each)",
        "2. Chunks are embedded and stored in ChromaDB vector database",
        "3. User question is used as a query to find similar chunks",
        "4. Top 3-5 most relevant chunks are retrieved",
        "5. Retrieved context is sent to Ollama AI with the question",
        "6. AI generates answer based on the provided context",
        "7. Answer includes source citations from original documents"
    ]
    for step in rag_steps:
        story.append(Paragraph(step, body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("6.3 Fallback Mechanisms", subheading_style))
    story.append(Paragraph(
        "The system includes multiple fallback mechanisms to ensure functionality even when components are unavailable:",
        body_style))
    fallbacks = [
        "• PDF Processing: Tries pdfplumber → PyMuPDF → PyPDF2",
        "• AI Generation: Falls back to rule-based methods if Ollama unavailable",
        "• Vector Search: Falls back to keyword-based text search if ChromaDB unavailable",
        "• Study Tools: Uses pattern matching and extraction when AI unavailable"
    ]
    for fallback in fallbacks:
        story.append(Paragraph(fallback, body_style))
    
    story.append(PageBreak())
    
    # 7. Data Flow
    story.append(Paragraph("7. Data Flow", heading_style))
    
    story.append(Paragraph("7.1 Document Processing Flow", subheading_style))
    flow_text = """
    PDF Upload → Text Extraction → Content Cleaning → Document Indexing → 
    Vector Embedding (if available) → Knowledge Base Storage
    """
    story.append(Paragraph(flow_text, code_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("7.2 Question Answering Flow", subheading_style))
    qa_flow = """
    User Question → Query Parsing → Context Retrieval (Vector/Keyword Search) → 
    Context Preparation → AI Prompt Generation → Ollama Query → 
    Response Generation → Source Attribution → Display to User
    """
    story.append(Paragraph(qa_flow, code_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("7.3 Study Material Generation Flow", subheading_style))
    material_flow = """
    User Request → Document Text Combination → AI Prompt Creation (if available) → 
    AI Generation OR Rule-Based Extraction → Content Formatting → 
    Storage in Database → Display to User
    """
    story.append(Paragraph(material_flow, code_style))
    
    story.append(PageBreak())
    
    # 8. AI Integration
    story.append(Paragraph("8. AI Integration", heading_style))
    
    story.append(Paragraph("8.1 Ollama Integration", subheading_style))
    story.append(Paragraph(
        "The application uses Ollama for local AI processing, ensuring privacy and offline functionality. "
        "Ollama runs the llama3.2:3b model (or similar) locally on the user's machine.",
        body_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("Ollama Features:", body_style))
    ollama_features = [
        "• Automatic service detection and startup",
        "• Model querying via subprocess calls",
        "• Timeout handling (60s for Q&A, 120s for generation)",
        "• Error handling and graceful degradation"
    ]
    for feat in ollama_features:
        story.append(Paragraph(feat, body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("8.2 Vector Database (ChromaDB)", subheading_style))
    story.append(Paragraph(
        "ChromaDB provides semantic search capabilities. Documents are chunked and embedded, allowing "
        "the system to find relevant context based on meaning rather than just keywords.",
        body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("8.3 Conversation Context", subheading_style))
    story.append(Paragraph(
        "The system maintains conversation history (last 5 Q&A pairs) to handle follow-up questions. "
        "It detects follow-up indicators (pronouns, 'tell me more', etc.) and includes relevant context "
        "in AI prompts.",
        body_style))
    
    story.append(PageBreak())
    
    # 9. Database Schema
    story.append(Paragraph("9. Database Schema", heading_style))
    
    story.append(Paragraph("The SQLite database consists of the following tables:", body_style))
    story.append(Spacer(1, 0.1*inch))
    
    tables = [
        ("sessions", "Tracks study sessions with start/end times, duration, and activity counts"),
        ("documents", "Stores processed PDF metadata (filename, pages, word count, access stats)"),
        ("questions", "Logs all Q&A interactions with response times and ratings"),
        ("study_materials", "Saves generated flashcards, quizzes, and summaries"),
        ("user_preferences", "Stores user settings and preferences"),
        ("study_analytics", "Daily analytics including study time, questions asked, materials generated")
    ]
    
    for table_name, description in tables:
        story.append(Paragraph(f"• <b>{table_name}</b>: {description}", body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("9.1 Key Relationships", subheading_style))
    relationships = [
        "• sessions.id → questions.session_id (One-to-Many)",
        "• sessions.id → study_materials.session_id (One-to-Many)",
        "• Documents are independent but linked through questions and materials"
    ]
    for rel in relationships:
        story.append(Paragraph(rel, body_style))
    
    story.append(PageBreak())
    
    # 10. User Interface
    story.append(Paragraph("10. User Interface", heading_style))
    
    story.append(Paragraph("10.1 Tab Structure", subheading_style))
    tabs = [
        ("📁 Document Manager", "Upload PDFs, view loaded documents, clear documents"),
        ("💬 AI Assistant", "Ask questions, view chat history, web search with /web command"),
        ("📚 Study Tools", "Generate flashcards, quizzes, summaries with navigation"),
        ("📊 Progress Tracker", "View analytics, session stats, learning insights")
    ]
    
    for tab_name, description in tabs:
        story.append(Paragraph(f"• <b>{tab_name}</b>: {description}", body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("10.2 UI Features", subheading_style))
    ui_features = [
        "• Modern dark theme with CustomTkinter",
        "• Real-time progress bars for generation tasks",
        "• Countdown timers showing estimated completion",
        "• Scrollable content areas for long text",
        "• Navigation arrows for multiple generated versions",
        "• Regenerate buttons for creating new content",
        "• Status bar with current operation information"
    ]
    for feat in ui_features:
        story.append(Paragraph(feat, body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph("10.3 Threading", subheading_style))
    story.append(Paragraph(
        "All long-running operations (PDF processing, AI queries, material generation) run in background "
        "threads to keep the UI responsive. Progress updates are communicated back to the main thread using "
        "root.after() for thread-safe GUI updates.",
        body_style))
    
    story.append(PageBreak())
    
    # Conclusion
    story.append(Paragraph("Conclusion", heading_style))
    story.append(Paragraph(
        "StudyMate AI is a comprehensive study assistant that combines modern AI technology with practical "
        "study tools. Its modular architecture ensures maintainability and extensibility, while its fallback "
        "mechanisms guarantee functionality even when some components are unavailable. The system successfully "
        "demonstrates the application of RAG, vector databases, and local AI processing to create a useful "
        "educational tool that works completely offline.",
        body_style))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(
        "The project showcases skills in:",
        body_style))
    skills = [
        "• Python programming and software architecture",
        "• AI/ML integration (RAG, vector databases, LLMs)",
        "• GUI development with modern frameworks",
        "• Database design and management",
        "• PDF processing and text analysis",
        "• Multi-threading and asynchronous operations",
        "• Error handling and graceful degradation"
    ]
    for skill in skills:
        story.append(Paragraph(skill, body_style))
    
    # Build PDF
    doc.build(story)
    print(f"PDF created successfully: {filename}")

if __name__ == "__main__":
    try:
        create_viva_pdf()
    except ImportError:
        print("Error: reportlab is required. Install it with: pip install reportlab")
        print("Creating a simple text version instead...")
        # Could create a text file as fallback
    except Exception as e:
        print(f"Error creating PDF: {e}")


