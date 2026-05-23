"""
AI Engine Module
================

Handles AI-powered question answering and document analysis using Ollama.
Implements RAG (Retrieval Augmented Generation) for contextual responses.
"""

import os
import sys
import subprocess
import time
import json
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import threading
import requests
from bs4 import BeautifulSoup
import urllib.parse

# Try to import vector database libraries
try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

class AIEngine:
    """AI-powered question answering and document analysis"""
    
    def __init__(self):
        """Initialize the AI engine"""
        self.knowledge_base = []  # Simple in-memory storage as fallback
        self.embeddings_model = None
        self.vector_db = None
        self.ollama_service_active = False
        
        # Conversation context memory
        self.conversation_history = []  # Store recent Q&A pairs
        self.max_context_pairs = 5  # Keep last 5 Q&A exchanges
        
        # Initialize vector database if available
        self._init_vector_db()
        
        print(f"[AI Engine] Initialized with vector DB: {CHROMADB_AVAILABLE}")
    
    def _init_vector_db(self):
        """Initialize vector database for document embeddings"""
        if not CHROMADB_AVAILABLE:
            print("[AI Engine] ChromaDB not available, using simple text search")
            return
        
        try:
            # Initialize ChromaDB with persistent storage
            db_path = os.path.join(os.getcwd(), "studymate_db")
            os.makedirs(db_path, exist_ok=True)
            
            self.vector_db = chromadb.PersistentClient(path=db_path)
            
            # Create or get collection
            self.collection = self.vector_db.get_or_create_collection(
                name="study_documents",
                metadata={"description": "Study documents for Q&A"}
            )
            
            print(f"[AI Engine] Vector database initialized at {db_path}")
            
        except Exception as e:
            print(f"[AI Engine] Vector DB initialization failed: {e}")
            self.vector_db = None
    
    def add_document(self, doc_data: Dict):
        """Add a document to the knowledge base"""
        if not doc_data or not doc_data.get('text'):
            return
        
        # Add to simple knowledge base
        self.knowledge_base.append(doc_data)
        
        # Add to vector database if available
        if self.vector_db and self.collection:
            try:
                # Split document into chunks for better retrieval
                chunks = self._split_into_chunks(doc_data['text'], 500)  # 500 words per chunk
                
                for i, chunk in enumerate(chunks):
                    if chunk.strip():  # Skip empty chunks
                        doc_id = f"{doc_data['filename']}_chunk_{i}"
                        
                        # Add to collection
                        self.collection.add(
                            documents=[chunk],
                            ids=[doc_id],
                            metadatas=[{
                                "filename": doc_data['filename'],
                                "chunk_index": i,
                                "source": doc_data.get('filepath', ''),
                                "pages": doc_data.get('pages', 0)
                            }]
                        )
                
                print(f"[AI Engine] Added {len(chunks)} chunks from {doc_data['filename']} to vector DB")
                
            except Exception as e:
                print(f"[AI Engine] Failed to add document to vector DB: {e}")
    
    def clear_knowledge_base(self):
        """Clear all documents from knowledge base"""
        self.knowledge_base.clear()
        
        # Clear conversation history when clearing documents
        self.conversation_history.clear()
        
        # Clear vector database if available
        if self.vector_db and self.collection:
            try:
                # Delete the collection and recreate it
                self.vector_db.delete_collection("study_documents")
                self.collection = self.vector_db.create_collection(
                    name="study_documents",
                    metadata={"description": "Study documents for Q&A"}
                )
                print("[AI Engine] Vector database cleared")
            except Exception as e:
                print(f"[AI Engine] Failed to clear vector DB: {e}")
    
    def _add_to_conversation_history(self, question: str, response: str):
        """Add Q&A pair to conversation history"""
        # Add the new exchange
        self.conversation_history.append({
            'question': question,
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep only the most recent exchanges
        if len(self.conversation_history) > self.max_context_pairs:
            self.conversation_history = self.conversation_history[-self.max_context_pairs:]
    
    def _get_conversation_context(self) -> str:
        """Get recent conversation context as a formatted string"""
        if not self.conversation_history:
            return ""
        
        context_parts = []
        for exchange in self.conversation_history[-3:]:  # Use last 3 exchanges for context
            # Truncate long responses for context
            response_preview = exchange['response'][:200] + "..." if len(exchange['response']) > 200 else exchange['response']
            context_parts.append(f"Previous Q: {exchange['question']}\nPrevious A: {response_preview}")
        
        return "\n\n".join(context_parts)
    
    def _detect_follow_up_question(self, question: str) -> bool:
        """Detect if this is a follow-up question that needs conversation context"""
        if not self.conversation_history:
            return False
        
        question_lower = question.lower().strip()
        
        # If the question is very short, it is likely a follow-up
        words = question_lower.split()
        if len(words) <= 2:
            return True
        
        # Pronouns and references that suggest follow-up
        follow_up_indicators = [
            'it', 'that', 'this', 'they', 'them', 'those', 'these',
            'what about', 'how about', 'tell me more', 'more about',
            'advantages', 'disadvantages', 'benefits', 'drawbacks',
            'examples', 'example', 'pros and cons', 'more details',
            'explain more', 'elaborate', 'further', 'additionally',
            'also', 'and what about', 'what are the', 'explain', 'tell me'
        ]
        
        return any(indicator in question_lower for indicator in follow_up_indicators)

    def _condense_query(self, question: str) -> str:
        """Condense conversation history and current follow-up question into a standalone query"""
        if not self.conversation_history:
            return question
            
        history_text = ""
        for exchange in self.conversation_history[-3:]:
            history_text += f"User: {exchange['question']}\nAssistant: {exchange['response']}\n"
            
        condense_prompt = f"""Given the following conversation history and a follow-up question, rewrite the follow-up question to be a standalone question (in English) that contains all necessary context, so it can be used for searching documents. 
Do not answer the question, just return the rewritten question and nothing else.

Conversation History:
{history_text}
Follow-up Question: {question}

Standalone search query:"""

        print(f"[AI Engine] Condensing follow-up question: '{question}'")
        condensed = self._query_ollama(
            prompt=condense_prompt,
            model="llama3.2:3b",
            system_prompt="You are a query rewriting assistant. Output only the rewritten search query, no explanation, no conversation."
        )
        
        if condensed:
            condensed = condensed.strip().strip('"').strip("'")
            print(f"[AI Engine] Condensed standalone query: '{condensed}'")
            return condensed
            
        return question
    
    def _parse_command(self, input_text: str) -> Dict[str, str]:
        """Parse command prefixes from user input"""
        input_text = input_text.strip()
        
        # Check for /web command
        if input_text.lower().startswith('/web '):
            return {
                'command': 'web',
                'query': input_text[5:].strip()  # Remove '/web ' prefix
            }
        elif input_text.lower() == '/web':
            return {
                'command': 'web',
                'query': ''  # Empty query
            }
        
        # Add more commands here in the future if needed
        # elif input_text.lower().startswith('/help'):
        #     return {'command': 'help', 'query': input_text[5:].strip()}
        
        # Default: regular question (no command)
        return {
            'command': 'regular',
            'query': input_text
        }
    
    def answer_question(self, question: str) -> str:
        """Answer a question using the loaded documents and AI with optional /web command"""
        # Parse command prefix
        parsed_command = self._parse_command(question)
        command_type = parsed_command['command']
        actual_question = parsed_command['query']
        
        # Handle special commands first
        if command_type == 'web':
            if not actual_question.strip():
                return "🌐 **Web Search Command**\n\n**Usage:** `/web [your question]`\n\n**Examples:**\n• `/web What is machine learning?`\n• `/web How does photosynthesis work?`\n• `/web Latest news about artificial intelligence`\n\nType your question after `/web` to search online!"
            
            print(f"[AI Engine] Web search explicitly requested for: {actual_question}")
            
            # Check if this is a follow-up question that needs context
            enhanced_query = self._enhance_web_query_with_context(actual_question)
            print(f"[AI Engine] Enhanced search query: {enhanced_query}")
            
            web_results = self._web_search(enhanced_query)
            if web_results:
                response = self._generate_web_ai_response(actual_question, web_results, include_context=True)
            else:
                response = f"🌐 **Web Search Results**\n\nI couldn't find information about \"{actual_question}\" online. Please try a different search term or ask about your study materials instead."
            
            # Store this Q&A in conversation history as well
            self._add_to_conversation_history(f"/web {actual_question}", response)
            return response
        
        # Check for casual greetings and simple interactions first (intercept "who are you" etc. before checking documents)
        greeting_response = self._handle_casual_interaction(actual_question)
        if greeting_response:
            return greeting_response
            
        # For regular questions, we need documents loaded
        if not self.knowledge_base:
            return "No documents loaded. Please upload some PDFs first!\n\n💡 **Tip:** You can use `/web [your question]` to search online instead."
        
        # Check for document summary / "what is it about" queries
        question_lower = actual_question.lower().strip('?."\' ')
        doc_summary_patterns = [
            "what is it about", "whats it about", "what is this about", "what's this about",
            "what is the pdf about", "what's the pdf about", "what is the document about", 
            "what's the document about", "tell me about the document", "tell me about the pdf",
            "summarize the document", "summarize the pdf", "whats the project about", 
            "what is the project about", "so whats it about", "so what's it about",
            "what is the pdf about", "whats the pdf about", "whats the document about"
        ]
        is_doc_summary = question_lower in doc_summary_patterns or any(
            p in question_lower for p in [
                "whats it about", "what is it about", "what is this about", "what's this about",
                "whats the pdf about", "what is the pdf about", "whats the document about", 
                "what is the document about", "summarize the pdf", "summarize the document"
            ]
        )
        if is_doc_summary:
            print(f"[AI Engine] Document summary requested for: '{actual_question}'")
            previews = []
            for doc in self.knowledge_base:
                doc_text = doc.get('text', '')
                preview_text = doc_text[:2500]
                previews.append(f"Document Filename: {doc['filename']}\nContent Preview:\n{preview_text}...")
            combined_preview = "\n\n---\n\n".join(previews)
            system_prompt = (
                "You are StudyMate AI, a strict, focused academic study assistant. "
                "The user wants to know what their uploaded document(s) are about. "
                "Using the provided document previews, write a high-level summary/explanation of what the documents are. "
                "Be detailed, educational, well-structured, and format your output in markdown."
            )
            user_prompt = f"Here are the previews of the uploaded documents:\n\n{combined_preview}\n\nQuestion: {actual_question}\n\nAnswer:"
            response = self._query_ollama(user_prompt, system_prompt=system_prompt)
            if response:
                response += "\n\n📚 **Sources from your study materials:**\n"
                for i, doc in enumerate(self.knowledge_base, 1):
                    response += f"{i}. {doc['filename']}\n"
                self._add_to_conversation_history(actual_question, response)
                return response
        
        # Query condensation for RAG to handle history context (e.g. "what?")
        if self._detect_follow_up_question(actual_question):
            search_query = self._condense_query(actual_question)
        else:
            search_query = actual_question
            
        # Find relevant context from documents using the (possibly condensed) search query
        relevant_context = self._find_relevant_context(search_query)
        
        if not relevant_context:
            # No document context found - suggest using /web command
            return f"🤔 **I couldn't find information about \"{actual_question}\" in your study materials.**\n\n💡 **Try these options:**\n• Use `/web {actual_question}` to search online\n• Ask about topics that are in your uploaded PDFs\n• Upload more relevant study materials\n\n**Here are some topics I found in your materials:**\n{self._generate_question_suggestions()}"
        
        # Generate AI response with document context
        response = self._generate_ai_response(search_query, relevant_context)
        
        # Store this Q&A in conversation history using the original question
        self._add_to_conversation_history(actual_question, response)
        
        return response
    
    def _find_relevant_context(self, question: str, max_results: int = 5) -> List[str]:
        """Find relevant context from documents using hybrid vector/BM25 search if available"""
        # Get BM25 candidates
        bm25_results = self._simple_text_search_raw(question, max_results=20)
        
        # Try vector search if available
        vector_results = []
        if self.vector_db and self.collection:
            try:
                results = self.collection.query(
                    query_texts=[question],
                    n_results=20
                )
                if results and results['documents'] and results['documents'][0]:
                    for i, doc in enumerate(results['documents'][0]):
                        metadata = results['metadatas'][0][i]
                        dist = results['distances'][0][i] if ('distances' in results and results['distances']) else 1.0
                        # Convert L2 distance to similarity score
                        sim_score = 1.0 / (1.0 + dist)
                        vector_results.append({
                            'text': doc,
                            'source': metadata['filename'],
                            'score': sim_score
                        })
            except Exception as e:
                print(f"[AI Engine] Vector search failed: {e}")

        # If vector database is not available or returned no results, fall back to pure BM25
        if not vector_results:
            contexts = []
            for chunk in bm25_results[:max_results]:
                contexts.append(f"From {chunk['source']}:\n{chunk['text']}")
            return contexts

        # Normalize BM25 scores to [0, 1]
        if bm25_results:
            max_bm25 = max(r['score'] for r in bm25_results)
            min_bm25 = min(r['score'] for r in bm25_results)
            bm25_range = max_bm25 - min_bm25 if max_bm25 > min_bm25 else 1.0
            for r in bm25_results:
                r['norm_score'] = (r['score'] - min_bm25) / bm25_range
        else:
            max_bm25 = 0

        # Normalize vector scores to [0, 1]
        if vector_results:
            max_vec = max(r['score'] for r in vector_results)
            min_vec = min(r['score'] for r in vector_results)
            vec_range = max_vec - min_vec if max_vec > min_vec else 1.0
            for r in vector_results:
                r['norm_score'] = (r['score'] - min_vec) / vec_range
        else:
            max_vec = 0

        # Merge results using fuzzy deduplication and weighted scores
        combined = []
        
        def get_words(text):
            return set(re.findall(r'\b\w+\b', text.lower()))

        for vr in vector_results:
            vr_words = get_words(vr['text'])
            matched_bm25 = None
            for br in bm25_results:
                br_words = get_words(br['text'])
                intersection = len(vr_words.intersection(br_words))
                union = len(vr_words.union(br_words))
                jaccard = intersection / union if union > 0 else 0
                if jaccard > 0.4 or vr['text'] in br['text'] or br['text'] in vr['text']:
                    matched_bm25 = br
                    break
            
            if matched_bm25:
                # Merge and average scores
                combined_score = 0.5 * vr['norm_score'] + 0.5 * matched_bm25['norm_score']
                combined.append({
                    'text': vr['text'] if len(vr['text']) > len(matched_bm25['text']) else matched_bm25['text'],
                    'source': vr['source'],
                    'score': combined_score
                })
                bm25_results.remove(matched_bm25)
            else:
                # Pure vector match (weighted half-weight since it did not match BM25)
                combined.append({
                    'text': vr['text'],
                    'source': vr['source'],
                    'score': 0.5 * vr['norm_score']
                })

        # Add remaining BM25 results
        for br in bm25_results:
            combined.append({
                'text': br['text'],
                'source': br['source'],
                'score': 0.5 * br['norm_score']
            })

        # Sort by combined score descending
        combined.sort(key=lambda x: x['score'], reverse=True)
        
        contexts = []
        for chunk in combined[:max_results]:
            contexts.append(f"From {chunk['source']}:\n{chunk['text']}")
        return contexts

    def _is_header(self, seg: str) -> bool:
        """Helper to determine if a segment contains a heading or project title"""
        s = seg.strip()
        if not s:
            return False
        # Short headings (up to 60 characters)
        if len(s) <= 60:
            letters = [c for c in s if c.isalpha()]
            if letters and all(c.isupper() for c in letters):
                return True
            if re.match(r'^(?:\d+\.|\*|\-|\u2022|)\s+', s):
                return True
            words = [w for w in re.findall(r'\b\w+\b', s) if w[0].isalpha()]
            if words:
                cap_words = sum(1 for w in words if w[0].isupper())
                if cap_words / len(words) >= 0.7:
                    return True

        # Heading patterns inside longer segments
        all_caps = re.findall(r'\b[A-Z]{3,}(?:\s+[A-Z]{3,})+\b', s)
        if all_caps and any(len(ac) > 8 for ac in all_caps):
            return True
        title_case = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b', s)
        if title_case and any(len(tc) > 10 for tc in title_case):
            return True
        return False

    def _simple_text_search_raw(self, question: str, max_results: int = 5) -> List[Dict]:
        """BM25 search ranking algorithm across document sliding windows"""
        STOP_WORDS = {
            'what', 'does', 'have', 'who', 'how', 'why', 'when', 'where', 'who', 'whom',
            'the', 'and', 'for', 'with', 'from', 'this', 'that', 'these', 'those', 'about',
            'his', 'her', 'their', 'our', 'your', 'you', 'are', 'was', 'were', 'been', 'has',
            'had', 'did', 'does', 'doing', 'will', 'would', 'should', 'can', 'could', 'may',
            'might', 'must', 'into', 'onto', 'upon', 'than', 'then', 'them', 'they', 'him',
            'she', 'its', 'their', 'a', 'an', 'in', 'on', 'at', 'to', 'of', 'by', 'is', 'it',
            'he', 'she', 'they', 'we', 'us', 'me', 'him', 'her', 'them', 'so', 'itself', 'do',
            'did', 'done', 'having', 'been', 'be', 'am'
        }
        
        words = [w.strip('.,!?;:"()[]{}').lower() for w in question.split()]
        filtered_words = [w for w in words if w and w not in STOP_WORDS and len(w) > 1]
        
        if not filtered_words:
            filtered_words = [w for w in words if len(w) > 2]
            
        if not filtered_words:
            return []
            
        expanded_keywords = []
        for kw in filtered_words:
            expanded_keywords.append(kw)
            if kw.endswith('s') and len(kw) > 3:
                expanded_keywords.append(kw[:-1])
            elif not kw.endswith('s') and len(kw) > 3:
                expanded_keywords.append(kw + 's')
        expanded_keywords = list(dict.fromkeys(expanded_keywords))
        
        all_windows = []
        for doc in self.knowledge_base:
            if not doc.get('text'):
                continue
                
            raw_segments = re.split(r'(?:\n+|\. |\? |\! )', doc['text'])
            segments = [s.strip() for s in raw_segments if s.strip()]
            
            if not segments:
                continue
                
            window_size = 5
            for i in range(0, len(segments) - window_size + 1):
                win_segs = segments[i:i + window_size]
                window_text = "\n".join(win_segs)
                all_windows.append({
                    'idx': i,
                    'text': window_text,
                    'segments': win_segs,
                    'source': doc['filename']
                })
                
            if len(segments) > 0 and len(segments) < window_size:
                all_windows.append({
                    'idx': 0,
                    'text': "\n".join(segments),
                    'segments': segments,
                    'source': doc['filename']
                })
                
        N = len(all_windows)
        if N == 0:
            return []
            
        def tokenize(text):
            return [w.strip('.,!?;:"()[]{}').lower() for w in text.split()]
            
        window_tokens = [tokenize(w['text']) for w in all_windows]
        lengths = [len(t) for t in window_tokens]
        avgdl = sum(lengths) / N if N > 0 else 1.0
        
        df = {}
        for q in expanded_keywords:
            df[q] = sum(1 for tokens in window_tokens if q in tokens)
            
        import math
        idf = {}
        for q in expanded_keywords:
            nq = df[q]
            idf[q] = math.log((N - nq + 0.5) / (nq + 0.5) + 1.0)
            if idf[q] < 0:
                idf[q] = 1e-5
                
        k1 = 1.5
        b = 0.75
        scored_windows = []
        
        for idx, w in enumerate(all_windows):
            tokens = window_tokens[idx]
            doc_len = lengths[idx]
            bm25_score = 0.0
            matched_terms = []
            
            for q in expanded_keywords:
                fq = tokens.count(q)
                if fq > 0:
                    matched_terms.append(q)
                    numerator = fq * (k1 + 1)
                    denominator = fq + k1 * (1.0 - b + b * (doc_len / avgdl))
                    bm25_score += idf[q] * (numerator / denominator)
                    
            if bm25_score > 0:
                proximity_boost = 0.0
                if len(matched_terms) > 1:
                    term_positions = {}
                    for term in matched_terms:
                        term_positions[term] = [pos for pos, token in enumerate(tokens) if token == term]
                        
                    min_pair_dist = doc_len
                    for i in range(len(matched_terms)):
                        for j in range(i + 1, len(matched_terms)):
                            t1 = matched_terms[i]
                            t2 = matched_terms[j]
                            for p1 in term_positions[t1]:
                                for p2 in term_positions[t2]:
                                    dist = abs(p1 - p2)
                                    if dist < min_pair_dist:
                                        min_pair_dist = dist
                    proximity_boost = 2.0 / (min_pair_dist + 1)
                    
                header_boost = 0.0
                for seg in w['segments']:
                    if self._is_header(seg):
                        seg_lower = seg.lower()
                        seg_words = set(re.findall(r'\b\w+\b', seg_lower))
                        if any(q in seg_words for q in expanded_keywords):
                            header_boost = 2.0
                            break
                            
                total_score = bm25_score + proximity_boost + header_boost
                scored_windows.append({
                    'idx': w['idx'],
                    'text': w['text'],
                    'score': total_score,
                    'source': w['source']
                })
                
        # Deduplicate overlapping windows per document
        by_doc = {}
        for sw in scored_windows:
            doc = sw['source']
            if doc not in by_doc:
                by_doc[doc] = []
            by_doc[doc].append(sw)
            
        deduped_results = []
        window_size = 5
        
        for doc_name, sw_list in by_doc.items():
            sw_list.sort(key=lambda x: x['score'], reverse=True)
            selected_windows = []
            seen_indices = set()
            
            for sw in sw_list:
                win_idx = sw['idx']
                win_range = set(range(win_idx, win_idx + window_size))
                overlap = len(win_range.intersection(seen_indices))
                if overlap <= 2:
                    selected_windows.append(sw)
                    seen_indices.update(win_range)
                if len(selected_windows) >= max_results:
                    break
            deduped_results.extend(selected_windows)
            
        deduped_results.sort(key=lambda x: x['score'], reverse=True)
        return deduped_results

    def _simple_text_search(self, question: str, max_results: int = 5) -> List[str]:
        """Enhanced keyword-based text search fallback using BM25"""
        raw_results = self._simple_text_search_raw(question, max_results)
        contexts = []
        for chunk in raw_results[:max_results]:
            contexts.append(f"From {chunk['source']}:\n{chunk['text']}")
        return contexts
    
    def _split_into_chunks(self, text: str, max_words: int = 500) -> List[str]:
        """Split text into chunks of specified word count"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), max_words):
            chunk = ' '.join(words[i:i + max_words])
            chunks.append(chunk)
        
        return chunks
    
    def _generate_ai_response(self, question: str, context_list: List[str]) -> str:
        """Generate AI response using Ollama HTTP API with system prompt guardrails"""
        
        # Start Ollama service if needed
        if not self._ensure_ollama_service():
            return self._generate_fallback_response(question, context_list)
        
        # Prepare context
        context = "\n\n".join(context_list[:3])  # Use top 3 most relevant contexts
        
        # Strict academic system prompt
        system_prompt = (
            "You are StudyMate AI, a strict, focused academic study assistant. "
            "Your sole purpose is to help the user study their uploaded materials. "
            "You must ONLY answer the user's questions using the provided context from their study materials. "
            "If the question is unrelated to the context, or if the context does not contain the answer, you must refuse to answer. "
            "In your refusal, you must state exactly: 'I couldn't find information about this in your study materials. "
            "Please use the `/web` command to search online or upload relevant documents.' "
            "Do not attempt to answer using your general knowledge. Do not apologize, and do not explain why. "
            "Provide detailed, comprehensive, educational, and well-structured answers using the provided context, formatting your output in markdown."
        )
        
        # User prompt
        user_prompt = f"Context from study materials:\n{context}\n\nQuestion: {question}\n\nAnswer:"
        
        try:
            # Query Ollama HTTP API
            response = self._query_ollama(user_prompt, system_prompt=system_prompt)
            
            if response:
                # If LLM returned the exact refusal phrase, we don't append sources
                refusal_phrase = "I couldn't find information about this in your study materials"
                if refusal_phrase.lower() in response.lower():
                    return response
                    
                # Add source attribution
                response += "\n\n📚 **Sources from your study materials:**\n"
                seen_sources = set()
                source_count = 1
                for ctx in context_list[:3]:
                    # Extract source filename from context
                    if "From " in ctx and ":" in ctx:
                        source = ctx.split("From ")[1].split(":")[0]
                        if source not in seen_sources:
                            response += f"{source_count}. {source}\n"
                            seen_sources.add(source)
                            source_count += 1
                
                return response
            else:
                return self._generate_fallback_response(question, context_list)
                
        except Exception as e:
            print(f"[AI Engine] Error generating response: {e}")
            return self._generate_fallback_response(question, context_list)
    
    def _generate_fallback_response(self, question: str, context_list: List[str]) -> str:
        """Generate an intelligent response when AI is not available"""
        if not context_list:
            # Try broader search if no specific matches
            all_text = ""
            doc_sources = []
            for doc in self.knowledge_base:
                all_text += doc.get('text', '') + " "
                doc_sources.append(doc.get('filename', 'Unknown'))
            
            # Look for any word from the question in the documents
            question_words = [word.lower() for word in question.split() if len(word) > 3]
            found_sentences = []
            found_sources = []
            
            for sentence in all_text.split('.'):
                sentence = sentence.strip()
                if len(sentence) > 20:  # Skip very short sentences
                    sentence_lower = sentence.lower()
                    for word in question_words:
                        if word in sentence_lower:
                            found_sentences.append(sentence)
                            # Try to find which document this came from
                            for doc in self.knowledge_base:
                                if word in doc.get('text', '').lower():
                                    found_sources.append(doc.get('filename', 'Unknown'))
                                    break
                            break
            
            if found_sentences:
                response = f"🔍 **Search Results for: \"{question}\"**\n\n"
                for i, sentence in enumerate(found_sentences[:5], 1):
                    source = found_sources[i-1] if i-1 < len(found_sources) else "Document"
                    response += f"**{i}.** {sentence.strip()}.\n"
                    response += f"   *Source: {source}*\n\n"
                
                response += "💡 **Tips for better results:**\n"
                response += "• Ask more specific questions\n"
                response += "• Use key terms from your documents\n"
                response += "• Try asking about definitions or explanations\n"
                response += "• Ask 'What is...' or 'How does...' questions"
                return response
            else:
                # Provide helpful suggestions based on document content
                suggestions = self._generate_question_suggestions()
                return f"🤔 **I couldn't find specific information about \"{question}\" in your documents.**\n\n**Here are some topics I found in your materials that you could ask about:**\n\n{suggestions}\n\n**Try asking questions like:**\n• What is [topic]?\n• How does [concept] work?\n• Explain [term] from the document\n• What are the main points about [subject]?"
        
        response = f"📚 **Answer based on your study materials:**\n\n"
        
        for i, context in enumerate(context_list[:3], 1):
            response += f"**{i}.** {context}\n\n"
        
        response += "💡 **Note:** For more detailed AI analysis, you can install Ollama for enhanced responses."
        
        return response
    
    def _generate_question_suggestions(self) -> str:
        """Generate question suggestions based on document content"""
        if not self.knowledge_base:
            return "No documents available for suggestions."
        
        # Extract potential topics from documents
        all_text = ""
        for doc in self.knowledge_base:
            all_text += doc.get('text', '') + " "
        
        # Find common terms (simple keyword extraction)
        words = all_text.lower().split()
        word_freq = {}
        for word in words:
            if len(word) > 4 and word.isalpha():  # Only meaningful words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get top terms
        top_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
        
        suggestions = ""
        for i, (term, freq) in enumerate(top_terms[:5], 1):
            suggestions += f"• {term.title()} ({freq} mentions)\n"
        
        return suggestions
    
    def _handle_casual_interaction(self, question: str) -> Optional[str]:
        """Handle casual greetings and simple interactions"""
        question_lower = question.lower().strip()
        
        # Check for meta-conversational questions referencing context/history/meaning of pronouns
        meta_indicators = [
            "what does 'it' mean", "what does it mean", "do you know what 'it' means", "do you know what it means",
            "what is 'it'", "what is it", "what does 'it' refer to", "what does it refer to",
            "what are you referring to", "what did you mean", "what do you mean", "what did you say",
            "what did we talk about", "what were we talking about", "what are we talking about",
            "do you remember", "what was my last question", "what did i ask", "what did i just ask",
            "what did you just say"
        ]
        
        clean_q = question_lower.strip('?."\' ')
        is_meta = clean_q in meta_indicators or any(clean_q == ind.strip('?."\' ') for ind in meta_indicators)
        
        if not is_meta:
            loose_indicators = [
                "what 'it' means", "what 'it' refers to", "what it refers to", "what it means right now",
                "what 'it' means right now", "what did you mean by that", "what do you mean by that",
                "what did you mean by 'it'", "what do you mean by 'it'", "what you meant by",
                "what you are referring to", "what we are talking about", "what we were talking about",
                "what does it mean right now", "what 'it' means right now"
            ]
            is_meta = any(indicator in clean_q for indicator in loose_indicators)
            
        if is_meta:
            if not self.conversation_history:
                return "🤖 I don't have any active conversation context right now. We haven't discussed anything yet! Please ask a question about your study materials to begin."
            
            last_exchange = self.conversation_history[-1]
            last_q = last_exchange['question']
            last_ans = last_exchange['response']
            
            # Strip source section from answer if present to keep preview clean
            ans_clean = last_ans.split("\n\n📚 **Sources")[0].split("\n\n🌐 **Sources")[0]
            ans_preview = ans_clean[:200] + "..." if len(ans_clean) > 200 else ans_clean
            
            response = f"🤖 **Conversation Context:**\n\n"
            response += f"Right now, we are referring to our previous discussion:\n"
            response += f"• **Your last query:** \"{last_q}\"\n"
            response += f"• **My last answer:** \"{ans_preview}\"\n\n"
            response += "If you ask a follow-up (like \"explain it\" or \"tell me more about it\"), I will use this context to answer. What details would you like to explore?"
            return response
            
        # Identity / Name Check (who are you)
        identity_questions = ['who are you', 'what is your name', 'whats your name', 'tell me about yourself']
        if any(id_q in question_lower for id_q in identity_questions):
            return "🤖 I am StudyMate AI, your dedicated academic study assistant. I can answer questions about your uploaded PDFs, generate study materials (flashcards, quizzes, summaries), and search the web with `/web` when you need information beyond your documents. How can I help you today?"
            
        # Greetings
        greetings = ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening', 'howdy']
        if question_lower in greetings:
            return "👋 Hello! I'm your AI study assistant. I'm here to help you with questions about your uploaded PDFs. What would you like to know about your study materials?"
        
        # How are you / status questions
        status_questions = ['how are you', 'how are you doing', 'what\'s up', 'how\'s it going']
        if any(status_q in question_lower for status_q in status_questions):
            return "🤖 I'm doing great and ready to help with your studies! I can answer questions about your uploaded PDFs, explain concepts, and help you learn. What topic would you like to explore?"
        
        # Thanks
        thanks = ['thanks', 'thank you', 'thx', 'appreciate it']
        if any(thank in question_lower for thank in thanks):
            return "😊 You're welcome! I'm here whenever you need help with your studies. Feel free to ask about any concepts from your PDFs!"
        
        # What can you do / help
        help_questions = ['what can you do', 'what do you do', 'how can you help', 'what are your capabilities']
        if any(help_q in question_lower for help_q in help_questions):
            return """🎓 **I'm your AI Study Assistant! Here's what I can do:**
 
📚 **Answer questions** about your uploaded PDFs
🔍 **Explain concepts** and definitions from your materials
🤔 **Help with analysis** and comparison questions
🌐 **Search the web** with the `/web` command
💡 **Provide study tips** and learning guidance
 
**🌟 Special Commands:**
• `/web [question]` - Search online for information
 
**Try asking me:**
• "What is [concept] from my PDFs?"
• "Explain [topic] in simple terms"
• "Compare [concept A] and [concept B]"
• `/web What is quantum computing?`
• `/web Latest developments in AI`
 
What would you like to learn about today?"""
        
        # Goodbye
        goodbyes = ['bye', 'goodbye', 'see you', 'farewell', 'later']
        if any(goodbye in question_lower for goodbye in goodbyes):
            return "👋 Goodbye! Good luck with your studies! Come back anytime you need help with your PDFs."
        
        return None
    
    def _is_explicit_web_search_request(self, question: str) -> bool:
        """Check if user explicitly requests web search"""
        question_lower = question.lower().strip()
        
        # Explicit web search requests
        web_search_phrases = [
            'search online', 'search the web', 'search internet', 'search google',
            'look online', 'look up online', 'find online', 'search for',
            'can you search', 'please search', 'search online for',
            'google it', 'look it up', 'search the internet',
            'web search', 'online search', 'internet search'
        ]
        
        return any(phrase in question_lower for phrase in web_search_phrases)
    
    def _clean_search_query(self, query: str) -> str:
        """Clean and optimize search query for better results"""
        # Remove explicit search request phrases
        query_lower = query.lower()
        search_phrases_to_remove = [
            'search online for', 'search the web for', 'search internet for',
            'look online for', 'look up online for', 'find online for',
            'can you search for', 'please search for', 'search for',
            'google it for', 'look it up for', 'search the internet for'
        ]
        
        cleaned_query = query
        for phrase in search_phrases_to_remove:
            if phrase in query_lower:
                cleaned_query = cleaned_query.lower().replace(phrase, '').strip()
                break
        
        # Remove common filler words that don't help search
        filler_words = ['about', 'regarding', 'concerning', 'on', 'the', 'a', 'an']
        words = cleaned_query.split()
        cleaned_words = [word for word in words if word.lower() not in filler_words]
        
        return ' '.join(cleaned_words) if cleaned_words else query
    
    def _enhance_web_query_with_context(self, query: str) -> str:
        """Enhance web search query with conversation context for better results"""
        # Check if this looks like a follow-up question
        if not self._detect_follow_up_question(query):
            return query
        
        # Get recent conversation context to understand what "it", "they", etc. refer to
        if not self.conversation_history:
            return query
            
        # Try to use Ollama query condensation first for intelligent query rewriting
        if self._is_ollama_running() and self.check_model_exists("llama3.2:3b"):
            try:
                condensed = self._condense_query(query)
                if condensed and condensed.strip() != query:
                    return condensed
            except Exception as e:
                print(f"[AI Engine] Failed to condense web query using Ollama: {e}")
        
        # Look at the most recent question/answer for context clues
        recent_exchange = self.conversation_history[-1]
        recent_question = recent_exchange['question'].lower()
        recent_response = recent_exchange['response'].lower()
        
        # Extract key topics from recent conversation
        context_keywords = []
        
        # Common business/technical terms that provide good search context
        topic_indicators = {
            'bpm': ['business process management', 'process management', 'workflow'],
            'ai': ['artificial intelligence', 'machine learning', 'AI'],
            'encryption': ['encryption', 'security', 'cryptography'],
            'https': ['HTTPS', 'SSL', 'TLS', 'web security'],
            'database': ['database', 'SQL', 'data management'],
            'cloud': ['cloud computing', 'AWS', 'Azure', 'cloud'],
            'api': ['API', 'REST', 'web services'],
            'blockchain': ['blockchain', 'cryptocurrency', 'bitcoin'],
            'iot': ['Internet of Things', 'IoT', 'smart devices'],
        }
        
        # Check recent conversation for topic keywords using word boundaries
        conversation_text = f"{recent_question} {recent_response}"
        for topic, keywords in topic_indicators.items():
            matched = False
            for keyword in keywords:
                # Use regex with word boundaries to avoid matching substrings (e.g. "AI" in "tailored" or "assistant")
                if re.search(r'\b' + re.escape(keyword.lower()) + r'\b', conversation_text):
                    matched = True
                    break
            if matched:
                context_keywords.extend(keywords[:2])  # Add top 2 keywords
                break
        
        # If we found context keywords, enhance the query
        if context_keywords:
            # For follow-up questions, prepend the most relevant context
            primary_context = context_keywords[0]
            enhanced_query = f"{primary_context} {query}"
            print(f"[AI Engine] Added context '{primary_context}' to query: '{query}'")
            return enhanced_query
        
        # Fallback: try to extract nouns from recent question
        import re
        recent_words = re.findall(r'\b[a-zA-Z]{4,}\b', recent_question)
        meaningful_words = [word for word in recent_words if word not in 
                           ['what', 'when', 'where', 'why', 'how', 'this', 'that', 'they', 'them',
                            'about', 'with', 'from', 'used', 'does', 'have', 'been', 'will']]
        
        if meaningful_words:
            context_word = meaningful_words[0]  # Use the first meaningful word
            enhanced_query = f"{context_word} {query}"
            print(f"[AI Engine] Added fallback context '{context_word}' to query: '{query}'")
            return enhanced_query
        
        return query
    
    def _is_substantial_question(self, question: str) -> bool:
        """Determine if a question is substantial enough to warrant web search"""
        question_lower = question.lower().strip()
        
        # Skip web search for very short questions
        if len(question.split()) < 3:
            return False
        
        # Skip web search for casual interactions
        casual_words = ['hi', 'hello', 'hey', 'thanks', 'bye', 'how are you', 'what\'s up']
        if any(word in question_lower for word in casual_words):
            return False
        
        # Skip web search for questions that are too vague
        vague_questions = ['what', 'why', 'how', 'when', 'where', 'who']
        if question_lower in vague_questions:
            return False
        
        # Skip web search for questions that are clearly about study materials
        # Only do web search for substantial, specific questions
        return len(question.split()) >= 4 and any(word in question_lower for word in ['what is', 'how does', 'explain', 'define', 'compare', 'analyze'])
    
    def _web_search(self, query: str, max_results: int = 3) -> List[Dict]:
        """Search the web for information related to the query using DuckDuckGo HTML or Lite fallback"""
        try:
            search_query = self._clean_search_query(query)
            print(f"[AI Engine] Searching web for: '{search_query}'")
            
            # Attempt 1: html.duckduckgo.com
            search_url = "https://html.duckduckgo.com/html/"
            params = {'q': search_query, 'kl': 'us-en'}
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36'
            }
            
            results = []
            try:
                response = requests.get(search_url, params=params, headers=headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    for result in soup.find_all('div', class_='result')[:max_results]:
                        try:
                            title_elem = result.find('a', class_='result__a')
                            snippet_elem = result.find('a', class_='result__snippet')
                            if title_elem and snippet_elem:
                                title = title_elem.get_text(strip=True)
                                snippet = snippet_elem.get_text(strip=True)
                                url = title_elem.get('href', '')
                                if title and snippet:
                                    results.append({
                                        'title': title,
                                        'snippet': snippet,
                                        'url': url
                                    })
                        except Exception as e:
                            print(f"[AI Engine] Error parsing html result: {e}")
            except Exception as e:
                print(f"[AI Engine] html.duckduckgo.com search failed: {e}")

            # Attempt 2: fallback to lite.duckduckgo.com using POST
            if not results:
                print("[AI Engine] No results from html.duckduckgo.com. Trying lite.duckduckgo.com fallback...")
                lite_url = "https://lite.duckduckgo.com/lite/"
                data = {'q': search_query}
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36',
                    'Referer': 'https://lite.duckduckgo.com/',
                    'Content-Type': 'application/x-www-form-urlencoded'
                }
                response = requests.post(lite_url, data=data, headers=headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    links = soup.find_all('a', class_='result-link')
                    snippets = soup.find_all('td', class_='result-snippet')
                    
                    for i in range(min(max_results, len(links))):
                        try:
                            title = links[i].get_text(strip=True)
                            url = links[i].get('href', '')
                            # Handle relative URLs or DuckDuckGo redirect URLs
                            if url.startswith('//'):
                                url = 'https:' + url
                            elif url.startswith('/'):
                                url = 'https://lite.duckduckgo.com' + url
                            
                            # Clean uddg query parameter if present
                            if 'uddg=' in url:
                                parsed_url = urllib.parse.urlparse(url)
                                query_params = urllib.parse.parse_qs(parsed_url.query)
                                if 'uddg' in query_params:
                                    url = query_params['uddg'][0]
                            
                            snippet = ""
                            if i < len(snippets):
                                snippet = snippets[i].get_text(strip=True)
                            
                            if title and snippet:
                                results.append({
                                    'title': title,
                                    'snippet': snippet,
                                    'url': url
                                })
                        except Exception as e:
                            print(f"[AI Engine] Error parsing lite fallback result: {e}")
                            
            print(f"[AI Engine] Web search completed with {len(results)} results")
            return results
        except Exception as e:
            print(f"[AI Engine] Web search failed completely: {e}")
            return []
    
    def _generate_web_ai_response(self, question: str, web_results: List[Dict], include_context: bool = False) -> str:
        """Generate AI response using web search results with HTTP API"""
        # Start Ollama service if needed
        if not self._ensure_ollama_service():
            return self._generate_web_fallback_response(question, web_results)
        
        # Prepare context from web results
        web_context = ""
        for i, result in enumerate(web_results, 1):
            web_context += f"Source {i}: {result['title']}\n"
            web_context += f"Content: {result['snippet']}\n"
            web_context += f"URL: {result['url']}\n\n"
            
        system_prompt = (
            "You are StudyMate AI, an intelligent study assistant. "
            "Answer the user's question in a detailed, comprehensive, and well-structured manner using the provided web search results. "
            "Be informative, academic, and cite the sources. "
            "If the search results do not contain the answer, explain that you couldn't find it online. "
            "Do not make up facts or use general knowledge not supported by the web search results."
        )
        
        user_prompt = f"Web Search Results:\n{web_context}\n\nQuestion: {question}\n\nAnswer:"
        
        try:
            # Query Ollama HTTP API
            response = self._query_ollama(user_prompt, system_prompt=system_prompt)
            
            if response:
                # Add source attribution
                response += "\n\n🌐 **Sources:**\n"
                for i, result in enumerate(web_results, 1):
                    response += f"{i}. [{result['title']}]({result['url']})\n"
                
                return response
            else:
                return self._generate_web_fallback_response(question, web_results)
                
        except Exception as e:
            print(f"[AI Engine] Error generating web AI response: {e}")
            return self._generate_web_fallback_response(question, web_results)
    
    def _generate_web_fallback_response(self, question: str, web_results: List[Dict]) -> str:
        """Generate fallback response when AI is not available"""
        if not web_results:
            return f"🤔 I couldn't find information about \"{question}\" in your documents or online."
        
        response = f"🌐 **Web Search Results for: \"{question}\"**\n\n"
        
        for i, result in enumerate(web_results, 1):
            response += f"**{i}. {result['title']}**\n"
            response += f"{result['snippet']}\n"
            response += f"*Source: {result['url']}*\n\n"
        
        response += "💡 **Note:** These results are from web search. For more detailed analysis, you can install Ollama for enhanced AI responses."
        
        return response
    
    def _ensure_ollama_service(self) -> bool:
        """Ensure Ollama service is running"""
        if self._is_ollama_running():
            return True
        
        print("[AI Engine] Starting Ollama service...")
        return self._start_ollama_service()
    
    def _is_ollama_running(self) -> bool:
        """Check if Ollama service is running using HTTP first, then tasklist"""
        try:
            response = requests.get("http://localhost:11434", timeout=2)
            if response.status_code == 200 or "Ollama is running" in response.text:
                return True
        except Exception:
            pass
            
        try:
            result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ollama.exe'], 
                                  capture_output=True, text=True, timeout=10)
            return 'ollama.exe' in result.stdout
        except Exception:
            return False
    
    def check_model_exists(self, model: str = "llama3.2:3b") -> bool:
        """Check if the specified model is installed in Ollama via the API"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                models = data.get("models", [])
                target_base = model.split(":")[0] if ":" in model else model
                for m in models:
                    name = m.get("name", "")
                    if name == model or name == f"{model}:latest" or name.startswith(model) or name.startswith(target_base):
                        return True
            return False
        except Exception as e:
            print(f"[AI Engine] Error checking model exists: {e}")
            return False

    def _start_ollama_service(self) -> bool:
        """Start Ollama service in background"""
        try:
            subprocess.Popen(['ollama', 'serve'], 
                           creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            
            # Wait for service to be ready
            for i in range(20):  # Wait up to 20 seconds
                time.sleep(1)
                if self._is_ollama_running():
                    print(f"[AI Engine] Ollama service started after {i+1} seconds")
                    self.ollama_service_active = True
                    return True
            
            print("[AI Engine] Timeout waiting for Ollama to start")
            return False
            
        except Exception as e:
            print(f"[AI Engine] Error starting Ollama: {e}")
            return False
    
    def _query_ollama(self, prompt: str, model: str = "llama3.2:3b", system_prompt: Optional[str] = None) -> Optional[str]:
        """Query Ollama model with the given prompt via HTTP API"""
        if not self._ensure_ollama_service():
            print("[AI Engine] Ollama service not running/available.")
            return None
        
        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False
            }
            if system_prompt:
                payload["system"] = system_prompt
                
            headers = {"Content-Type": "application/json"}
            
            response = requests.post(
                "http://localhost:11434/api/generate",
                json=payload,
                headers=headers,
                timeout=90
            )
            
            if response.status_code == 200:
                data = response.json()
                res_text = data.get("response", "").strip()
                if res_text:
                    return res_text
            else:
                print(f"[AI Engine] Ollama HTTP error: {response.status_code} - {response.text}")
                
        except requests.exceptions.Timeout:
            print("[AI Engine] Ollama HTTP query timed out")
        except Exception as e:
            print(f"[AI Engine] Error querying Ollama HTTP API: {e}")
            
        return None
    
    def stop_ollama_service(self):
        """Stop Ollama service to free RAM"""
        if self.ollama_service_active:
            try:
                subprocess.run(['taskkill', '/f', '/im', 'ollama.exe'], 
                              capture_output=True, timeout=10)
                self.ollama_service_active = False
                print("[AI Engine] Ollama service stopped")
            except Exception as e:
                print(f"[AI Engine] Error stopping Ollama: {e}")
    
    def get_document_stats(self) -> Dict:
        """Get statistics about loaded documents"""
        if not self.knowledge_base:
            return {"total_docs": 0, "total_words": 0, "total_pages": 0}
        
        total_words = sum(doc.get('word_count', 0) for doc in self.knowledge_base)
        total_pages = sum(doc.get('pages', 0) for doc in self.knowledge_base)
        
        return {
            "total_docs": len(self.knowledge_base),
            "total_words": total_words,
            "total_pages": total_pages,
            "documents": [{"filename": doc['filename'], "pages": doc.get('pages', 0)} 
                         for doc in self.knowledge_base]
        }
    
    def analyze_question_difficulty(self, question: str) -> Dict:
        """Analyze the complexity of a question"""
        # Simple heuristics for question difficulty
        complexity_indicators = {
            'compare': ['compare', 'contrast', 'difference', 'similar', 'versus'],
            'analyze': ['analyze', 'examine', 'evaluate', 'assess', 'critique'],
            'synthesize': ['synthesize', 'combine', 'integrate', 'relate', 'connect'],
            'apply': ['apply', 'implement', 'use', 'demonstrate', 'solve'],
            'factual': ['what', 'when', 'where', 'who', 'define', 'list']
        }
        
        question_lower = question.lower()
        detected_types = []
        
        for category, keywords in complexity_indicators.items():
            if any(keyword in question_lower for keyword in keywords):
                detected_types.append(category)
        
        # Estimate difficulty
        if 'synthesize' in detected_types or 'analyze' in detected_types:
            difficulty = 'High'
        elif 'compare' in detected_types or 'apply' in detected_types:
            difficulty = 'Medium'
        else:
            difficulty = 'Low'
        
        return {
            'difficulty': difficulty,
            'question_types': detected_types,
            'word_count': len(question.split()),
            'estimated_response_time': 'Fast' if difficulty == 'Low' else 'Medium' if difficulty == 'Medium' else 'Slow'
        }

def test_ai_engine():
    """Test the AI engine functionality"""
    engine = AIEngine()
    
    print("AI Engine Test")
    print("==============")
    
    # Test document addition
    sample_doc = {
        'filename': 'test.pdf',
        'text': 'This is a test document about artificial intelligence and machine learning.',
        'pages': 1,
        'word_count': 12
    }
    
    engine.add_document(sample_doc)
    print(f"Added document: {sample_doc['filename']}")
    
    # Test question answering
    question = "What is this document about?"
    answer = engine.answer_question(question)
    print(f"Q: {question}")
    print(f"A: {answer}")
    
    # Test stats
    stats = engine.get_document_stats()
    print(f"Document stats: {stats}")

if __name__ == "__main__":
    test_ai_engine()
