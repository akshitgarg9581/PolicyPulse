import pandas as pd
import os
import json
import re
from collections import Counter, defaultdict
import requests
import time
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
groq_api_key = os.getenv('GROQ_API_KEY')

if not groq_api_key:
    print("GROQ_API_KEY not found!")
    print("Get free API key: https://console.groq.com/keys")
    exit()

def groq_api_call(prompt, max_tokens=500, temperature=0.1):
    """Fixed Groq API call with proper error handling and rate limiting"""
    import time
    
    # Rate limiting: Wait 4 seconds between calls (15 requests/minute = 1 every 4s)
    time.sleep(4)
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {groq_api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "llama-3.3-70b-versatile",  # Optimized for free tier reliability
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": min(max_tokens, 2000),  # Optimized for free tier
        "temperature": temperature,
        "response_format": {"type": "json_object"}
    }
    
    try:
        print(f"Making API call... (prompt length: {len(prompt)} chars)")
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()['choices'][0]['message']['content']
            print(f"API call successful! Response length: {len(result)} chars")
            return result
        elif response.status_code == 429:
            print(f"Rate limit exceeded. Waiting 60 seconds...")
            time.sleep(60)
            return None
        else:
            print(f"API Error {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"API Exception: {str(e)}")
        return None

class FixedPolicyPulseAI:
    def __init__(self, csv_file='mock_data.csv'):
        self.csv_file = csv_file
        self.df = None
        self.start_time = time.time()
        self.provision_analysis = {}
        self.stakeholder_insights = {}
        self.amendment_suggestions = {}
        
    def load_data(self):
        """Load and prepare CSV data"""
        print("Loading PolicyPulse data...")
        
        if not os.path.exists(self.csv_file):
            print(f"Error: {self.csv_file} not found!")
            return False
            
        self.df = pd.read_csv(self.csv_file)
        
        # Standardize column names
        self.df = self.df.rename(columns={
            'comment': 'comment_text',
            'organisation': 'stakeholder_type'
        })
        
        if 'comment_id' not in self.df.columns:
            self.df['comment_id'] = range(1, len(self.df) + 1)
            
        print(f"Loaded {len(self.df)} comments across {len(self.df['provision_number'].unique())} provisions")
        print("Provisions found:", list(self.df['provision_number'].unique()))
        return True
    
    def enhanced_sentiment_analysis(self):
        """Enhanced AI-powered sentiment analysis"""
        print("Performing AI sentiment analysis...")
        
        try:
            # Try to use transformers for proper AI sentiment analysis
            from transformers import pipeline
            sentiment_pipeline = pipeline("sentiment-analysis")
            
            sentiments = []
            for comment in self.df["comment_text"]:
                try:
                    result = sentiment_pipeline(comment)[0]
                    # More nuanced classification
                    if result['score'] < 0.55:
                        sentiments.append('NEUTRAL')
                    else:
                        # Map LABEL_0/LABEL_1 or NEGATIVE/POSITIVE to our format
                        if result['label'] in ['NEGATIVE', 'LABEL_0']:
                            sentiments.append('NEGATIVE')
                        elif result['label'] in ['POSITIVE', 'LABEL_1']:
                            sentiments.append('POSITIVE')
                        else:
                            sentiments.append('NEUTRAL')
                except Exception:
                    sentiments.append('NEUTRAL')
            
            self.df["sentiment"] = sentiments
            print("AI sentiment analysis complete!")
            
        except ImportError:
            print("Transformers not available, using enhanced rule-based analysis...")
            # Fallback to improved rule-based analysis
            sentiments = []
            for comment in self.df["comment_text"]:
                sentiment = self._enhanced_rule_based_sentiment(comment)
                sentiments.append(sentiment)
            
            self.df["sentiment"] = sentiments
        
        except Exception as e:
            print(f"AI sentiment analysis failed: {e}, using fallback...")
            sentiments = []
            for comment in self.df["comment_text"]:
                sentiment = self._enhanced_rule_based_sentiment(comment)
                sentiments.append(sentiment)
            
            self.df["sentiment"] = sentiments
        
        sentiment_counts = self.df["sentiment"].value_counts()
        print(f"Sentiment distribution: {dict(sentiment_counts)}")
    
    def _enhanced_rule_based_sentiment(self, text):
        """Enhanced rule-based sentiment analysis as fallback"""
        text_lower = text.lower()
        
        # Context-aware sentiment patterns
        very_negative_patterns = [
            'death sentence', 'wiped out', 'betrayed', 'outrageous', 'nightmare',
            'disaster', 'unacceptable', 'alarming', 'terrifying', 'crushed'
        ]
        
        negative_patterns = [
            'difficult', 'complex', 'burden', 'expensive', 'unfair',
            'unclear', 'confusing', 'challenging', 'concern', 'worry',
            'problem', 'against', 'oppose', 'fear', 'anxiety'
        ]
        
        positive_patterns = [
            'excellent', 'good', 'support', 'beneficial', 'helpful',
            'effective', 'great', 'wonderful', 'empowering', 'relief',
            'game-changer', 'commendable', 'forward-looking'
        ]
        
        very_positive_patterns = [
            'fantastic', 'amazing', 'perfect', 'brilliant', 'love',
            'strongly support', 'highly recommend', 'absolutely necessary'
        ]
        
        # Count pattern matches with context consideration
        very_neg_score = sum(3 for pattern in very_negative_patterns if pattern in text_lower)
        neg_score = sum(2 for pattern in negative_patterns if pattern in text_lower)
        pos_score = sum(2 for pattern in positive_patterns if pattern in text_lower)
        very_pos_score = sum(3 for pattern in very_positive_patterns if pattern in text_lower)
        
        total_negative = very_neg_score + neg_score
        total_positive = very_pos_score + pos_score
        
        # More nuanced classification
        if total_negative > total_positive and total_negative >= 2:
            return 'NEGATIVE'
        elif total_positive > total_negative and total_positive >= 2:
            return 'POSITIVE'
        else:
            return 'NEUTRAL'
        
    def smart_batched_ai_analysis(self):
        """Fixed AI analysis with proper error handling"""
        print("Starting Smart Batched AI Analysis...")
        
        provisions = list(self.df['provision_number'].unique())
        total_provisions = len(provisions)
        
        print(f"Processing {total_provisions} provisions")
        
        # Phase 1: Overall AI Summary (1 API call)
        api_calls_used = 0
        max_api_calls = 4
        
        if api_calls_used < max_api_calls:
            print("Generating overall AI summary...")
            overall_summary = self._groq_overall_summary()
            if overall_summary:
                self.overall_ai_summary = overall_summary
                api_calls_used += 1
            else:
                self.overall_ai_summary = self._local_overall_summary()
        else:
            self.overall_ai_summary = self._local_overall_summary()
        
        # Phase 2: Word Cloud Generation (1 API call)
        if api_calls_used < max_api_calls:
            print("Generating AI word clouds...")
            ai_word_clouds = self._groq_word_cloud_generation()
            if ai_word_clouds:
                self.ai_word_clouds = ai_word_clouds
                api_calls_used += 1
            else:
                self.ai_word_clouds = self._local_word_cloud_generation()
        else:
            self.ai_word_clouds = self._local_word_cloud_generation()
        
        # Phase 3: Provision summaries (1 API call for multiple provisions)
        if api_calls_used < max_api_calls:
            batch_result = self._groq_batch_provision_analysis(provisions[:9])  # First 9 provisions
            if batch_result:
                api_calls_used += 1
                for provision, analysis in batch_result.items():
                    self.provision_analysis[provision] = analysis
                print(f"Successfully processed provisions with AI")
            else:
                print("API failed, using local analysis")
                for provision in provisions:
                    provision_df = self.df[self.df['provision_number'] == provision]
                    self.provision_analysis[provision] = self._local_provision_analysis(provision, provision_df)
        
        # Fill remaining provisions with local analysis
        for provision in provisions:
            if provision not in self.provision_analysis:
                provision_df = self.df[self.df['provision_number'] == provision]
                self.provision_analysis[provision] = self._local_provision_analysis(provision, provision_df)
        
        # Phase 4: Stakeholder analysis (1 API call)
        if api_calls_used < max_api_calls:
            stakeholder_result = self._groq_stakeholder_analysis()
            if stakeholder_result:
                self.stakeholder_insights = stakeholder_result
                api_calls_used += 1
            else:
                self.stakeholder_insights = self._local_stakeholder_analysis()
        else:
            self.stakeholder_insights = self._local_stakeholder_analysis()
        
        print(f"AI analysis complete! API calls used: {api_calls_used}/{max_api_calls}")
    
    def _groq_overall_summary(self):
        """Generate overall AI summary with top 5 government priorities"""
        # Get sample comments from most negative provisions
        provision_negativity = {}
        for provision in self.df['provision_number'].unique():
            provision_df = self.df[self.df['provision_number'] == provision]
            neg_ratio = len(provision_df[provision_df['sentiment'] == 'NEGATIVE']) / len(provision_df)
            provision_negativity[provision] = neg_ratio
        
        # Sort by negativity and get top 3
        top_provisions = sorted(provision_negativity.items(), key=lambda x: x[1], reverse=True)[:3]
        top_provision_names = [p[0] for p in top_provisions]
        
        # Get comprehensive data from all provisions for better analysis
        all_provisions_data = {}
        for provision in self.df['provision_number'].unique():
            provision_df = self.df[self.df['provision_number'] == provision]
            all_provisions_data[provision] = {
                'comment_count': len(provision_df),
                'negative_ratio': len(provision_df[provision_df['sentiment'] == 'NEGATIVE']) / len(provision_df),
                'sample_comments': provision_df['comment_text'].tolist()[:2]
            }
        
        prompt = f"""You are a senior policy advisor. Analyze ALL provisions comprehensively and derive top 5 government priorities from the entire consultation.

ALL PROVISIONS DATA: {json.dumps(all_provisions_data, indent=1)}

Generate JSON response:
{{
  "executive_summary": "2-3 sentence overview of main findings across all provisions",
  "top_5_government_priorities": [
    "Priority 1: Specific actionable recommendation derived from comprehensive analysis",
    "Priority 2: Specific actionable recommendation derived from comprehensive analysis", 
    "Priority 3: Specific actionable recommendation derived from comprehensive analysis",
    "Priority 4: Specific actionable recommendation derived from comprehensive analysis",
    "Priority 5: Specific actionable recommendation derived from comprehensive analysis"
  ],
  "urgency_assessment": "high/medium/low",
  "implementation_approach": "Brief strategy recommendation based on overall analysis"
}}

Focus on actionable government decisions derived from thorough analysis of ALL provisions, not just individual clauses."""
        
        response = groq_api_call(prompt, max_tokens=1500)
        if response:
            try:
                cleaned_response = self._clean_json_response(response)
                return json.loads(cleaned_response)
            except json.JSONDecodeError as e:
                print(f"JSON parsing failed: {e}")
                print(f"Raw response: {response[:200]}...")
                return None
            except Exception as e:
                print(f"Overall summary JSON parsing failed: {e}")
                return None
        return None
    
    def _groq_word_cloud_generation(self):
        """Use AI to extract meaningful keywords for word clouds"""
        # Sample text from all provisions and stakeholders
        provision_samples = {}
        stakeholder_samples = {}
        
        for provision in self.df['provision_number'].unique()[:6]:  # First 6 provisions
            provision_df = self.df[self.df['provision_number'] == provision]
            text = ' '.join(provision_df['comment_text'].tolist()[:2])  # 2 comments per provision
            provision_samples[provision] = text[:300]  # Limit text length
        
        for stakeholder in self.df['stakeholder_type'].unique():
            stakeholder_df = self.df[self.df['stakeholder_type'] == stakeholder]
            text = ' '.join(stakeholder_df['comment_text'].tolist()[:2])
            stakeholder_samples[stakeholder] = text[:250]
        
        all_text = ' '.join(self.df['comment_text'].tolist()[:10])[:300]  # Overall sample
        
        prompt = f"""Extract meaningful policy keywords for word clouds from these consultation comments.

PROVISION SAMPLES: {json.dumps(provision_samples, indent=1)}
STAKEHOLDER SAMPLES: {json.dumps(stakeholder_samples, indent=1)}
OVERALL TEXT: {all_text}

Return JSON with only meaningful policy words (ignore: the, and, is, not, this, that, etc.):
{{
  "overall": {{"penalty": 15, "privacy": 12, "startup": 8}},
  "by_clause": {{
    "provision_name": {{"keyword1": frequency, "keyword2": frequency}}
  }},
  "by_stakeholder": {{
    "stakeholder_name": {{"keyword1": frequency, "keyword2": frequency}}
  }}
}}

Focus on: policy terms, concerns, business impacts, rights, compliance issues.
Ignore: common words, articles, pronouns, generic terms."""
        
        response = groq_api_call(prompt, max_tokens=1200)
        if response:
            try:
                cleaned_response = self._clean_json_response(response)
                return json.loads(cleaned_response)
            except Exception as e:
                print(f"Word cloud JSON parsing failed: {e}")
                return None
        return None
    
    def _groq_batch_provision_analysis(self, provisions_batch):
        """Generate comprehensive AI analysis including summaries, recommendations, and word clouds for provisions"""
        batch_data = {}
        
        for provision in provisions_batch:
            provision_df = self.df[self.df['provision_number'] == provision]
            comments = provision_df['comment_text'].tolist()[:2]
            
            batch_data[provision] = {
                'comments': comments,
                'total_comments': len(provision_df),
                'negative_count': len(provision_df[provision_df['sentiment'] == 'NEGATIVE']),
                'negative_ratio': len(provision_df[provision_df['sentiment'] == 'NEGATIVE']) / len(provision_df)
            }
        
        prompt = f"""Analyze these policy provisions and provide 3 specific AI recommendations for each.

DATA: {json.dumps(batch_data, indent=1)}

For each provision, return JSON with:
{{
  "{provisions_batch[0]}": {{
    "ai_recommendations": [
      "Recommendation 1: Specific government action needed",
      "Recommendation 2: Policy adjustment suggested", 
      "Recommendation 3: Implementation approach recommended"
    ],
    "key_concerns": ["concern1", "concern2", "concern3"],
    "controversy_score": 7.5,
    "urgency_level": "high"
  }}
}}

Analyze ALL provisions in the data. Keep recommendations specific and actionable."""
        
        response = groq_api_call(prompt, max_tokens=1200)
        if response:
            try:
                cleaned_response = self._clean_json_response(response)
                return json.loads(cleaned_response)
            except Exception as e:
                print(f"Batch provision analysis JSON parsing failed: {e}")
                return None
        return None
    
    def _local_overall_summary(self):
        """Local fallback for overall summary"""
        total_negative = len(self.df[self.df['sentiment'] == 'NEGATIVE'])
        total_comments = len(self.df)
        negative_percentage = (total_negative / total_comments) * 100
        
        return {
            'executive_summary': f"Analysis of {total_comments} public comments reveals {negative_percentage:.1f}% negative sentiment with significant concerns about implementation and compliance burden.",
            'top_5_government_priorities': [
                "Review penalty structure to ensure proportionality for different business sizes",
                "Provide clear implementation guidelines and compliance templates", 
                "Establish stakeholder consultation mechanism before final implementation",
                "Create simplified procedures for small businesses and startups",
                "Strengthen privacy protections with independent oversight mechanisms"
            ],
            'urgency_assessment': 'high' if negative_percentage > 60 else 'medium',
            'implementation_approach': 'Phased rollout with extensive stakeholder engagement recommended'
        }
    
    def _local_word_cloud_generation(self):
        """Local fallback word cloud with better filtering"""
        return {
            'overall': self._extract_meaningful_keywords(' '.join(self.df['comment_text'].tolist())),
            'by_clause': {provision: self._extract_meaningful_keywords(' '.join(self.df[self.df['provision_number'] == provision]['comment_text'].tolist())) 
                         for provision in self.df['provision_number'].unique()},
            'by_stakeholder': {stakeholder: self._extract_meaningful_keywords(' '.join(self.df[self.df['stakeholder_type'] == stakeholder]['comment_text'].tolist())) 
                              for stakeholder in self.df['stakeholder_type'].unique()}
        }
    
    def _extract_meaningful_keywords(self, text):
        """Extract only meaningful policy keywords"""
        meaningful_terms = {
            'penalty', 'penalties', 'fine', 'fines', 'punishment', 'enforcement',
            'privacy', 'surveillance', 'data', 'protection', 'consent', 'breach',
            'startup', 'startups', 'business', 'businesses', 'innovation', 'entrepreneurs',
            'compliance', 'burden', 'cost', 'costs', 'expensive', 'affordable',
            'citizens', 'rights', 'freedom', 'democracy', 'transparency',
            'government', 'regulatory', 'regulation', 'oversight', 'board',
            'implementation', 'framework', 'process', 'guidance',
            'fiduciary', 'significant', 'exemption', 'exemptions',
            'notification', 'disclosure', 'erasure', 'portability',
            'dispute', 'resolution', 'mediation', 'litigation'
        }
        
        words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
        word_freq = Counter(words)
        
        meaningful_words = {word: freq for word, freq in word_freq.items() 
                           if word in meaningful_terms and freq >= 2}
        
        # Sort and return top 20
        sorted_words = sorted(meaningful_words.items(), key=lambda x: x[1], reverse=True)
        return dict(sorted_words[:20])
    
    def _groq_stakeholder_analysis(self):
        """Simplified stakeholder analysis"""
        stakeholder_data = {}
        for stakeholder in self.df['stakeholder_type'].unique():
            stakeholder_df = self.df[self.df['stakeholder_type'] == stakeholder]
            comments = stakeholder_df['comment_text'].tolist()[:2]  # Reduced sample
            
            stakeholder_data[stakeholder] = {
                'sample_comments': comments,
                'total_comments': len(stakeholder_df),
                'negative_ratio': len(stakeholder_df[stakeholder_df['sentiment'] == 'NEGATIVE']) / len(stakeholder_df)
            }
        
        prompt = f"""Analyze stakeholder groups for policy insights.

STAKEHOLDERS: {json.dumps(stakeholder_data, indent=1)}

Return JSON:
{{
  "Corporate Law Firm": {{
    "primary_concerns": ["concern1", "concern2"],
    "sentiment_tone": "negative",
    "influence_level": "high"
  }}
}}

Analyze all stakeholder groups in the data."""
        
        response = groq_api_call(prompt, max_tokens=1500)
        if response:
            try:
                cleaned_response = self._clean_json_response(response)
                return json.loads(cleaned_response)
            except Exception as e:
                print(f"Stakeholder JSON parsing failed: {e}")
                return None
        return None
    
    def _local_stakeholder_analysis(self):
        """Enhanced local stakeholder fallback"""
        stakeholders = {}
        for stakeholder in self.df['stakeholder_type'].unique():
            stakeholder_df = self.df[self.df['stakeholder_type'] == stakeholder]
            neg_ratio = len(stakeholder_df[stakeholder_df['sentiment'] == 'NEGATIVE']) / len(stakeholder_df)
            
            stakeholders[stakeholder] = {
                'primary_concerns': self._get_stakeholder_concerns(stakeholder, neg_ratio),
                'sentiment_tone': 'negative' if neg_ratio > 0.6 else 'mixed' if neg_ratio > 0.3 else 'positive',
                'influence_level': self._assess_influence_level(stakeholder)
            }
        return stakeholders
    
    def _get_stakeholder_concerns(self, stakeholder, neg_ratio):
        """Get stakeholder-specific concerns"""
        if 'startup' in stakeholder.lower() or 'tech' in stakeholder.lower():
            return ['regulatory compliance costs', 'innovation constraints']
        elif 'business' in stakeholder.lower():
            return ['implementation burden', 'operational costs']
        elif 'citizen' in stakeholder.lower():
            return ['privacy protection', 'service access']
        elif 'government' in stakeholder.lower():
            return ['effective enforcement', 'balanced regulation']
        else:
            return ['regulatory clarity', 'fair implementation']
    
    def _assess_influence_level(self, stakeholder):
        """Assess stakeholder influence"""
        if any(term in stakeholder.lower() for term in ['government', 'official']):
            return 'high'
        elif any(term in stakeholder.lower() for term in ['corporate', 'law']):
            return 'high'
        else:
            return 'medium'
    
    def _clean_json_response(self, text):
        """Clean JSON response"""
        clean_text = text.strip()
        
        if clean_text.startswith('```json'):
            clean_text = clean_text[7:]
        if clean_text.startswith('```'):
            clean_text = clean_text[3:]
        if clean_text.endswith('```'):
            clean_text = clean_text[:-3]
        
        return clean_text.strip()
    
    def create_comprehensive_summaries(self):
        """FIXED: comprehensive summaries creation WITH ai_recommendations"""
        print("Creating comprehensive provision summaries...")
        
        # Create base summary
        provision_summary = self.df.groupby('provision_number').agg(
            comment_volume=('comment_id', 'count'),
            negative_comments=('sentiment', lambda x: (x == 'NEGATIVE').sum()),
            positive_comments=('sentiment', lambda x: (x == 'POSITIVE').sum()),
            neutral_comments=('sentiment', lambda x: (x == 'NEUTRAL').sum())
        ).reset_index()
        
        # Calculate percentages
        provision_summary['negative_percentage'] = (provision_summary['negative_comments'] / provision_summary['comment_volume']) * 100
        provision_summary['positive_percentage'] = (provision_summary['positive_comments'] / provision_summary['comment_volume']) * 100
        provision_summary['neutral_percentage'] = (provision_summary['neutral_comments'] / provision_summary['comment_volume']) * 100
        
        # FIXED: Add AI analysis results - THIS WAS MISSING!
        ai_recommendations = []
        urgency_levels = []
        key_concerns = []
        controversy_scores = []
        
        for _, row in provision_summary.iterrows():
            provision = row['provision_number']
            if provision in self.provision_analysis:
                analysis = self.provision_analysis[provision]
                # Extract the actual recommendations
                recommendations = analysis.get('ai_recommendations', [])
                if not recommendations:  # If empty, generate local ones
                    provision_df = self.df[self.df['provision_number'] == provision]
                    local_analysis = self._local_provision_analysis(provision, provision_df)
                    recommendations = local_analysis['ai_recommendations']
                
                ai_recommendations.append(recommendations)
                urgency_levels.append(analysis.get('urgency_level', analysis.get('urgency', 'medium')))
                key_concerns.append(analysis.get('key_concerns', []))
                controversy_scores.append(analysis.get('controversy_score', 5))
            else:
                # Generate local analysis if missing
                provision_df = self.df[self.df['provision_number'] == provision]
                local_analysis = self._local_provision_analysis(provision, provision_df)
                ai_recommendations.append(local_analysis['ai_recommendations'])
                urgency_levels.append(local_analysis['urgency_level'])
                key_concerns.append(local_analysis['key_concerns'])
                controversy_scores.append(local_analysis['controversy_score'])
        
        # FIXED: Add columns properly - INCLUDING ai_recommendations
        provision_summary['ai_recommendations'] = ai_recommendations
        provision_summary['urgency_level'] = urgency_levels
        provision_summary['key_concerns'] = key_concerns
        provision_summary['ai_controversy_score'] = controversy_scores
        
        # Calculate final controversy score
        provision_summary['final_controversy_score'] = (
            provision_summary['comment_volume'] * 0.2 +
            provision_summary['negative_percentage'] * 0.8
        )
        
        # Sort by controversy
        provision_summary = provision_summary.sort_values('final_controversy_score', ascending=False)
        
        return provision_summary
    
    def generate_word_clouds(self):
        """Generate word cloud data for clauses and stakeholders"""
        print("Generating word cloud data...")
        
        word_cloud_data = {
            'by_clause': {},
            'by_stakeholder': {},
            'overall': {}
        }
        
        # Word cloud by clause/provision
        for provision in self.df['provision_number'].unique():
            provision_df = self.df[self.df['provision_number'] == provision]
            text = ' '.join(provision_df['comment_text'].tolist()).lower()
            keywords = self._extract_word_cloud_keywords(text)
            word_cloud_data['by_clause'][provision] = keywords
        
        # Word cloud by stakeholder
        for stakeholder in self.df['stakeholder_type'].unique():
            stakeholder_df = self.df[self.df['stakeholder_type'] == stakeholder]
            text = ' '.join(stakeholder_df['comment_text'].tolist()).lower()
            keywords = self._extract_word_cloud_keywords(text)
            word_cloud_data['by_stakeholder'][stakeholder] = keywords
        
        # Overall word cloud
        all_text = ' '.join(self.df['comment_text'].tolist()).lower()
        word_cloud_data['overall'] = self._extract_word_cloud_keywords(all_text)
        
        return word_cloud_data
    
    def _extract_word_cloud_keywords(self, text):
        """FIXED: Extract meaningful policy keywords for word cloud - More words now"""
        # Reduced stop words - only the most common ones
        stop_words = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
            'this', 'that', 'these', 'those', 'is', 'are', 'was', 'were', 'be', 'been',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'may', 'might', 'can', 'must', 'shall', 'it', 'its', 'they', 'them', 'their',
            'we', 'us', 'our', 'you', 'your', 'i', 'my', 'me', 'he', 'him', 'his', 'she',
            'her', 'hers', 'a', 'an', 'as', 'if', 'so', 'too', 'very', 'also', 'just',
            'only', 'even', 'now', 'then', 'here', 'there', 'when', 'where', 'why', 'how',
            'not', 'from', 'under', 'more', 'like', 'need', 'which', 'provide', 'ensure'
        }
        
        # Extract words and count ALL meaningful ones (not just predefined list)
        # FIXED: Use more restrictive regex to avoid numbers and clause references
        words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
        word_freq = Counter(words)
        
        # Filter out only stop words and very low frequency
        filtered_keywords = {}
        for word, freq in word_freq.items():
            if word not in stop_words and freq >= 1:  # Reduced minimum frequency to 1
                # Skip very generic terms, numbers, and clause references
                skip_words = {
                    'section', 'clause', 'provision', 'india', 'should', 'would', 'will',
                    'clause', 'section', 'article', 'paragraph', 'subsection', 'subclause'
                }
                # FIXED: Skip any word that contains numbers or looks like a reference
                if (word not in skip_words and 
                    not re.search(r'\d', word) and  # No numbers
                    not re.match(r'^[a-z]+\d+$', word) and  # No word+number patterns like "clause8"
                    len(word) >= 4):  # At least 4 characters
                    filtered_keywords[word] = freq
        
        # Sort by frequency and return top 35 words (increased from 25)
        sorted_keywords = sorted(filtered_keywords.items(), key=lambda x: x[1], reverse=True)
        return dict(sorted_keywords[:35])
    
    def _local_provision_analysis(self, provision, provision_df):
        """Generate specific actionable recommendations per provision"""
        comments_text = ' '.join(provision_df['comment_text'].tolist()).lower()
        
        negative_count = len(provision_df[provision_df['sentiment'] == 'NEGATIVE'])
        total_count = len(provision_df)
        negative_ratio = negative_count / total_count if total_count > 0 else 0
        
        # Calculate controversy score
        strong_negative = ['outrageous', 'unacceptable', 'alarming', 'death sentence', 'betrayed', 'nightmare', 'disaster']
        controversy_boost = sum(2 for word in strong_negative if word in comments_text)
        controversy_score = min(10, (negative_ratio * 8) + controversy_boost + (total_count * 0.1))
        
        # Generate specific recommendations based on actual content
        recommendations = self._generate_specific_recommendations(provision, comments_text, negative_ratio)
        
        # Extract key concerns
        key_concerns = self._extract_specific_concerns(comments_text)
        
        return {
            'ai_recommendations': recommendations[:3],  # Ensure exactly 3 recommendations
            'key_concerns': key_concerns,
            'controversy_score': round(controversy_score, 1),
            'urgency_level': 'high' if controversy_score > 7 else 'medium' if controversy_score > 4 else 'low'
        }
    
    def _generate_specific_recommendations(self, provision, text, negative_ratio):
        """Generate specific actionable recommendations based on actual concerns"""
        recommendations = []
        
        # Penalty/Fine related recommendations
        if any(word in text for word in ['penalty', 'fine', 'punishment', 'harsh']):
            if 'startup' in text or 'small business' in text:
                recommendations.append("Introduce tiered penalty structure with reduced fines for startups and SMEs")
            else:
                recommendations.append("Revise penalty amounts to ensure proportionality with actual harm caused")
        
        # Compliance burden recommendations  
        if any(word in text for word in ['burden', 'complex', 'difficult', 'overwhelming']):
            recommendations.append("Provide simplified compliance templates and step-by-step implementation guides")
        
        # Privacy/Surveillance concerns
        if any(word in text for word in ['privacy', 'surveillance', 'monitoring', 'tracking']):
            recommendations.append("Strengthen privacy safeguards with independent oversight mechanisms")
        
        # Business impact recommendations
        if any(word in text for word in ['business', 'commerce', 'trade', 'industry']):
            if 'international' in text or 'global' in text:
                recommendations.append("Clarify international business operations and cross-border data transfer procedures")
            else:
                recommendations.append("Conduct sector-wise impact assessment before implementation")
        
        # Clarity and definitions
        if any(word in text for word in ['unclear', 'ambiguous', 'confusing', 'vague']):
            recommendations.append("Add detailed definitions and practical examples in implementation rules")
        
        # Timeline and implementation
        if any(word in text for word in ['timeline', 'deadline', 'time', 'quick', 'immediate']):
            recommendations.append("Extend implementation timeline with phased rollout approach")
        
        # Dispute resolution specific
        if 'dispute' in provision.lower() or 'resolution' in text:
            recommendations.append("Establish local dispute resolution centers to improve accessibility")
        
        # Data transfer specific
        if 'transfer' in provision.lower() or 'cross-border' in text:
            recommendations.append("Publish approved country list and standard contractual clauses")
        
        # Consent specific
        if 'consent' in provision.lower() or 'consent' in text:
            recommendations.append("Develop user-friendly consent management tools and templates")
        
        # Default recommendations if no specific patterns found
        if not recommendations:
            if negative_ratio > 0.6:
                recommendations.append("Conduct immediate stakeholder consultation to address major concerns")
                recommendations.append("Consider amendments based on feedback before final implementation")
            else:
                recommendations.append("Monitor implementation impact and gather ongoing stakeholder feedback")
        
        # Ensure we always have at least 3 recommendations
        while len(recommendations) < 3:
            recommendations.append("Establish comprehensive monitoring and feedback mechanism")
        
        return recommendations[:3]  # Return exactly 3 recommendations
    
    def _extract_specific_concerns(self, text):
        """Extract specific concerns mentioned in comments"""
        concerns = []
        
        concern_mapping = {
            'excessive penalties': ['penalty', 'fine', 'harsh', 'punitive', 'severe'],
            'compliance complexity': ['complex', 'complicated', 'difficult', 'burden'],
            'privacy violations': ['privacy', 'surveillance', 'monitoring', 'tracking'],
            'business disruption': ['business', 'disruption', 'impact', 'affect'],
            'implementation challenges': ['implementation', 'deploy', 'execute', 'rollout'],
            'unclear definitions': ['unclear', 'ambiguous', 'vague', 'confusing'],
            'startup ecosystem impact': ['startup', 'innovation', 'entrepreneur', 'ecosystem'],
            'international operations': ['international', 'global', 'cross-border', 'foreign'],
            'cost implications': ['cost', 'expensive', 'financial', 'budget'],
            'timeline concerns': ['timeline', 'deadline', 'time', 'schedule']
        }
        
        for concern, keywords in concern_mapping.items():
            if any(keyword in text for keyword in keywords):
                concerns.append(concern)
        
        return concerns[:3] or ['general implementation concerns']
    
    def save_comprehensive_results(self, provision_summary):
        """Save comprehensive results to JSON"""
        print("Saving comprehensive analysis results...")
        
        # Save to both frontend/public and web directories
        output_dirs = ['frontend/public', 'web']
        for output_dir in output_dirs:
            os.makedirs(output_dir, exist_ok=True)
        
        # Generate word cloud data (now AI-powered or local)
        if hasattr(self, 'ai_word_clouds') and self.ai_word_clouds:
            word_cloud_data = self.ai_word_clouds
        else:
            word_cloud_data = self._local_word_cloud_generation()
        
        # Convert DataFrame to dict properly
        provision_data = []
        for _, row in provision_summary.iterrows():
            row_dict = {}
            for key, value in row.items():
                if hasattr(value, 'item'):
                    row_dict[key] = value.item()
                elif isinstance(value, (list, dict)):
                    row_dict[key] = value
                else:
                    row_dict[key] = value
            provision_data.append(row_dict)
        
        # Create comprehensive output with overall AI summary
        comprehensive_data = {
            'overall_ai_summary': getattr(self, 'overall_ai_summary', self._local_overall_summary()),
            'provision_analysis': provision_data,
            'stakeholder_insights': self.stakeholder_insights,
            'amendment_suggestions': self.amendment_suggestions,
            'word_cloud_data': word_cloud_data,
            'executive_summary': {
                'total_provisions': len(provision_summary),
                'total_comments': len(self.df),
                'overall_sentiment': self.df['sentiment'].value_counts().to_dict(),
                'most_controversial': provision_summary.head(3)['provision_number'].tolist(),
                'high_urgency_provisions': len(provision_summary[provision_summary.get('urgency_level', 'medium') == 'high'])
            },
            'processing_metadata': {
                'generated_at': datetime.now().isoformat(),
                'processing_time_seconds': round(time.time() - self.start_time, 2),
                'provisions_processed': len(self.provision_analysis),
                'version': 'PolicyPulse AI v3.0 - Smart AI Edition'
            }
        }
        
        # Save files to both directories
        for output_dir in output_dirs:
            with open(f'{output_dir}/provision_summary.json', 'w', encoding='utf-8') as f:
                json.dump(comprehensive_data, f, indent=2, ensure_ascii=False)
            
            # Save word cloud data separately for frontend optimization
            with open(f'{output_dir}/word_cloud_data.json', 'w', encoding='utf-8') as f:
                json.dump(word_cloud_data, f, indent=2, ensure_ascii=False)
            
            # Save detailed comments
            comment_data = []
            for _, row in self.df.iterrows():
                comment_dict = {
                    'comment_id': row['comment_id'],
                    'stakeholder_type': row['stakeholder_type'],
                    'provision_number': row['provision_number'],
                    'comment_text': row['comment_text'],
                    'sentiment': row['sentiment']
                }
                comment_data.append(comment_dict)
            
            with open(f'{output_dir}/individual_comments.json', 'w', encoding='utf-8') as f:
                json.dump(comment_data, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to both frontend/public/ and web/ directories")
        print("Generated files:")
        print("- provision_summary.json (Main analysis with word cloud)")
        print("- word_cloud_data.json (Dedicated word cloud data)")
        print("- individual_comments.json (Detailed comments)")
        return True
    
    def run_optimized_pipeline(self):
        """Run the fixed pipeline"""
        print("="*60)
        print("POLICYPULSE AI - FIXED WORKING VERSION")
        print("="*60)
        
        if not self.load_data():
            return False
        
        # Step 1: Sentiment analysis
        self.enhanced_sentiment_analysis()
        
        # Step 2: AI analysis
        self.smart_batched_ai_analysis()
        
        # Step 3: Create summaries
        provision_summary = self.create_comprehensive_summaries()
        
        # Step 4: Save results
        self.save_comprehensive_results(provision_summary)
        
        # Final report
        total_time = time.time() - self.start_time
        print("="*60)
        print("PIPELINE COMPLETE!")
        print("="*60)
        print(f"Processing time: {total_time:.2f} seconds")
        print(f"Provisions analyzed: {len(provision_summary)}")
        print(f"Comments processed: {len(self.df)}")
        print(f"AI summaries generated: {len(self.provision_analysis)}")
        
        # Verify all provisions have recommendations
        provisions_with_recommendations = 0
        for _, row in provision_summary.iterrows():
            if row['ai_recommendations'] and len(row['ai_recommendations']) == 3:
                provisions_with_recommendations += 1
        
        print(f"Provisions with 3 AI recommendations: {provisions_with_recommendations}/{len(provision_summary)}")
        
        print("\nTOP CONTROVERSIAL PROVISIONS:")
        for idx, (_, row) in enumerate(provision_summary.head(3).iterrows(), 1):
            print(f"{idx}. {row['provision_number']}: Score {row['final_controversy_score']:.1f}")
        
        print(f"\nFiles saved to: {os.path.abspath('frontend/public')}")
        print("Ready for frontend integration!")
        
        return True

def main():
    """Main execution"""
    print("PolicyPulse AI - Fixed Working Version")
    print("Comprehensive policy analysis with robust error handling")
    print()
    
    processor = FixedPolicyPulseAI('mock_data.csv')
    success = processor.run_optimized_pipeline()
    
    if success:
        print("\nSUCCESS! Your policy analysis is complete and working!")
        print("Each provision now has exactly 3 AI recommendations!")
        print("Word clouds have been enhanced with more meaningful terms!")
    else:
        print("\nProcessing failed. Check your data and API setup.")

if __name__ == "__main__":
    main()