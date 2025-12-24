"""
Name Verifier
Verifies candidate names against target names using fuzzy matching.
Treats the generator as a black box - only receives the target name string.
"""

import re
from difflib import SequenceMatcher
from typing import Dict, List, Tuple


class NameVerifier:
    """Verifies candidate names against target names"""
    
    # Common nickname mappings
    NICKNAME_MAP = {
        'bob': 'robert', 'rob': 'robert', 'robby': 'robert',
        'billy': 'william', 'bill': 'william', 'will': 'william',
        'jim': 'james', 'jimmy': 'james',
        'mike': 'michael', 'mikey': 'michael',
        'tom': 'thomas', 'tommy': 'thomas',
        'dick': 'richard', 'rick': 'richard', 'richie': 'richard',
        'chris': 'christopher', 'chris': 'christian',
        'jon': 'jonathan', 'jonny': 'jonathan', 'jonathon': 'jonathan',
        'kate': 'katherine', 'katie': 'katherine', 'cathy': 'catherine',
        'cathy': 'catherine', 'cath': 'catherine',
        'liz': 'elizabeth', 'lizzie': 'elizabeth', 'beth': 'elizabeth',
        'sue': 'susan', 'suzie': 'susan',
        'steve': 'steven', 'steven': 'stephen',
        'shawn': 'sean', 'sean': 'shawn',
        'mohammed': 'muhammad', 'muhammad': 'mohammed',
        'yusuf': 'youssef', 'youssef': 'yusuf',
        'abdul': 'abdullah', 'abdullah': 'abdul',
    }
    
    # Common name variations
    COMMON_VARIATIONS = {
        'mcdonald': ['macdonald', 'mcdonald'],
        'macdonald': ['mcdonald', 'macdonald'],
        'obrien': ["o'brien", 'obrien'],
        "o'brien": ['obrien', "o'brien"],
        "o'connor": ['oconnor', "o'connor"],
        'oconnor': ["o'connor", 'oconnor'],
    }
    
    def verify(self, candidate: str, target: str) -> Dict:
        """
        Verify if candidate name matches target name.
        
        Args:
            candidate: Candidate name to verify
            target: Target name to match against
            
        Returns:
            Dictionary with 'match', 'confidence', and 'explanation'
        """
        # Normalize inputs
        candidate_norm = self._normalize(candidate)
        target_norm = self._normalize(target)
        
        # Split into tokens (words)
        candidate_tokens = self._tokenize(candidate_norm)
        target_tokens = self._tokenize(target_norm)
        
        # Check token order - if order is swapped, it's likely not a match
        if self._is_token_order_swapped(candidate_tokens, target_tokens):
            return {
                'match': False,
                'confidence': 0.0,
                'explanation': 'Token order mismatch - names appear to be reversed'
            }
        
        # Calculate overall similarity
        similarity = self._calculate_similarity(candidate_norm, target_norm)
        
        # Calculate token-level matching
        token_match_score = self._token_match_score(candidate_tokens, target_tokens)
        
        # Combined confidence score
        confidence = (similarity * 0.4 + token_match_score * 0.6)
        
        # Determine if it's a match (threshold-based)
        is_match = confidence >= 0.65
        
        # Generate explanation
        explanation = self._generate_explanation(
            candidate, target, is_match, confidence, 
            candidate_tokens, target_tokens
        )
        
        return {
            'match': is_match,
            'confidence': round(confidence, 3),
            'explanation': explanation
        }
    
    def _normalize(self, name: str) -> str:
        """Normalize name for comparison"""
        # Convert to lowercase
        name = name.lower()
        
        # Handle hyphens - convert to spaces for comparison
        name = re.sub(r"[''-]", ' ', name)
        
        # Normalize whitespace
        name = ' '.join(name.split())
        
        return name.strip()
    
    def _tokenize(self, name: str) -> List[str]:
        """Split name into tokens"""
        return [token.strip() for token in name.split() if token.strip()]
    
    def _is_token_order_swapped(self, candidate_tokens: List[str], target_tokens: List[str]) -> bool:
        """Check if tokens are in reversed order"""
        if len(candidate_tokens) != len(target_tokens):
            return False
        
        if len(candidate_tokens) < 2:
            return False
        
        # Check if first token of candidate matches last token of target
        # and last token of candidate matches first token of target
        first_c = candidate_tokens[0].lower()
        last_c = candidate_tokens[-1].lower()
        first_t = target_tokens[0].lower()
        last_t = target_tokens[-1].lower()
        
        # Check for exact swap pattern
        if (self._token_similarity(first_c, last_t) > 0.7 and 
            self._token_similarity(last_c, first_t) > 0.7):
            # But only if original order doesn't match well
            original_score = self._token_match_score(candidate_tokens, target_tokens)
            if original_score < 0.5:
                return True
        
        # Check if reversed tokens match better than original order
        reversed_candidate = list(reversed(candidate_tokens))
        original_score = self._token_match_score(candidate_tokens, target_tokens)
        reversed_score = self._token_match_score(reversed_candidate, target_tokens)
        
        # If reversed order matches significantly better, it's likely swapped
        if reversed_score > original_score + 0.25 and original_score < 0.5:
            return True
        
        return False
    
    def _calculate_similarity(self, candidate: str, target: str) -> float:
        """Calculate string similarity using SequenceMatcher"""
        return SequenceMatcher(None, candidate, target).ratio()
    
    def _token_match_score(self, candidate_tokens: List[str], target_tokens: List[str]) -> float:
        """Calculate how well tokens match"""
        if not candidate_tokens or not target_tokens:
            return 0.0
        
        # Handle compound names (e.g., "Al Fayed" vs "Alfayed")
        # Try merging adjacent tokens that start with "al", "ibn", etc.
        candidate_tokens = self._merge_compound_tokens(candidate_tokens)
        target_tokens = self._merge_compound_tokens(target_tokens)
        
        # Try to match each candidate token to best target token
        matched_pairs = []
        used_target_indices = set()
        
        for c_token in candidate_tokens:
            best_match_score = 0.0
            best_target_idx = -1
            
            for t_idx, t_token in enumerate(target_tokens):
                if t_idx in used_target_indices:
                    continue
                
                score = self._token_similarity(c_token, t_token)
                if score > best_match_score:
                    best_match_score = score
                    best_target_idx = t_idx
            
            if best_target_idx >= 0 and best_match_score > 0.3:
                matched_pairs.append(best_match_score)
                used_target_indices.add(best_target_idx)
        
        # Penalize unmatched tokens
        unmatched_penalty = abs(len(candidate_tokens) - len(target_tokens)) * 0.15
        
        if not matched_pairs:
            return 0.0
        
        # Require at least half the tokens to match
        if len(matched_pairs) < min(len(candidate_tokens), len(target_tokens)) * 0.5:
            return 0.0
        
        avg_score = sum(matched_pairs) / len(matched_pairs)
        return max(0.0, avg_score - unmatched_penalty)
    
    def _merge_compound_tokens(self, tokens: List[str]) -> List[str]:
        """Merge compound name tokens (e.g., ['al', 'fayed'] -> ['alfayed'])"""
        if len(tokens) < 2:
            return tokens
        
        merged = []
        i = 0
        while i < len(tokens):
            # Check if current token is a prefix that should be merged
            current = tokens[i].lower()
            if current in ['al', 'ibn', 'el', 'de', 'van', 'von'] and i + 1 < len(tokens):
                # Merge with next token
                merged.append(current + tokens[i + 1].lower())
                i += 2
            else:
                merged.append(tokens[i].lower())
                i += 1
        
        return merged
    
    def _token_similarity(self, token1: str, token2: str) -> float:
        """Calculate similarity between two tokens"""
        # Exact match
        if token1 == token2:
            return 1.0
        
        # Check nickname mappings
        token1_lower = token1.lower()
        token2_lower = token2.lower()
        
        # Direct nickname check
        if token1_lower in self.NICKNAME_MAP:
            if self.NICKNAME_MAP[token1_lower] == token2_lower:
                return 0.95
        if token2_lower in self.NICKNAME_MAP:
            if self.NICKNAME_MAP[token2_lower] == token1_lower:
                return 0.95
        
        # Check common variations
        for base, variants in self.COMMON_VARIATIONS.items():
            if token1_lower == base and token2_lower in variants:
                return 0.95
            if token2_lower == base and token1_lower in variants:
                return 0.95
        
        # String similarity
        similarity = SequenceMatcher(None, token1_lower, token2_lower).ratio()
        
        # Boost for phonetic similarities (common transliterations)
        phonetic_similarity = self._phonetic_similarity(token1_lower, token2_lower)
        
        return max(similarity, phonetic_similarity)
    
    def _phonetic_similarity(self, token1: str, token2: str) -> float:
        """Check phonetic similarities (transliterations, common variations)"""
        # Common transliteration patterns
        transliterations = {
            'v': ['ff', 'f'],
            'f': ['ff', 'v'],
            'ph': ['f'],
            'c': ['k'],
            'k': ['c'],
            'y': ['i'],
            'i': ['y'],
            'ou': ['u'],
            'u': ['ou'],
        }
        
        # Check if tokens are similar after accounting for transliterations
        t1_normalized = token1
        t2_normalized = token2
        
        for char, variants in transliterations.items():
            for variant in variants:
                t1_normalized = t1_normalized.replace(variant, char)
                t2_normalized = t2_normalized.replace(variant, char)
        
        if t1_normalized == t2_normalized:
            return 0.9
        
        # Check for common suffix variations (v vs ff, ov vs off, etc.)
        if len(token1) > 3 and len(token2) > 3:
            # Check last character variations
            if token1[:-1] == token2[:-1]:
                return 0.85
            # Check last two characters (e.g., ov vs off)
            if len(token1) > 4 and len(token2) > 4:
                if token1[:-2] == token2[:-2]:
                    # Check if endings are phonetic variants
                    end1 = token1[-2:]
                    end2 = token2[-2:]
                    if (end1 in ['ov', 'of'] and end2 in ['ov', 'of', 'ff']) or \
                       (end2 in ['ov', 'of'] and end1 in ['ov', 'of', 'ff']):
                        return 0.85
        
        # Check for transpositions (e.g., tyler vs tlyer)
        if len(token1) == len(token2):
            transpositions = self._count_transpositions(token1, token2)
            if transpositions <= 2:
                return 0.8 - (transpositions * 0.1)
        
        # Check for character swaps (e.g., tyler -> tlyer)
        if len(token1) == len(token2) and len(token1) > 3:
            # Try swapping adjacent characters
            for i in range(len(token1) - 1):
                swapped = list(token1)
                swapped[i], swapped[i+1] = swapped[i+1], swapped[i]
                if ''.join(swapped) == token2:
                    return 0.85
        
        return 0.0
    
    def _count_transpositions(self, s1: str, s2: str) -> int:
        """Count character transpositions needed"""
        if len(s1) != len(s2):
            return 999
        
        mismatches = 0
        for i in range(len(s1)):
            if s1[i] != s2[i]:
                mismatches += 1
        
        return mismatches
    
    def _generate_explanation(self, candidate: str, target: str, is_match: bool, 
                             confidence: float, candidate_tokens: List[str], 
                             target_tokens: List[str]) -> str:
        """Generate human-readable explanation"""
        if is_match:
            differences = []
            
            # Check for casing differences
            if candidate.lower() != target.lower():
                differences.append("casing differences")
            
            # Check for punctuation differences
            if re.sub(r"[''-]", '', candidate.lower()) != re.sub(r"[''-]", '', target.lower()):
                differences.append("punctuation differences")
            
            # Check for spacing differences
            if ' '.join(candidate_tokens) != ' '.join(target_tokens):
                differences.append("spacing differences")
            
            # Check for nickname usage
            for c_token, t_token in zip(candidate_tokens, target_tokens):
                c_lower = c_token.lower()
                t_lower = t_token.lower()
                if c_lower in self.NICKNAME_MAP and self.NICKNAME_MAP[c_lower] == t_lower:
                    differences.append("nickname variation")
                    break
                if t_lower in self.NICKNAME_MAP and self.NICKNAME_MAP[t_lower] == c_lower:
                    differences.append("nickname variation")
                    break
            
            if differences:
                return f"Match with {', '.join(differences)}"
            else:
                return f"Close match (confidence: {confidence:.1%})"
        else:
            if confidence < 0.3:
                return "Names are significantly different"
            elif confidence < 0.5:
                return "Some similarity but not enough to match"
            else:
                return f"Similar but not matching (confidence: {confidence:.1%})"

