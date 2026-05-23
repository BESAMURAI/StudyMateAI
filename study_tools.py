"""
Study Tools Generator Module
============================

Generates AI-powered study materials including flashcards, quizzes, and summaries
from uploaded PDF documents.
"""

import os
import sys
import subprocess
import re
import random
from typing import Dict, List, Tuple, Optional
from datetime import datetime

class StudyToolsGenerator:
    """Generates various study materials using AI and text analysis"""
    
    def __init__(self, ai_engine=None):
        """Initialize the study tools generator"""
        self.ai_engine = ai_engine
        self.ai_available = False
        self._check_ai_availability()
    
    def _check_ai_availability(self):
        """Check if AI services (Ollama) are available"""
        import requests
        if self.ai_engine:
            self.ai_available = self.ai_engine._is_ollama_running()
            if self.ai_available:
                self.ai_available = self.ai_engine.check_model_exists("llama3.2:3b")
        else:
            try:
                response = requests.get("http://localhost:11434/api/tags", timeout=2)
                self.ai_available = response.status_code == 200
            except Exception:
                self.ai_available = False
        
        if self.ai_available:
            print("[Study Tools] AI services available")
        else:
            print("[Study Tools] AI services not available, using rule-based generation")
    
    def generate_flashcards(self, documents: List[Dict], num_cards: int = 20) -> str:
        """Generate flashcards from the loaded documents"""
        if not documents:
            return "No documents loaded to generate flashcards from."
        
        print(f"[Study Tools] Generating {num_cards} flashcards...")
        
        if self.ai_available:
            return self._generate_ai_flashcards(documents, num_cards)
        else:
            return self._generate_rule_based_flashcards(documents, num_cards)
    
    def generate_quiz(self, documents: List[Dict], num_questions: int = 10) -> str:
        """Generate a quiz from the loaded documents"""
        if not documents:
            return "No documents loaded to generate quiz from."
        
        print(f"[Study Tools] Generating quiz with {num_questions} questions...")
        
        if self.ai_available:
            return self._generate_ai_quiz(documents, num_questions)
        else:
            return self._generate_rule_based_quiz(documents, num_questions)
    
    def generate_summary(self, documents: List[Dict]) -> str:
        """Generate a comprehensive summary from the loaded documents"""
        if not documents:
            return "No documents loaded to generate summary from."
        
        print("[Study Tools] Generating comprehensive summary...")
        
        if self.ai_available:
            return self._generate_ai_summary(documents)
        else:
            return self._generate_rule_based_summary(documents)
    
    # AI-powered generation methods
    
    def _generate_ai_flashcards(self, documents: List[Dict], num_cards: int) -> str:
        """Generate flashcards using AI"""
        try:
            # Combine text from all documents
            combined_text = self._combine_document_texts(documents, max_words=2000)
            
            prompt = f"""Based on the following study material, create {num_cards} flashcards for studying. Each flashcard should have a clear question on one side and a concise answer on the other.

Study Material:
{combined_text}

Format each flashcard as:
CARD X:
Q: [Question]
A: [Answer]

Focus on:
- Key concepts and definitions
- Important facts and figures
- Cause and effect relationships
- Key people, dates, and places
- Main ideas and principles

Generate {num_cards} flashcards now:"""
            
            ai_response = self._query_ai(prompt)
            
            if ai_response:
                return self._format_flashcards_output(ai_response, "AI-Generated")
            else:
                return self._generate_rule_based_flashcards(documents, num_cards)
                
        except Exception as e:
            print(f"[Study Tools] AI flashcard generation failed: {e}")
            return self._generate_rule_based_flashcards(documents, num_cards)
    
    def _generate_ai_quiz(self, documents: List[Dict], num_questions: int) -> str:
        """Generate quiz using AI"""
        try:
            combined_text = self._combine_document_texts(documents, max_words=2000)
            
            prompt = f"""Based on the following study material, create a {num_questions}-question quiz. Include a mix of question types: multiple choice, true/false, and short answer.

Study Material:
{combined_text}

Format:
Question X: [Question text]
Type: [Multiple Choice/True-False/Short Answer]
Options (if applicable): A) ... B) ... C) ... D) ...
Correct Answer: [Answer]
Explanation: [Brief explanation]

Create {num_questions} questions covering different topics from the material:"""
            
            ai_response = self._query_ai(prompt)
            
            if ai_response:
                return self._format_quiz_output(ai_response, "AI-Generated")
            else:
                return self._generate_rule_based_quiz(documents, num_questions)
                
        except Exception as e:
            print(f"[Study Tools] AI quiz generation failed: {e}")
            return self._generate_rule_based_quiz(documents, num_questions)
    
    def _generate_ai_summary(self, documents: List[Dict]) -> str:
        """Generate summary using AI"""
        try:
            combined_text = self._combine_document_texts(documents, max_words=3000)
            
            prompt = f"""Please create a comprehensive summary of the following study material. Organize it with clear headings and bullet points.

Study Material:
{combined_text}

Create a well-structured summary that includes:
1. Main topics and themes
2. Key concepts and definitions
3. Important facts and figures
4. Relationships between different concepts
5. Conclusions or key takeaways

Summary:"""
            
            ai_response = self._query_ai(prompt)
            
            if ai_response:
                return self._format_summary_output(ai_response, "AI-Generated")
            else:
                return self._generate_rule_based_summary(documents)
                
        except Exception as e:
            print(f"[Study Tools] AI summary generation failed: {e}")
            return self._generate_rule_based_summary(documents)
    
    # Rule-based generation methods (fallback)
    
    def _generate_rule_based_flashcards(self, documents: List[Dict], num_cards: int) -> str:
        """Generate flashcards using rule-based methods"""
        flashcards = []
        
        # Extract key information from documents
        key_phrases = self._extract_key_phrases(documents)
        definitions = self._extract_definitions(documents)
        important_sentences = self._extract_important_sentences(documents)
        
        card_count = 0
        
        # Create definition-based flashcards
        for term, definition in definitions[:num_cards//3]:
            if card_count >= num_cards:
                break
            flashcards.append({
                'question': f"What is {term}?",
                'answer': definition,
                'type': 'definition'
            })
            card_count += 1
        
        # Create concept-based flashcards
        for phrase in key_phrases[:num_cards//3]:
            if card_count >= num_cards:
                break
            if len(phrase) > 10:  # Avoid very short phrases
                flashcards.append({
                    'question': f"Explain: {phrase}",
                    'answer': f"This is a key concept from your study materials: {phrase}",
                    'type': 'concept'
                })
                card_count += 1
        
        # Create fact-based flashcards from important sentences
        for sentence in important_sentences[:num_cards//3]:
            if card_count >= num_cards:
                break
            # Try to create question from sentence
            question = self._sentence_to_question(sentence)
            if question:
                flashcards.append({
                    'question': question,
                    'answer': sentence,
                    'type': 'fact'
                })
                card_count += 1
        
        # Format output
        output = f"📇 Rule-Based Flashcards (Generated {len(flashcards)} cards)\n\n"
        
        for i, card in enumerate(flashcards, 1):
            output += f"CARD {i}:\n"
            output += f"Q: {card['question']}\n"
            output += f"A: {card['answer']}\n"
            output += f"Type: {card['type'].title()}\n\n"
        
        output += "💡 Tip: Review these flashcards regularly for better retention!"
        
        return output
    
    def _generate_rule_based_quiz(self, documents: List[Dict], num_questions: int) -> str:
        """Generate quiz using rule-based methods"""
        questions = []
        
        # Extract content for questions
        key_phrases = self._extract_key_phrases(documents)
        definitions = self._extract_definitions(documents)
        important_sentences = self._extract_important_sentences(documents)
        
        question_count = 0
        
        # Multiple choice questions from definitions
        for term, definition in definitions[:num_questions//2]:
            if question_count >= num_questions:
                break
            
            # Create wrong answers
            other_terms = [t for t, d in definitions if t != term]
            wrong_answers = random.sample(other_terms[:10], min(3, len(other_terms)))
            
            if len(wrong_answers) >= 2:  # Need at least 2 wrong answers
                options = [term] + wrong_answers
                random.shuffle(options)
                correct_idx = options.index(term) + 1
                
                questions.append({
                    'question': f"Which term best fits this definition: {definition}?",
                    'type': 'Multiple Choice',
                    'options': options,
                    'correct_answer': chr(64 + correct_idx),  # A, B, C, D
                    'explanation': f"The correct answer is {term}."
                })
                question_count += 1
        
        # True/False questions from important sentences
        for sentence in important_sentences[:num_questions//3]:
            if question_count >= num_questions:
                break
            
            questions.append({
                'question': f"True or False: {sentence}",
                'type': 'True-False',
                'options': ['True', 'False'],
                'correct_answer': 'True',
                'explanation': 'This statement appears in your study materials.'
            })
            question_count += 1
        
        # Short answer questions
        remaining = num_questions - len(questions)
        for phrase in key_phrases[:remaining]:
            questions.append({
                'question': f"Explain or define: {phrase}",
                'type': 'Short Answer',
                'options': None,
                'correct_answer': f"[Answer should explain the concept of {phrase}]",
                'explanation': f"This question tests understanding of the key concept: {phrase}"
            })
        
        # Format output
        output = f"❓ Rule-Based Quiz ({len(questions)} questions)\n\n"
        
        for i, q in enumerate(questions, 1):
            output += f"Question {i}: {q['question']}\n"
            output += f"Type: {q['type']}\n"
            
            if q['options'] and q['type'] == 'Multiple Choice':
                for j, option in enumerate(q['options'][:4], 1):
                    output += f"{chr(64 + j)}) {option}\n"
            elif q['options'] and q['type'] == 'True-False':
                output += "A) True\nB) False\n"
            
            output += f"Correct Answer: {q['correct_answer']}\n"
            output += f"Explanation: {q['explanation']}\n\n"
        
        return output
    
    def _generate_rule_based_summary(self, documents: List[Dict]) -> str:
        """Generate summary using rule-based methods"""
        
        # Combine all text
        all_text = ""
        doc_info = []
        
        for doc in documents:
            all_text += doc.get('text', '')
            doc_info.append({
                'name': doc.get('filename', 'Unknown'),
                'pages': doc.get('pages', 0),
                'words': doc.get('word_count', 0)
            })
        
        # Extract key information
        key_phrases = self._extract_key_phrases(documents, limit=15)
        definitions = self._extract_definitions(documents, limit=10)
        important_sentences = self._extract_important_sentences(documents, limit=10)
        
        # Generate summary
        output = "📄 Rule-Based Summary\n\n"
        
        # Document overview
        output += "📊 Document Overview:\n"
        for doc in doc_info:
            output += f"• {doc['name']} - {doc['pages']} pages, ~{doc['words']} words\n"
        output += f"• Total: {len(documents)} documents, {sum(d['words'] for d in doc_info)} words\n\n"
        
        # Key concepts
        if key_phrases:
            output += "🔑 Key Concepts:\n"
            for i, phrase in enumerate(key_phrases, 1):
                output += f"{i}. {phrase}\n"
            output += "\n"
        
        # Definitions found
        if definitions:
            output += "📖 Important Definitions:\n"
            for term, definition in definitions:
                output += f"• {term}: {definition}\n"
            output += "\n"
        
        # Key points
        if important_sentences:
            output += "💡 Key Points:\n"
            for i, sentence in enumerate(important_sentences, 1):
                output += f"{i}. {sentence}\n"
            output += "\n"
        
        output += "📚 Note: This is a rule-based summary. For more detailed analysis, ensure AI services are available."
        
        return output
    
    # Helper methods
    
    def _combine_document_texts(self, documents: List[Dict], max_words: int = 2000) -> str:
        """Combine text from multiple documents, limiting total word count"""
        combined = ""
        word_count = 0
        
        for doc in documents:
            text = doc.get('text', '')
            words = text.split()
            
            if word_count + len(words) <= max_words:
                combined += f"\n--- From {doc.get('filename', 'Unknown')} ---\n{text}\n"
                word_count += len(words)
            else:
                # Add partial text to reach limit
                remaining_words = max_words - word_count
                partial_text = ' '.join(words[:remaining_words])
                combined += f"\n--- From {doc.get('filename', 'Unknown')} (partial) ---\n{partial_text}\n"
                break
        
        return combined
    
    def _extract_key_phrases(self, documents: List[Dict], limit: int = 20) -> List[str]:
        """Extract key phrases from documents"""
        key_phrases = set()
        
        # Common patterns for key phrases
        phrase_patterns = [
            r'\b[A-Z][a-z]+ [A-Z][a-z]+\b',  # Proper nouns
            r'\b[a-z]+ [a-z]+ [a-z]+\b',     # Three-word phrases
            r'\b\w+tion\b',                   # Words ending in -tion
            r'\b\w+ism\b',                    # Words ending in -ism
            r'\b\w+ology\b',                  # Words ending in -ology
        ]
        
        for doc in documents:
            text = doc.get('text', '')
            
            for pattern in phrase_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if 5 <= len(match) <= 50:  # Reasonable length
                        key_phrases.add(match.strip())
            
            # Also look for capitalized phrases
            sentences = text.split('.')
            for sentence in sentences:
                words = sentence.split()
                for i in range(len(words)-1):
                    if words[i][0].isupper() and words[i+1][0].isupper():
                        phrase = f"{words[i]} {words[i+1]}"
                        if 5 <= len(phrase) <= 50:
                            key_phrases.add(phrase)
        
        return list(key_phrases)[:limit]
    
    def _extract_definitions(self, documents: List[Dict], limit: int = 15) -> List[Tuple[str, str]]:
        """Extract definitions from documents"""
        definitions = []
        
        # Definition patterns
        definition_patterns = [
            r'(\w+)\s+is\s+defined\s+as\s+([^.]+)',
            r'(\w+)\s+refers\s+to\s+([^.]+)',
            r'(\w+):\s+([^.]+)',
            r'(\w+)\s+means\s+([^.]+)',
            r'The\s+term\s+(\w+)\s+([^.]+)',
        ]
        
        for doc in documents:
            text = doc.get('text', '')
            
            for pattern in definition_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for term, definition in matches:
                    term = term.strip().title()
                    definition = definition.strip()
                    
                    if 3 <= len(term) <= 30 and 10 <= len(definition) <= 200:
                        definitions.append((term, definition))
        
        return definitions[:limit]
    
    def _extract_important_sentences(self, documents: List[Dict], limit: int = 15) -> List[str]:
        """Extract important sentences from documents"""
        important_sentences = []
        
        # Keywords that often indicate important sentences
        importance_keywords = [
            'important', 'significant', 'key', 'main', 'primary', 'fundamental',
            'essential', 'critical', 'major', 'crucial', 'vital', 'central',
            'therefore', 'thus', 'consequently', 'as a result', 'in conclusion'
        ]
        
        for doc in documents:
            text = doc.get('text', '')
            sentences = text.split('.')
            
            for sentence in sentences:
                sentence = sentence.strip()
                if 20 <= len(sentence) <= 300:  # Reasonable sentence length
                    # Check for importance indicators
                    sentence_lower = sentence.lower()
                    importance_score = sum(1 for keyword in importance_keywords 
                                        if keyword in sentence_lower)
                    
                    # Also consider sentences with numbers or specific details
                    if re.search(r'\d+', sentence):
                        importance_score += 1
                    
                    if re.search(r'[A-Z][a-z]+ [A-Z][a-z]+', sentence):  # Proper nouns
                        importance_score += 1
                    
                    if importance_score >= 1:
                        important_sentences.append(sentence)
        
        # Remove duplicates and sort by length (longer sentences often more informative)
        unique_sentences = list(set(important_sentences))
        unique_sentences.sort(key=len, reverse=True)
        
        return unique_sentences[:limit]
    
    def _sentence_to_question(self, sentence: str) -> Optional[str]:
        """Convert a sentence to a question"""
        sentence = sentence.strip()
        
        # Simple patterns to create questions
        if 'is' in sentence.lower():
            # "X is Y" -> "What is X?"
            parts = sentence.split(' is ', 1)
            if len(parts) == 2:
                subject = parts[0].strip()
                return f"What is {subject}?"
        
        if 'are' in sentence.lower():
            # "X are Y" -> "What are X?"
            parts = sentence.split(' are ', 1)
            if len(parts) == 2:
                subject = parts[0].strip()
                return f"What are {subject}?"
        
        # If contains a year, ask about it
        year_match = re.search(r'\b(19|20)\d{2}\b', sentence)
        if year_match:
            year = year_match.group()
            return f"What happened in {year}?"
        
        # Generic question
        if len(sentence.split()) > 5:
            return f"Explain: {sentence[:50]}..."
        
        return None
    
    def _query_ai(self, prompt: str, model: str = "llama3.2:3b") -> Optional[str]:
        """Query AI model with the given prompt via unified AIEngine client"""
        if self.ai_engine:
            return self.ai_engine._query_ollama(prompt, model)
        else:
            import requests
            try:
                payload = {
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                }
                headers = {"Content-Type": "application/json"}
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json=payload,
                    headers=headers,
                    timeout=120
                )
                if response.status_code == 200:
                    return response.json().get("response", "").strip()
            except Exception as e:
                print(f"[Study Tools] Fallback AI query failed: {e}")
            return None
    
    def _format_flashcards_output(self, ai_response: str, generation_type: str) -> str:
        """Format AI-generated flashcards output"""
        output = f"📇 {generation_type} Flashcards\n\n"
        output += ai_response
        output += "\n\n💡 Tip: Review these flashcards regularly for better retention!"
        return output
    
    def _format_quiz_output(self, ai_response: str, generation_type: str) -> str:
        """Format AI-generated quiz output"""
        output = f"❓ {generation_type} Quiz\n\n"
        output += ai_response
        output += "\n\n📚 Good luck with your studies!"
        return output
    
    def _format_summary_output(self, ai_response: str, generation_type: str) -> str:
        """Format AI-generated summary output"""
        output = f"📄 {generation_type} Summary\n\n"
        output += ai_response
        output += f"\n\n📊 Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        return output

    def parse_flashcards_text(self, flashcards_text: str) -> List[Dict]:
        """Parse raw flashcards text into a structured list of dicts"""
        cards = []
        # Support both "CARD X:" and plain "Q: ... A: ..." formats
        pattern = r"(?:CARD\s+\d+:\s*\n*)?Q:\s*(.*?)\s*\n*A:\s*(.*?)(?=\n*(?:CARD\s+\d+:|Q:|$))"
        matches = re.findall(pattern, flashcards_text, re.DOTALL | re.IGNORECASE)
        for q, a in matches:
            q_clean = q.strip().strip('"').strip("'")
            a_clean = a.strip().strip('"').strip("'")
            # If the tip or extra metadata is appended at the end of the last answer, strip it
            a_clean = re.split(r'\n(💡|Tip:)', a_clean)[0].strip()
            if q_clean and a_clean:
                cards.append({
                    'question': q_clean,
                    'answer': a_clean
                })
        return cards

    def parse_quiz_text(self, quiz_text: str) -> List[Dict]:
        """Parse raw quiz text into structured list of dicts containing question details"""
        questions = []
        # Find all question blocks starting with "Question X:", "Q X.", "1.", "Question 1", etc.
        # Uses negative lookahead to avoid splitting on decimal numbers like '1.5'
        blocks = re.split(r'(?:^|\n)\s*(?:Question|Q\b)?\s*\d+(?!\.\d)[\.:\)]', quiz_text, flags=re.IGNORECASE)
        
        for block in blocks[1:]:
            if not block.strip():
                continue
                
            lines = block.strip().split('\n')
            q_text_lines = []
            q_type = "Short Answer"
            options = []
            correct_ans = ""
            explanation = ""
            
            i = 0
            while i < len(lines):
                line = lines[i].strip()
                if line.lower().startswith("type:"):
                    type_str = line.split(":", 1)[1].strip().lower()
                    normalized_type = type_str.replace("-", " ").replace("/", " ")
                    if "multiple choice" in normalized_type:
                        q_type = "Multiple Choice"
                    elif "true false" in normalized_type or "tf" in normalized_type:
                        q_type = "True-False"
                    else:
                        q_type = "Short Answer"
                elif line.lower().startswith("options"):
                    opt_part = line.split(":", 1)[1].strip() if ":" in line else line
                    all_opt_text = opt_part
                    j = i + 1
                    while j < len(lines) and not any(lines[j].strip().lower().startswith(prefix) for prefix in ["correct answer:", "explanation:", "type:"]):
                        all_opt_text += "\n" + lines[j].strip()
                        j += 1
                    i = j - 1
                    
                    raw_opts = re.split(r'\b[A-D][\)\.]\s*', all_opt_text)
                    raw_opts = [o.strip() for o in raw_opts if o.strip()]
                    if raw_opts:
                        options = raw_opts
                elif line.lower().startswith("correct answer:"):
                    correct_ans = line.split(":", 1)[1].strip()
                elif line.lower().startswith("explanation:"):
                    exp_parts = [line.split(":", 1)[1].strip()]
                    j = i + 1
                    while j < len(lines):
                        exp_parts.append(lines[j].strip())
                        j += 1
                    explanation = " ".join([p for p in exp_parts if p])
                    break
                else:
                    # Skip option lines from leaking into question text if we don't have "options" header
                    is_opt_line = re.match(r'^\s*[A-D][\)\.]', line, re.IGNORECASE)
                    if not is_opt_line:
                        if not q_type or not correct_ans:
                            q_text_lines.append(line)
                i += 1
                
            q_text = " ".join(q_text_lines).strip()
            
            if q_type == "True-False" and not options:
                options = ["True", "False"]
                
            if q_type == "Multiple Choice" and not options:
                opt_matches = re.findall(r'\b([A-D])[\)\.]\s*(.*?)(?=\s*\b[A-D][\)\.]\s*|Correct Answer:|Explanation:|$)', block, re.DOTALL | re.IGNORECASE)
                if opt_matches:
                    options = [m[1].strip() for m in opt_matches]
            
            clean_correct = correct_ans.strip()
            if q_type == "Multiple Choice" and clean_correct:
                match = re.match(r'^([A-D])\b', clean_correct, re.IGNORECASE)
                if match:
                    clean_correct = match.group(1).upper()
                else:
                    for idx, opt in enumerate(options):
                        if opt.lower() == clean_correct.lower():
                            clean_correct = chr(65 + idx)
                            break
            elif q_type == "True-False" and clean_correct:
                if clean_correct.lower().startswith('t') or 'true' in clean_correct.lower():
                    clean_correct = "True"
                else:
                    clean_correct = "False"
                            
            if q_text:
                questions.append({
                    'question': q_text,
                    'type': q_type,
                    'options': options if options else None,
                    'correct_answer': clean_correct,
                    'explanation': explanation.strip()
                })
                
        return questions

    def grade_short_answer(self, question: str, correct: str, user_ans: str) -> Dict:
        """Grade a short answer question comparing user's answer to the correct answer"""
        import json
        clean_user = user_ans.strip().lower()
        clean_correct = correct.strip().lower()
        
        if not clean_user:
            return {"score": 0.0, "feedback": "No answer provided."}
            
        if self.ai_available:
            prompt = f"""You are an academic grader. Compare the user's answer to the reference correct answer for the given question.
Evaluate the semantic correctness, accuracy, and completeness.
Grade the user's answer on a scale from 0 to 100, where 100 is perfectly correct, and 0 is completely wrong.
Provide a brief, supportive, and constructive feedback explanation.

Question: {question}
Correct Reference Answer: {correct}
User's Answer: {user_ans}

Format your output EXACTLY as a JSON object with two fields:
{{
  "score": <integer from 0 to 100>,
  "feedback": "<brief feedback text>"
}}
Do not write any markdown wrappers, code blocks, or extra text. Return ONLY the JSON object."""
            
            try:
                response = self._query_ai(prompt)
                if response:
                    json_match = re.search(r'\{.*\}', response, re.DOTALL)
                    if json_match:
                        data = json.loads(json_match.group(0))
                        return {
                            "score": float(data.get("score", 0.0)),
                            "feedback": data.get("feedback", "No feedback provided.")
                        }
            except Exception as e:
                print(f"[Study Tools] Online grading failed: {e}")
                
        # Offline fallback: Jaccard overlap of words
        def get_word_tokens(text):
            return set(re.findall(r'\b\w+\b', text.lower()))
            
        user_tokens = get_word_tokens(clean_user)
        correct_tokens = get_word_tokens(clean_correct)
        
        STOP_WORDS = {
            'is', 'are', 'was', 'were', 'the', 'a', 'an', 'and', 'or', 'in', 'on', 'at', 'to', 'of', 'by', 'it', 'for', 'with', 'from', 'as'
        }
        user_content = user_tokens - STOP_WORDS
        correct_content = correct_tokens - STOP_WORDS
        
        if not correct_content:
            correct_content = correct_tokens
        if not user_content:
            user_content = user_tokens
            
        if not correct_content:
            return {"score": 0.0, "feedback": "Could not verify answer automatically."}
            
        intersection = user_content.intersection(correct_content)
        union = user_content.union(correct_content)
        
        jaccard = len(intersection) / len(union) if union else 0.0
        score = min(100.0, round(jaccard * 200.0, 1))
        
        feedback = f"Offline graded: overlap is {len(intersection)} out of {len(correct_content)} keywords."
        if score >= 80:
            feedback += " Excellent match!"
        elif score >= 50:
            feedback += " Partially correct, covers key points."
        else:
            feedback += " Low keyword overlap. Please review the reference answer."
            
        return {
            "score": score,
            "feedback": feedback
        }

def test_study_tools():
    """Test the study tools generator"""
    generator = StudyToolsGenerator()
    
    print("Study Tools Generator Test")
    print("=========================")
    
    # Create sample documents
    sample_docs = [
        {
            'filename': 'test1.pdf',
            'text': 'Machine learning is a subset of artificial intelligence that focuses on algorithms.',
            'pages': 1,
            'word_count': 15
        },
        {
            'filename': 'test2.pdf', 
            'text': 'Neural networks are computing systems inspired by biological neural networks.',
            'pages': 1,
            'word_count': 12
        }
    ]
    
    # Test flashcard generation
    print("Testing flashcard generation...")
    flashcards = generator.generate_flashcards(sample_docs, 5)
    print(f"Generated flashcards:\n{flashcards[:200]}...\n")
    
    # Test quiz generation
    print("Testing quiz generation...")
    quiz = generator.generate_quiz(sample_docs, 3)
    print(f"Generated quiz:\n{quiz[:200]}...\n")
    
    # Test summary generation
    print("Testing summary generation...")
    summary = generator.generate_summary(sample_docs)
    print(f"Generated summary:\n{summary[:200]}...\n")

if __name__ == "__main__":
    test_study_tools()
