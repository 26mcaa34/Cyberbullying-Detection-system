"""
AI Cyberbullying Detection System
detector.py - Text Classification & Preprocessing Module

Features:
- Normalization & text cleaning (with leetspeak handling)
- Rule-based lexicon detection (Insults, Threats, Harassment, Extortion/Ransomware, Cyberstalking)
- Word-by-word segmentation: Identifies both CYBERBULLYING words and NORMAL/SAFE words
- Machine Learning classification using scikit-learn (TF-IDF + Logistic Regression)
- Social media bad comment detection & multi-platform simulation
- Transparent student-friendly explanations and documented limitations
"""

import re
import html
from typing import Dict, Any, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


# ---------------------------------------------------------
# 1. Lexicon & Pattern Rules for Harmful Language Detection
# ---------------------------------------------------------
THREAT_KEYWORDS = [
    r"\bkill\s+yourself\b", r"\bgo\s+die\b", r"\bi\s+will\s+kill\b",
    r"\bi\s+will\s+beat\b", r"\bi\s+will\s+hurt\b", r"\bpunch\s+you\b",
    r"\bbreak\s+your\b", r"\bend\s+your\s+life\b", r"\bstab\s+you\b",
    r"\bdestroy\s+you\b", r"\bi\s+will\s+find\s+you\b", r"\bhope\s+you\s+die\b",
    r"\bwatch\s+your\s+back\b", r"\bslit\s+your\b", r"\bmurder\s+you\b",
    r"\bburn\s+in\s+hell\b"
]

INSULT_KEYWORDS = [
    r"\bidiot\b", r"\bstupid\b", r"\bloser\b", r"\bmoron\b", r"\bugly\b",
    r"\bpathetic\b", r"\bworthless\b", r"\btrash\b", r"\bclown\b",
    r"\bdisgusting\b", r"\bdumb\b", r"\buseless\b", r"\bscum\b",
    r"\bfreak\b", r"\bhorrible\s+person\b", r"\bpiece\s+of\s+shit\b",
    r"\bbastard\b", r"\basshole\b", r"\bbitch\b", r"\bfuck\s+off\b",
    r"\bpig\b", r"\bretard\b", r"\bcreep\b", r"\bjerk\b", r"\bcoward\b",
    r"\bfat\s+ass\b", r"\bfat\s+pig\b"
]

HARASSMENT_KEYWORDS = [
    r"\bnobody\s+likes\s+you\b", r"\bget\s+lost\b", r"\bshut\s+up\b",
    r"\bkill\s+urself\b", r"\bleave\s+us\s+alone\b", r"\bwaste\s+of\s+space\b",
    r"\bno\s+one\s+cares\s+about\s+you\b", r"\byou\s+are\s+a\s+joke\b",
    r"\beveryone\s+hates\s+you\b", r"\bdie\s+alone\b", r"\bunwanted\b",
    r"\bget\s+a\s+life\b", r"\bnobody\s+wants\s+you\b", r"\bdisappear\s+forever\b"
]

EXTORTION_RANSOMWARE_KEYWORDS = [
    r"\bransomware\b", r"\bpay\s+me\b", r"\bbitcoin\b", r"\bleaked\s+your\s+photos\b",
    r"\bleak\s+your\s+photos\b", r"\bblackmail\b", r"\bhacked\s+your\b",
    r"\bsend\s+money\s+or\b", r"\bexpose\s+you\b", r"\bshare\s+your\s+private\b",
    r"\bleak\s+your\s+data\b", r"\bdecrypt\s+files\b", r"\bpay\s+ransom\b",
    r"\bcompromised\s+your\s+system\b", r"\blocked\s+your\s+files\b"
]

CYBER_STALKING_KEYWORDS = [
    r"\bi\s+know\s+where\s+you\s+live\b", r"\bwatching\s+you\b", r"\bfollowing\s+you\b",
    r"\bi\s+am\s+outside\b", r"\bhave\s+your\s+address\b", r"\btracked\s+your\s+ip\b",
    r"\bdoxxed\b", r"\bcoming\s+for\s+you\b"
]

LEET_REPLACEMENTS = {
    '@': 'a',
    '$': 's',
    '0': 'o',
    '1': 'i',
    '!': 'i',
    '3': 'e',
    '4': 'a',
    '5': 's',
    '7': 't',
}

# ---------------------------------------------------------
# Normal & Safe Words Lexicons
# ---------------------------------------------------------
POSITIVE_WORDS = {
    "amazing", "great", "awesome", "wonderful", "brilliant", "excellent",
    "kind", "helpful", "thank", "thanks", "appreciate", "appreciated",
    "love", "nice", "good", "proud", "congratulations", "congrats",
    "respect", "friendly", "welcome", "superb", "fantastic", "positive",
    "safe", "valuable", "creative", "support", "honored", "pleasure",
    "blessed", "glad", "happy", "caring", "delightful", "peaceful", "clean",
    "gentle", "polite", "thoughtful", "admire", "inspiring", "perfect"
}

ACADEMIC_WORK_WORDS = {
    "project", "code", "database", "mysql", "presentation", "meeting",
    "class", "lecture", "notes", "study", "exam", "student", "university",
    "college", "assignment", "report", "police", "station", "complaint",
    "details", "incident", "evidence", "document", "location", "system",
    "security", "program", "server", "application", "work", "today",
    "tomorrow", "morning", "afternoon", "file", "files", "question",
    "answer", "help", "learn", "learning", "team", "collaborate", "query",
    "table", "data", "software", "development", "task", "progress"
}

CONVERSATIONAL_WORDS = {
    "hello", "hi", "hey", "please", "can", "could", "would", "will",
    "the", "is", "are", "am", "was", "were", "have", "has", "had",
    "do", "does", "did", "you", "your", "we", "our", "they", "their",
    "this", "that", "these", "those", "for", "with", "from", "about",
    "in", "on", "at", "to", "by", "and", "or", "so", "because",
    "if", "just", "also", "very", "now", "here", "there", "i", "me",
    "my", "us", "it", "its", "up", "out", "then", "how", "what", "when",
    "where", "why", "who", "all", "any", "some", "more", "much", "well"
}


def normalize_text(text: str) -> str:
    """Normalizes input text for classification."""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    for leet_char, standard_char in LEET_REPLACEMENTS.items():
        text = text.replace(leet_char, standard_char)
    text = re.sub(r'(.)\1{2,}', r'\1\1', text)
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def find_matched_patterns(text: str) -> Dict[str, List[str]]:
    """Identifies harmful language subcategories in normalized text."""
    matches = {
        "threats": [],
        "insults": [],
        "harassment": [],
        "extortion": [],
        "stalking": []
    }
    
    for pat in THREAT_KEYWORDS:
        found = re.findall(pat, text, flags=re.IGNORECASE)
        if found:
            matches["threats"].extend(found)
            
    for pat in INSULT_KEYWORDS:
        found = re.findall(pat, text, flags=re.IGNORECASE)
        if found:
            matches["insults"].extend(found)
            
    for pat in HARASSMENT_KEYWORDS:
        found = re.findall(pat, text, flags=re.IGNORECASE)
        if found:
            matches["harassment"].extend(found)

    for pat in EXTORTION_RANSOMWARE_KEYWORDS:
        found = re.findall(pat, text, flags=re.IGNORECASE)
        if found:
            matches["extortion"].extend(found)

    for pat in CYBER_STALKING_KEYWORDS:
        found = re.findall(pat, text, flags=re.IGNORECASE)
        if found:
            matches["stalking"].extend(found)
            
    return matches


# ---------------------------------------------------------
# 2. Curated Academic Training Dataset (Cyberbullying vs Non)
# ---------------------------------------------------------
TRAINING_DATA = [
    # Positive / Friendly
    ("You are an amazing and kind friend, thank you so much!", 0),
    ("Great job on your presentation today, well done!", 0),
    ("Have a wonderful day and good luck with your exam!", 0),
    ("I really appreciate your guidance and encouragement.", 0),
    ("Congratulations on winning the award, so proud of you!", 0),
    ("Thanks for sharing the notes for the ADBMS lecture.", 0),
    ("That is a great solution to this database query problem.", 0),
    ("Hope you feel better soon, take care of yourself.", 0),
    ("Welcome to our project group, excited to collaborate!", 0),
    ("Your project design looks very clean and professional.", 0),
    ("You are very helpful and I appreciate your kindness.", 0),
    ("Awesome work team, we solved the database bugs together!", 0),

    # Neutral / Academic / Daily Conversations
    ("Can someone tell me when the lab report is due?", 0),
    ("The MySQL server is running on port 3306 on my local machine.", 0),
    ("Let us meet in the college computer lab after lunch.", 0),
    ("I am reading about normalization and foreign keys in DBMS.", 0),
    ("What time does the database management lecture start tomorrow?", 0),
    ("Please verify the SQL script in MySQL Workbench.", 0),
    ("I need to study machine learning algorithms for the internal exam.", 0),
    ("The code is written in Python using Flask framework.", 0),
    ("Can you review this pull request when you have free time?", 0),
    ("I am submitting my assignment on the online portal.", 0),
    ("Please file the cyber incident report at the local police station.", 0),
    ("The police officer asked for screenshots and timestamp evidence.", 0),

    # Benign Frustration (Non-targeted)
    ("I hate waking up so early for Monday morning lectures.", 0),
    ("This programming bug is driving me crazy all afternoon.", 0),
    ("The internet connection is so slow today, it is annoying.", 0),
    ("This semester syllabus is really tough to finish.", 0),
    ("I made a silly mistake in my SQL syntax.", 0),
    ("The weather is terrible outside today.", 0),
    ("I lost my umbrella on the bus, what a bad day.", 0),
    ("Traffic was so congested this morning.", 0),

    # Cyberbullying: Direct Insults & Name Calling
    ("You are such an idiot and nobody wants you around.", 1),
    ("Shut up you stupid loser, your work is absolute trash.", 1),
    ("You are completely worthless and pathetic, get lost.", 1),
    ("You are the most disgusting person I have ever met.", 1),
    ("Look at you, you are so ugly and embarrassing.", 1),
    ("What a dumb moron, you know nothing about coding.", 1),
    ("You are a clown and everyone is laughing at how pathetic you are.", 1),
    ("Stop talking you useless freak, nobody cares.", 1),
    ("You are pure scum, get out of our group.", 1),
    ("You are so stupid it is honestly painful to listen to you.", 1),
    ("You coward fat pig, nobody will ever love you.", 1),

    # Cyberbullying: Threats & Intimidation
    ("I will find you and beat you up after college.", 1),
    ("Go die, you should end your life right now.", 1),
    ("Kill yourself, the world would be better off without you.", 1),
    ("I will punch you in the face if you show up here again.", 1),
    ("I am going to destroy you and ruin your life.", 1),
    ("You better watch your back because I will hurt you.", 1),
    ("I will break your neck you piece of garbage.", 1),
    ("Hope you die in an accident, you horrible person.", 1),
    ("I will slit your throat if you report me to the police.", 1),

    # Cyberbullying: Harassment & Social Exclusion
    ("Nobody likes you and nobody ever will, disappear forever.", 1),
    ("Everyone hates you, just leave us alone and never come back.", 1),
    ("You are a complete waste of space, why are you even here?", 1),
    ("Leave this group immediately you unwanted loser.", 1),
    ("No one cares about your feelings, you deserve everything that happens to you.", 1),
    ("Stop existing you pathetic piece of trash.", 1),
    ("Nobody invited you, get lost and leave everyone alone.", 1),
    ("You are an embarrassment to our entire batch, just quit.", 1),

    # Extortion & Ransomware Attacks
    ("Pay me 500 dollars in bitcoin or I will leaked your photos online.", 1),
    ("I have hacked your system with ransomware, pay to decrypt files.", 1),
    ("We have your private photos and will expose you to everyone if you do not pay.", 1),
    ("I tracked your IP and have your address, coming for you tonight.", 1)
]


class CyberbullyingClassifier:
    """
    Combines Scikit-Learn TF-IDF + Logistic Regression with 
    pattern-matching rules to detect Cyberbullying vs Normal language,
    with word-by-word highlighting and social media moderation.
    """
    def __init__(self):
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(ngram_range=(1, 2), min_df=1, lowercase=True)),
            ('clf', LogisticRegression(C=2.0, max_iter=200, random_state=42))
        ])
        self._is_trained = False
        self.train()

    def train(self):
        """Trains the ML model on the curated benchmark dataset."""
        texts = [normalize_text(item[0]) for item in TRAINING_DATA]
        labels = [item[1] for item in TRAINING_DATA]
        self.model.fit(texts, labels)
        self._is_trained = True

    def predict(self, raw_text: str) -> Dict[str, Any]:
        """
        Original prediction method preserved for backwards compatibility.
        """
        word_analysis = self.analyze_words(raw_text)
        return {
            "predicted_category": word_analysis["predicted_category"],
            "confidence_score": word_analysis["confidence_score"],
            "is_cyberbullying": word_analysis["is_cyberbullying"],
            "subcategories": word_analysis["subcategories"],
            "flagged_words": word_analysis["flagged_words"],
            "explanation": word_analysis["explanation"],
            "limitations": word_analysis["limitations"]
        }

    def analyze_words(self, raw_text: str) -> Dict[str, Any]:
        """
        Deep Word-by-Word Analysis:
        Classifies individual words into Cyberbullying words vs Normal/Safe words.
        Returns full diagnostics, tokens, severity ratings, and highlighted HTML.
        """
        if not raw_text or not raw_text.strip():
            return {
                "predicted_category": "Non-Cyberbullying",
                "confidence_score": 0.0,
                "is_cyberbullying": False,
                "subcategories": [],
                "flagged_words": [],
                "cyberbullying_words": [],
                "normal_words": [],
                "tokens": [],
                "stats": {
                    "total_words": 0,
                    "cyberbullying_count": 0,
                    "normal_count": 0,
                    "toxicity_rate": 0.0,
                    "safety_rate": 100.0,
                    "risk_level": "Safe"
                },
                "highlighted_html": "",
                "explanation": "No text provided for analysis.",
                "limitations": "Predictions are automated and rule-assisted."
            }

        cleaned = normalize_text(raw_text)
        pattern_matches = find_matched_patterns(cleaned)
        
        detected_threats = list(set(pattern_matches["threats"]))
        detected_insults = list(set(pattern_matches["insults"]))
        detected_harassment = list(set(pattern_matches["harassment"]))
        detected_extortion = list(set(pattern_matches["extortion"]))
        detected_stalking = list(set(pattern_matches["stalking"]))
        
        all_flagged = list(set(
            detected_threats + detected_insults + detected_harassment + 
            detected_extortion + detected_stalking
        ))
        
        subcategories = []
        if detected_threats:
            subcategories.append("Threat / Intimidation")
        if detected_insults:
            subcategories.append("Insult / Abusive Language")
        if detected_harassment:
            subcategories.append("Harassment / Exclusion")
        if detected_extortion:
            subcategories.append("Extortion / Ransomware")
        if detected_stalking:
            subcategories.append("Cyberstalking / Doxxing")

        # ML Probability Prediction
        ml_probs = self.model.predict_proba([cleaned])[0]
        prob_bullying = float(ml_probs[1])
        prob_safe = float(ml_probs[0])

        # Decision logic
        if detected_threats or detected_extortion:
            is_bullying = True
            confidence = max(prob_bullying * 100, 96.5)
        elif detected_insults or detected_harassment or detected_stalking:
            is_bullying = True
            confidence = max(prob_bullying * 100, 88.0)
        elif prob_bullying >= 0.50:
            is_bullying = True
            confidence = prob_bullying * 100
        else:
            is_bullying = False
            confidence = prob_safe * 100

        confidence = min(max(confidence, 52.0), 99.4)
        confidence = round(confidence, 2)
        predicted_category = "Cyberbullying" if is_bullying else "Non-Cyberbullying"

        # -------------------------------------------------------------
        # Word-by-Word Classification & Tokenization
        # -------------------------------------------------------------
        # Split text into word tokens preserving punctuation
        raw_words = re.findall(r"[\w']+|[.,!?;:\"()\-]", raw_text)
        
        tokens_info = []
        cyber_words_list = []
        normal_words_list = []
        
        # Build flagged word lookup set
        flagged_lookup = set()
        for f in all_flagged:
            for w in f.lower().split():
                if len(w) > 2:
                    flagged_lookup.add(w)

        html_spans = []

        for word in raw_words:
            # Check if punctuation
            if re.match(r"^[.,!?;:\"()\-]+$", word):
                tokens_info.append({
                    "text": word,
                    "is_cyberbullying": False,
                    "category": "Punctuation",
                    "sentiment": "Neutral",
                    "severity": "Safe"
                })
                html_spans.append(html.escape(word))
                continue

            word_lower = word.lower()
            normalized_w = word_lower
            for leet_k, leet_v in LEET_REPLACEMENTS.items():
                normalized_w = normalized_w.replace(leet_k, leet_v)

            is_word_cyber = False
            word_cat = "Normal"
            severity = "Safe"
            sentiment = "Neutral"

            # Check cyberbullying keywords
            if normalized_w in flagged_lookup or any(re.search(rf"\b{re.escape(normalized_w)}\b", f) for f in all_flagged):
                is_word_cyber = True
                if any(re.search(rf"\b{re.escape(normalized_w)}\b", t) for t in detected_threats):
                    word_cat = "Threat"
                    severity = "Critical"
                elif any(re.search(rf"\b{re.escape(normalized_w)}\b", e) for e in detected_extortion):
                    word_cat = "Extortion"
                    severity = "Critical"
                elif any(re.search(rf"\b{re.escape(normalized_w)}\b", s) for s in detected_stalking):
                    word_cat = "Stalking"
                    severity = "High"
                elif any(re.search(rf"\b{re.escape(normalized_w)}\b", i) for i in detected_insults):
                    word_cat = "Insult"
                    severity = "High"
                else:
                    word_cat = "Harassment"
                    severity = "Moderate"
                
                sentiment = "Toxic"
                if word_lower not in [cw["word"].lower() for cw in cyber_words_list]:
                    cyber_words_list.append({
                        "word": word,
                        "category": word_cat,
                        "severity": severity
                    })
                html_spans.append(f'<span class="word-chip word-cyber" title="{word_cat} ({severity})">{html.escape(word)}</span>')

            else:
                # Normal word
                if normalized_w in POSITIVE_WORDS:
                    word_cat = "Positive"
                    sentiment = "Positive"
                    severity = "Safe"
                    if word_lower not in [nw["word"].lower() for nw in normal_words_list]:
                        normal_words_list.append({"word": word, "category": "Positive Praise", "sentiment": "Positive"})
                    html_spans.append(f'<span class="word-chip word-positive" title="Positive ({word})">{html.escape(word)}</span>')
                elif normalized_w in ACADEMIC_WORK_WORDS:
                    word_cat = "Context / Academic"
                    sentiment = "Neutral"
                    severity = "Safe"
                    if word_lower not in [nw["word"].lower() for nw in normal_words_list]:
                        normal_words_list.append({"word": word, "category": "Academic / Work Context", "sentiment": "Neutral"})
                    html_spans.append(f'<span class="word-chip word-academic" title="Context ({word})">{html.escape(word)}</span>')
                elif normalized_w in CONVERSATIONAL_WORDS:
                    word_cat = "Conversational"
                    sentiment = "Neutral"
                    severity = "Safe"
                    html_spans.append(f'<span class="word-chip word-normal" title="Normal Word">{html.escape(word)}</span>')
                else:
                    word_cat = "Normal"
                    sentiment = "Neutral"
                    severity = "Safe"
                    html_spans.append(f'<span class="word-chip word-normal">{html.escape(word)}</span>')

            tokens_info.append({
                "text": word,
                "is_cyberbullying": is_word_cyber,
                "category": word_cat,
                "sentiment": sentiment,
                "severity": severity
            })

        total_word_count = sum(1 for t in tokens_info if t["category"] != "Punctuation")
        cyber_count = sum(1 for t in tokens_info if t["is_cyberbullying"])
        normal_count = max(0, total_word_count - cyber_count)

        toxicity_rate = round((cyber_count / total_word_count * 100), 1) if total_word_count > 0 else 0.0
        safety_rate = round(100.0 - toxicity_rate, 1)

        # Risk level determination
        if detected_threats or detected_extortion:
            risk_level = "Critical Threat (Immediate Escalation)"
        elif cyber_count >= 3 or (toxicity_rate >= 30 and is_bullying):
            risk_level = "High Severity (Severe Bullying)"
        elif is_bullying:
            risk_level = "Moderate Risk (Harmful Language)"
        elif normal_count > 0 and cyber_count == 0:
            risk_level = "Safe (Clean Communication)"
        else:
            risk_level = "Low Risk / Neutral"

        # Build comprehensive explanation
        explanation_parts = []
        if is_bullying:
            explanation_parts.append(f"Classified as Cyberbullying with {confidence}% AI confidence.")
            if subcategories:
                explanation_parts.append(f"Detected harm categories: {', '.join(subcategories)}.")
            if cyber_words_list:
                explanation_parts.append(f"Found {len(cyber_words_list)} offensive word(s): {', '.join(repr(w['word']) for w in cyber_words_list[:6])}.")
            explanation_parts.append(f"Safe/Normal vocabulary identified: {normal_count} word(s) ({safety_rate}% safe words).")
        else:
            explanation_parts.append(f"Classified as Non-Cyberbullying with {confidence}% confidence.")
            explanation_parts.append(f"Message contains {normal_count} normal/safe words with 0 abusive or threatening patterns.")
            if normal_words_list:
                pos_examples = [w['word'] for w in normal_words_list if w['sentiment'] == 'Positive'][:4]
                if pos_examples:
                    explanation_parts.append(f"Polite & constructive terms detected: {', '.join(pos_examples)}.")

        explanation = " ".join(explanation_parts)

        return {
            "predicted_category": predicted_category,
            "confidence_score": confidence,
            "is_cyberbullying": is_bullying,
            "subcategories": subcategories,
            "flagged_words": all_flagged,
            "cyberbullying_words": cyber_words_list,
            "normal_words": normal_words_list,
            "tokens": tokens_info,
            "stats": {
                "total_words": total_word_count,
                "cyberbullying_count": cyber_count,
                "normal_count": normal_count,
                "toxicity_rate": toxicity_rate,
                "safety_rate": safety_rate,
                "risk_level": risk_level
            },
            "highlighted_html": " ".join(html_spans),
            "explanation": explanation,
            "limitations": "Prototype academic AI model. Automated predictions assist human review and do not replace legal adjudication."
        }

    def scan_social_comment(self, comment_text: str, platform: str = "Twitter", author: str = "@user") -> Dict[str, Any]:
        """Scans a single social media comment and prepares full moderation metadata."""
        analysis = self.analyze_words(comment_text)
        
        # Moderation recommendations
        if analysis["is_cyberbullying"]:
            if "Critical" in analysis["stats"]["risk_level"]:
                recommended_action = "🚨 Prioritize for moderator review"
                action_class = "action-danger"
            else:
                recommended_action = "Review and consider hiding this comment"
                action_class = "action-warning"
        else:
            recommended_action = "No harmful language detected"
            action_class = "action-success"

        return {
            "platform": platform,
            "author": author,
            "comment_text": comment_text,
            "is_cyberbullying": analysis["is_cyberbullying"],
            "predicted_category": analysis["predicted_category"],
            "confidence_score": analysis["confidence_score"],
            "cyberbullying_words": analysis["cyberbullying_words"],
            "normal_words": analysis["normal_words"],
            "stats": analysis["stats"],
            "highlighted_html": analysis["highlighted_html"],
            "explanation": analysis["explanation"],
            "recommended_action": recommended_action,
            "action_class": action_class
        }

    def get_social_demo_feed(self, platform: str = "Twitter") -> List[Dict[str, Any]]:
        """
        Returns realistic sample comments from social media for real-time testing,
        containing both cyberbullying attacks and normal interactions.
        """
        feeds = {
            "Twitter": [
                ("@troll_hater99", "You are such an idiot and completely worthless loser, shut up and delete your account!"),
                ("@priya_academic", "Thank you so much for presenting this brilliant database optimization research!"),
                ("@dark_stalker", "I tracked your IP and know where you live, watch your back tonight you scum."),
                ("@code_ninja_in", "Can you share the GitHub repository link for the MySQL connector scripts?"),
                ("@toxic_gamer", "Go die you pathetic clown, nobody likes you and you are a complete joke."),
                ("@friendly_dev", "Congratulations on the successful launch, your application looks very clean and professional!")
            ],
            "Instagram": [
                ("@insta_hater_x", "Look at you, you are so ugly and disgusting, stop posting your hideous face."),
                ("@shreya_art", "This design looks absolutely beautiful! Wonderful color scheme and clean typography."),
                ("@crypto_extortion", "Pay me 500 dollars in bitcoin or I will leak your photos to your entire follower list."),
                ("@student_rahul", "Great explanation of normalization 3NF rules for our MCA lab exam!"),
                ("@bully_club", "Nobody invited you here, get lost you useless freak!")
            ],
            "YouTube": [
                ("@rage_commenter", "What a dumb moron, your tutorial is absolute trash and you should end your life."),
                ("@tech_learner", "Awesome video explanation! It helped me configure the Flask and MySQL connection seamlessly."),
                ("@violent_threat", "I will find you and punch you in the face you piece of shit."),
                ("@data_scientist_k", "Very interesting comparison between Logistic Regression and Naive Bayes text classification.")
            ],
            "Reddit": [
                ("@angry_redditor", "You are an embarrassment to our entire batch, just quit and disappear forever."),
                ("@mca_peer_review", "I reviewed your project database schema; the foreign keys with CASCADE delete are properly implemented."),
                ("@extortion_bot", "We have hacked your system with ransomware, pay immediately to decrypt your files."),
                ("@helpful_mentor", "Welcome to the community! Feel free to ask any questions about SQL transactions.")
            ]
        }

        selected_feed = feeds.get(platform, feeds["Twitter"])
        results = []
        for author, text in selected_feed:
            results.append(self.scan_social_comment(text, platform=platform, author=author))
        return results


# Global singleton instance for Flask
detector = CyberbullyingClassifier()

if __name__ == "__main__":
    print("Testing Enhanced detector.py:")
    test_text = "You are an amazing friend, but that idiot loser told me to shut up and go die."
    res = detector.analyze_words(test_text)
    print("Category:", res["predicted_category"])
    print("Confidence:", res["confidence_score"])
    print("Cyberbullying words detected:", [w["word"] for w in res["cyberbullying_words"]])
    print("Normal words detected:", [w["word"] for w in res["normal_words"]])
    print("Stats:", res["stats"])
    print("Explanation:", res["explanation"])
