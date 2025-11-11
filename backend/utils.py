"""Utility functions for the Student Feedback System"""

from db_manager import get_user_by_email, get_faculties, get_faculty_feedbacks, get_student_feedbacks, get_replies_for_feedback
from datetime import datetime
import re

ABUSIVE_KEYWORDS = [
    'stupid', 'idiot', 'dumb', 'fool', 'hate you', 'worst teacher', 'should quit',
    'useless teacher', 'pathetic', 'fuck', 'fucking', 'shit', 'bitch', 'bastard',
    'asshole', 'dumbass', 'jerk', 'moron', 'retard', 'loser', 'crap', 'trash',
    'kill yourself', 'sucks', 'damn', 'bloody', 'psycho', 'lazy', 'worthless',
    'garbage', 'terrible teacher'
]

_ABUSIVE_PHRASES = [word for word in ABUSIVE_KEYWORDS if ' ' in word]
_ABUSIVE_SINGLE_WORDS = [word for word in ABUSIVE_KEYWORDS if ' ' not in word]

def get_user_id(email, role):
    user = get_user_by_email(email, role)
    if user:
        return user['id']
    return None

# AI and Analytics Utility Functions

def analyze_sentiment(text):
    """Analyze sentiment of feedback text (positive, neutral, negative)"""
    if not text:
        return 'neutral'
    
    text_lower = text.lower()
    
    # Positive keywords
    positive_words = ['great', 'excellent', 'good', 'amazing', 'wonderful', 'helpful', 
                     'clear', 'understand', 'love', 'best', 'perfect', 'awesome', 
                     'fantastic', 'brilliant', 'outstanding', 'superb', 'impressive']
    
    # Negative keywords
    negative_words = ['bad', 'poor', 'terrible', 'awful', 'worst', 'hate', 'disappointed',
                     'confusing', 'unclear', 'boring', 'waste', 'useless', 'horrible',
                     'frustrated', 'annoying', 'difficult', 'hard']
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    if positive_count > negative_count:
        return 'positive'
    elif negative_count > positive_count:
        return 'negative'
    else:
        return 'neutral'

def detect_abusive_content(text):
    """Detect abusive or inappropriate content in feedback"""
    if not text:
        return False
    
    text_lower = text.lower()
    
    sanitized, flagged = filter_abusive_content(text)
    if flagged:
        return True
    
    # Check for excessive use of negative words even if not abusive
    negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst']
    negative_count = sum(1 for word in negative_words if word in text_lower)
    return negative_count > 3

def filter_abusive_content(text):
    """Mask abusive content with asterisks and return sanitized text with a flag."""
    if not text:
        return text, False

    masked_text = text
    flagged = False

    # Handle multi-word phrases first
    for phrase in _ABUSIVE_PHRASES:
        pattern = re.compile(re.escape(phrase), re.IGNORECASE)

        def replace_phrase(match):
            nonlocal flagged
            flagged = True
            return '*' * len(match.group())

        masked_text = pattern.sub(replace_phrase, masked_text)

    if _ABUSIVE_SINGLE_WORDS:
        pattern = re.compile(r'\b(' + '|'.join(map(re.escape, _ABUSIVE_SINGLE_WORDS)) + r')\b', re.IGNORECASE)

        def replace_word(match):
            nonlocal flagged
            flagged = True
            return '*' * len(match.group())

        masked_text = pattern.sub(replace_word, masked_text)

    return masked_text, flagged

def generate_ai_summary(feedback_texts):
    """Generate AI summary of all feedback texts"""
    if not feedback_texts:
        return "No feedback available to summarize."
    
    # Combine all feedback
    all_text = ' '.join(feedback_texts)
    
    # Simple summarization (can be enhanced with actual AI/ML models)
    word_count = len(all_text.split())
    
    # Extract common themes
    common_words = {}
    for text in feedback_texts:
        words = re.findall(r'\b\w+\b', text.lower())
        for word in words:
            if len(word) > 4:  # Focus on meaningful words
                common_words[word] = common_words.get(word, 0) + 1
    
    # Get top themes
    top_themes = sorted(common_words.items(), key=lambda x: x[1], reverse=True)[:5]
    themes = [word for word, count in top_themes if count > 1]
    
    # Generate summary
    positive_count = sum(1 for text in feedback_texts if analyze_sentiment(text) == 'positive')
    total_count = len(feedback_texts)
    
    summary = f"Based on {total_count} feedback entries, "
    if positive_count / total_count > 0.6:
        summary += "students generally have a positive experience. "
    elif positive_count / total_count < 0.4:
        summary += "students have expressed concerns that need attention. "
    else:
        summary += "students have mixed experiences. "
    
    if themes:
        summary += f"Common themes include: {', '.join(themes[:3])}. "
    
    summary += "Continue engaging with students and addressing their feedback to improve teaching quality."
    
    return summary

def extract_strengths(feedback_texts):
    """Extract top strengths from feedback"""
    if not feedback_texts:
        return []
    
    # Strength keywords
    strength_keywords = {
        'clarity': ['clear', 'understand', 'explain', 'clarify', 'comprehensive'],
        'interactive teaching': ['interactive', 'engaging', 'participation', 'discussion', 'involve'],
        'knowledge': ['knowledgeable', 'expert', 'well-informed', 'deep understanding'],
        'patience': ['patient', 'helpful', 'supportive', 'understanding'],
        'organization': ['organized', 'structured', 'well-planned', 'systematic']
    }
    
    strength_scores = {}
    for strength, keywords in strength_keywords.items():
        score = 0
        for text in feedback_texts:
            text_lower = text.lower()
            score += sum(1 for keyword in keywords if keyword in text_lower)
        if score > 0:
            strength_scores[strength] = score
    
    # Return top 3 strengths
    sorted_strengths = sorted(strength_scores.items(), key=lambda x: x[1], reverse=True)
    return [strength for strength, score in sorted_strengths[:3]]

def extract_improvements(feedback_texts):
    """Extract improvement suggestions from feedback"""
    if not feedback_texts:
        return []
    
    # Improvement areas
    improvement_keywords = {
        'pace': ['too fast', 'too slow', 'pace', 'speed'],
        'clarity': ['unclear', 'confusing', 'difficult to understand'],
        'engagement': ['boring', 'monotone', 'more interactive', 'engagement'],
        'examples': ['more examples', 'practical examples', 'real-world'],
        'feedback': ['more feedback', 'quicker response', 'response time']
    }
    
    improvement_scores = {}
    for area, keywords in improvement_keywords.items():
        score = 0
        for text in feedback_texts:
            text_lower = text.lower()
            score += sum(1 for keyword in keywords if keyword in text_lower)
        if score > 0:
            improvement_scores[area] = score
    
    # Return top 3 improvements
    sorted_improvements = sorted(improvement_scores.items(), key=lambda x: x[1], reverse=True)
    improvements = []
    for area, score in sorted_improvements[:3]:
        suggestions = {
            'pace': 'Consider adjusting the teaching pace to match student comprehension levels.',
            'clarity': 'Try to explain concepts more clearly with additional examples and visual aids.',
            'engagement': 'Incorporate more interactive activities and discussions to keep students engaged.',
            'examples': 'Add more practical examples and real-world applications to illustrate concepts.',
            'feedback': 'Provide more timely feedback and responses to student queries.'
        }
        improvements.append({
            'area': area.replace('_', ' ').title(),
            'suggestion': suggestions.get(area, f'Consider improving {area}.')
        })
    
    return improvements

# AI Assistant Functions for Doubt Desk

def extract_question_intent(question):
    """Extract the core intent and key concepts from a question"""
    if not question:
        return {'intent': 'general', 'key_concepts': [], 'question_type': 'unknown'}
    
    question_lower = question.lower()
    
    # Extract key concepts (important terms)
    important_words = []
    stop_words = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
                  'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
                  'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those',
                  'what', 'when', 'where', 'why', 'how', 'which', 'who', 'whom',
                  'and', 'or', 'but', 'if', 'then', 'else', 'for', 'with', 'from',
                  'to', 'of', 'in', 'on', 'at', 'by', 'about', 'into', 'through'}
    
    words = re.findall(r'\b\w+\b', question_lower)
    for word in words:
        if len(word) > 3 and word not in stop_words:
            important_words.append(word)
    
    # Determine question type
    question_type = 'general'
    if any(word in question_lower for word in ['how', 'steps', 'process', 'method', 'way']):
        question_type = 'procedural'
    elif any(word in question_lower for word in ['why', 'reason', 'because', 'cause', 'explain']):
        question_type = 'explanatory'
    elif any(word in question_lower for word in ['what', 'define', 'meaning', 'is', 'are']):
        question_type = 'definitional'
    elif any(word in question_lower for word in ['example', 'instance', 'case', 'sample', 'illustrate']):
        question_type = 'example'
    elif any(word in question_lower for word in ['difference', 'compare', 'vs', 'versus', 'between']):
        question_type = 'comparison'
    
    # Determine intent
    intent = 'general'
    if any(word in question_lower for word in ['help', 'stuck', 'confused', 'understand', 'clarify']):
        intent = 'help_needed'
    elif any(word in question_lower for word in ['error', 'wrong', 'not working', 'problem', 'issue']):
        intent = 'troubleshooting'
    elif any(word in question_lower for word in ['learn', 'study', 'practice', 'improve']):
        intent = 'learning'
    
    return {
        'intent': intent,
        'key_concepts': important_words[:5],  # Top 5 concepts
        'question_type': question_type,
        'original_question': question
    }

def search_knowledge_base(question, subject=None, intent_data=None):
    """Search knowledge base for relevant verified answers"""
    from db_manager import load_ai_knowledge_base
    
    kb = load_ai_knowledge_base()
    question_lower = question.lower()
    
    # Search verified answers first
    best_match = None
    best_score = 0
    
    for answer in kb.get('verified_answers', []):
        answer_question = answer.get('question', '').lower()
        answer_subject = answer.get('subject', '').lower()
        
        # Calculate similarity score
        score = 0
        if subject and answer_subject == subject.lower():
            score += 3
        
        # Check for keyword matches
        question_words = set(re.findall(r'\b\w+\b', question_lower))
        answer_words = set(re.findall(r'\b\w+\b', answer_question))
        common_words = question_words.intersection(answer_words)
        if len(common_words) > 0:
            score += len(common_words) * 2
        
        # Check for exact phrase match
        if any(word in answer_question for word in question_lower.split()[:3]):
            score += 5
        
        if score > best_score and score >= 3:  # Minimum threshold
            best_score = score
            best_match = answer
    
    # Search subject-specific knowledge
    subject_kb = None
    if subject:
        subject_lower = subject.lower()
        subject_data = kb.get('subject_knowledge', {}).get(subject_lower, {})
        concepts = subject_data.get('concepts', {})
        
        # Find matching concept with better matching
        best_concept_match = None
        best_concept_score = 0
        
        for concept_name, concept_def in concepts.items():
            score = 0
            concept_lower = concept_name.lower()
            
            # Exact match
            if concept_lower in question_lower:
                score += 10
            # Word match
            elif any(word in question_lower for word in concept_lower.split('_')):
                score += 5
            # Partial word match
            elif any(word in question_lower for word in concept_lower.replace('_', ' ').split()):
                score += 3
            
            if score > best_concept_score:
                best_concept_score = score
                best_concept_match = {
                    'concept': concept_name,
                    'definition': concept_def,
                    'subject': subject_lower
                }
        
        if best_concept_score >= 3:
            subject_kb = best_concept_match
    
    return {
        'verified_answer': best_match,
        'subject_knowledge': subject_kb,
        'confidence_score': best_score
    }

def detect_uncertainty(question, subject=None, knowledge_result=None):
    """Detect if AI should express uncertainty"""
    if not knowledge_result:
        return True
    
    confidence = knowledge_result.get('confidence_score', 0)
    has_verified = knowledge_result.get('verified_answer') is not None
    has_subject_kb = knowledge_result.get('subject_knowledge') is not None
    
    # High uncertainty if:
    # 1. No verified answer found
    # 2. Low confidence score
    # 3. No subject knowledge match
    # 4. Question is very complex or ambiguous
    
    question_lower = question.lower()
    ambiguous_indicators = ['maybe', 'possibly', 'might', 'could', 'perhaps', 'unsure', 'not sure']
    is_ambiguous = any(indicator in question_lower for indicator in ambiguous_indicators)
    
    word_count = len(question.split())
    is_complex = word_count > 40 or (word_count > 25 and not has_verified)
    
    # If we have subject knowledge, we're more confident
    if has_subject_kb:
        # Only uncertain if question is very complex or ambiguous
        if is_complex and is_ambiguous:
            return True
        return False  # We have subject knowledge, so we can answer
    
    # No subject knowledge - check other factors
    if not has_verified and not has_subject_kb:
        return True
    
    if confidence < 5 and not has_subject_kb:
        return True
    
    if is_ambiguous and confidence < 8:
        return True
    
    if is_complex and confidence < 7:
        return True
    
    return False

def generate_ai_response(question, subject=None, context=None):
    """Generate AI-powered response to student doubt/question with enhanced accuracy"""
    if not question:
        return "I'm here to help! Could you please provide more details about your question?"
    
    # Step 1: Extract question intent and context
    intent_data = extract_question_intent(question)
    
    # Step 2: Search knowledge base for verified answers
    knowledge_result = search_knowledge_base(question, subject, intent_data)
    
    # Step 3: Check for uncertainty
    is_uncertain = detect_uncertainty(question, subject, knowledge_result)
    
    if is_uncertain:
        return "I'm not fully sure about this. Please wait for your faculty to respond."
    
    # Step 4: Generate structured response based on knowledge base
    response_parts = []
    question_type = intent_data.get('question_type', 'general')
    
    # Use verified answer if available
    if knowledge_result.get('verified_answer'):
        verified = knowledge_result['verified_answer']
        response_parts.append(verified.get('answer', ''))
        if verified.get('additional_info'):
            response_parts.append(f"\n\nNote: {verified.get('additional_info')}")
        return '\n'.join(response_parts).strip()
    
    # Use subject knowledge if available
    if knowledge_result.get('subject_knowledge'):
        sk = knowledge_result['subject_knowledge']
        concept_def = sk.get('definition', '')
        
        if question_type == 'definitional':
            response_parts.append(concept_def)
        elif question_type == 'procedural':
            response_parts.append(f"To work with {sk.get('concept', 'this concept')}:")
            response_parts.append(f"1. Understand: {concept_def.split('.')[0]}.")
            response_parts.append("2. Apply the concept step by step.")
            response_parts.append("3. Verify your implementation.")
        elif question_type == 'explanatory':
            response_parts.append(f"{concept_def}")
            response_parts.append("This works because it follows established principles in the field.")
        else:
            response_parts.append(concept_def)
        
        return '\n'.join(response_parts).strip()
    
    # Fallback: Generate context-aware response
    question_lower = question.lower()
    detected_subject = subject.lower() if subject else 'general'
    
    # Short, structured responses based on question type
    if question_type == 'procedural':
        response_parts.append("Steps:")
        response_parts.append("1. Identify the problem components")
        response_parts.append("2. Break into smaller tasks")
        response_parts.append("3. Execute systematically")
        response_parts.append("4. Test and verify")
    elif question_type == 'definitional':
        key_concepts = intent_data.get('key_concepts', [])
        if key_concepts:
            response_parts.append(f"{key_concepts[0].title()} refers to a core concept in {detected_subject}.")
        else:
            response_parts.append("This is a fundamental concept that requires understanding basic principles.")
    elif question_type == 'explanatory':
        response_parts.append("This works based on established principles.")
        response_parts.append("Understanding the underlying theory helps in practical application.")
    elif question_type == 'example':
        response_parts.append("Example:")
        response_parts.append("Consider a practical scenario where this concept applies.")
        response_parts.append("This demonstrates real-world usage.")
    else:
        response_parts.append(f"Based on your question about {detected_subject}:")
        response_parts.append("The key is understanding the fundamental concepts first.")
    
    return '\n'.join(response_parts).strip()

def record_ai_feedback(reply_id, is_helpful, faculty_email):
    """Record faculty feedback on AI responses for training"""
    from db_manager import load_ai_knowledge_base, save_ai_knowledge_base, load_doubt_replies
    
    kb = load_ai_knowledge_base()
    replies = load_doubt_replies()
    
    # Find the reply
    reply = None
    doubt = None
    for r in replies:
        if r.get('id') == reply_id and r.get('faculty_email') == faculty_email:
            reply = r
            break
    
    if not reply or not reply.get('is_ai_reply'):
        return False
    
    # Get the original doubt to extract question
    from db_manager import load_doubts
    doubts = load_doubts()
    for d in doubts:
        if d.get('id') == reply.get('doubt_id'):
            doubt = d
            break
    
    if not doubt:
        return False
    
    feedback_entry = {
        'reply_id': reply_id,
        'question': doubt.get('question', ''),
        'subject': doubt.get('subject', 'General Query'),
        'ai_response': reply.get('reply_text', ''),
        'is_helpful': is_helpful,
        'faculty_email': faculty_email,
        'timestamp': datetime.now().isoformat()
    }
    
    if is_helpful:
        kb['feedback_data']['helpful_responses'].append(feedback_entry)
        # Add to verified answers if helpful
        verified_entry = {
            'question': doubt.get('question', ''),
            'answer': reply.get('reply_text', ''),
            'subject': doubt.get('subject', 'General Query'),
            'verified_by': faculty_email,
            'verified_at': datetime.now().isoformat()
        }
        kb['verified_answers'].append(verified_entry)
    else:
        kb['feedback_data']['incorrect_responses'].append(feedback_entry)
    
    save_ai_knowledge_base(kb)
    return True

def analyze_question_context(question):
    """Analyze question to determine context (academic, subject-based, or general)"""
    if not question:
        return {'type': 'general', 'subject': None, 'complexity': 'simple'}
    
    question_lower = question.lower()
    
    # Academic keywords
    academic_keywords = ['assignment', 'homework', 'exam', 'test', 'grade', 'course', 'syllabus', 
                        'lecture', 'class', 'study', 'learn', 'teach', 'concept', 'theory']
    
    # Subject-specific keywords
    subject_keywords = {
        'programming': ['code', 'program', 'function', 'variable', 'algorithm', 'debug', 'compile'],
        'database': ['sql', 'query', 'table', 'database', 'dbms', 'normalization'],
        'mathematics': ['equation', 'formula', 'calculate', 'solve', 'derivative', 'integral'],
        'science': ['experiment', 'hypothesis', 'theory', 'research', 'analysis'],
        'language': ['grammar', 'syntax', 'vocabulary', 'writing', 'essay']
    }
    
    # Determine type
    is_academic = any(keyword in question_lower for keyword in academic_keywords)
    
    detected_subject = None
    for subject, keywords in subject_keywords.items():
        if any(keyword in question_lower for keyword in keywords):
            detected_subject = subject
            break
    
    # Determine complexity
    word_count = len(question.split())
    if word_count > 30:
        complexity = 'complex'
    elif word_count > 15:
        complexity = 'moderate'
    else:
        complexity = 'simple'
    
    return {
        'type': 'academic' if is_academic else ('subject-based' if detected_subject else 'general'),
        'subject': detected_subject,
        'complexity': complexity
    }
