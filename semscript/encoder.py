"""
encoder.py — English text → SemScript compact notation.

Uses spaCy (en_core_web_sm) for NLP processing.
"""

from __future__ import annotations

import re
from typing import Optional

# ---------------------------------------------------------------------------
# spaCy lazy load
# ---------------------------------------------------------------------------
_nlp = None


def _get_nlp():
    global _nlp
    if _nlp is None:
        import spacy  # noqa: PLC0415

        try:
            _nlp = spacy.load("en_core_web_sm")
        except OSError as exc:
            raise RuntimeError(
                "spaCy model 'en_core_web_sm' not found. "
                "Run: python -m spacy download en_core_web_sm"
            ) from exc
    return _nlp


# ---------------------------------------------------------------------------
# Entity-tag mapping
# ---------------------------------------------------------------------------
SPACY_TO_SS: dict[str, str] = {
    "PERSON": "PERSON",
    "ORG": "ORG",
    "GPE": "LOC",
    "LOC": "LOC",
    "FAC": "LOC",
    "DATE": "DATE",
    "TIME": "DATE",
    "CARDINAL": "NUM",
    "ORDINAL": "NUM",
    "MONEY": "NUM",
    "PERCENT": "NUM",
    "QUANTITY": "NUM",
}

# ---------------------------------------------------------------------------
# Vocabulary patterns
# ---------------------------------------------------------------------------
CAUSAL_PHRASES = re.compile(
    r"\b(because|therefore|thus|hence|consequently|as a result|"
    r"causes?|leads? to|results? in|due to|owing to)\b",
    re.IGNORECASE,
)

CONTRAST_PHRASES = re.compile(
    r"\b(but|however|although|though|yet|nevertheless|"
    r"whereas|while|despite|in contrast|on the other hand)\b",
    re.IGNORECASE,
)

INCREASE_LEMMAS = {
    "increase", "rise", "raise", "grow", "boost", "surge", "climb",
    "improve", "enhance", "amplify", "elevate", "heighten", "accelerate",
    "expand", "strengthen", "spike",
}

DECREASE_LEMMAS = {
    "decrease", "fall", "drop", "reduce", "lower", "decline", "diminish",
    "shrink", "cut", "suppress", "inhibit", "lessen", "weaken", "slow",
    "restrict", "limit", "minimise", "minimize", "curb",
}

ARTICLES_RE = re.compile(r"^(the|a|an)\s+", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _clean_entity_text(text: str) -> str:
    """Strip leading articles from entity text before tagging."""
    return ARTICLES_RE.sub("", text).strip()


def _abbreviate(token_text: str) -> str:
    """Lowercase and strip punctuation from a token."""
    return token_text.lower().strip(".,;:!?\"'")


def _tag_entity(text: str, label: str) -> str:
    """Return TAG=dot.notation."""
    tag = SPACY_TO_SS.get(label, label)
    clean = _clean_entity_text(text)
    abbrev = re.sub(r"\s+", ".", clean)
    return f"{tag}={abbrev}"


def _get_scalar_op(token) -> Optional[str]:
    """Return ↑ or ↓ if token lemma matches scalar vocabulary."""
    lemma = token.lemma_.lower()
    if lemma in INCREASE_LEMMAS:
        return "↑"
    if lemma in DECREASE_LEMMAS:
        return "↓"
    return None


def _subj_str(tok, doc) -> str:
    """Return entity-tagged or abbreviated string for a subject token."""
    ent = next((e for e in doc.ents if e.start <= tok.i < e.end), None)
    if ent:
        return _tag_entity(ent.text, ent.label_)
    return _abbreviate(tok.text)


def _obj_str(tok, doc) -> str:
    """Return entity-tagged or abbreviated string for an object token."""
    ent = next((e for e in doc.ents if e.start <= tok.i < e.end), None)
    if ent:
        return _tag_entity(ent.text, ent.label_)
    # Collect compound modifiers
    mods = [
        _abbreviate(c.text) for c in tok.lefts
        if c.dep_ in ("compound", "amod", "nn") and c.pos_ not in ("DET",)
    ]
    base = _abbreviate(tok.text)
    if mods:
        return ".".join(mods + [base])
    return base


def _context_str(verb_tok) -> Optional[str]:
    """
    Extract prepositional or adverbial context from a verb's right children.
    Returns a compact [ctx] string or None.
    """
    parts: list[str] = []
    for child in verb_tok.rights:
        if child.dep_ in ("prep", "advmod", "npadvmod"):
            tokens = [
                t for t in child.subtree
                if t.pos_ not in ("DET", "ADP") and t.dep_ not in ("punct",)
            ]
            if tokens:
                ctx = ".".join(_abbreviate(t.text) for t in tokens)
                if ctx:
                    parts.append(ctx)
    return parts[0] if parts else None


def _detect_temporal(doc) -> str:
    """Infer temporal context from tense markers."""
    for t in doc:
        # Modal auxiliaries for future
        if t.tag_ == "MD" and t.text.lower() in ("will", "shall"):
            return "[T+1]"
        if t.lemma_.lower() in ("will", "shall", "going") and t.pos_ in ("AUX", "VERB"):
            return "[T+1]"
    # Past tense verbs
    for t in doc:
        if t.tag_ in ("VBD",):  # simple past
            return "[T-1]"
        if t.tag_ == "VBN" and any(
            c.tag_ == "VBD" or c.lemma_ in ("have", "has", "had")
            for c in t.head.children
        ):
            return "[T-1]"
    return "[T0]"


def _encode_clause(verb_tok, doc, is_passive: bool = False) -> Optional[str]:
    """
    Build a SemScript expression for a single clause verb.

    Handles:
    - Active: subj → verb → obj
    - Scalar: subj → obj↑/↓ [context]
    - Passive: obj ← verb [subj?]
    - Intransitive with scalar: subj↑/↓
    """
    # Subject: nsubj or nsubjpass
    subj_deps = ("nsubj", "nsubjpass", "csubj")
    subjects = [t for t in verb_tok.lefts if t.dep_ in subj_deps]

    # Object: direct object or various complements
    obj_deps = ("dobj", "attr", "acomp", "xcomp")
    objects = [t for t in verb_tok.rights if t.dep_ in obj_deps]

    scalar = _get_scalar_op(verb_tok)

    # Passive check — look for auxpass children
    passive = is_passive or any(
        c.dep_ == "auxpass" for c in verb_tok.children
    )

    # --- Case 1: intransitive scalar (prices rise) ---
    if subjects and scalar and not objects:
        subj = _subj_str(subjects[0], doc)
        ctx = _context_str(verb_tok)
        result = f"{subj}{scalar}"
        if ctx:
            result += f"[{ctx}]"
        return result

    # --- Case 2: transitive scalar (exercise reduces inflammation) ---
    if subjects and scalar and objects:
        subj = _subj_str(subjects[0], doc)
        obj = _obj_str(objects[0], doc)
        ctx = _context_str(verb_tok)
        result = f"{subj}→{obj}{scalar}"
        if ctx:
            result += f"[{ctx}]"
        return result

    # --- Case 3: passive (project will be completed) ---
    if passive and subjects:
        subj = _subj_str(subjects[0], doc)
        # In passive: grammatical subject is logical object
        verb_lemma = verb_tok.lemma_.lower()
        ctx = _context_str(verb_tok)
        # Express as: logical_actor→verb→logical_patient
        # We don't always know the actor; express as subj←verb
        result = f"{subj}←{verb_lemma}"
        if ctx:
            result += f"[{ctx}]"
        return result

    # --- Case 4: standard transitive (X causes Y) ---
    if subjects and objects:
        subj = _subj_str(subjects[0], doc)
        obj = _obj_str(objects[0], doc)
        verb_lemma = verb_tok.lemma_.lower()
        ctx = _context_str(verb_tok)

        # Use → for causal verbs
        causal_lemmas = {
            "cause", "lead", "result", "trigger", "produce", "generate",
            "create", "force", "make", "prompt",
        }
        if verb_lemma in causal_lemmas:
            result = f"{subj}→{obj}"
        else:
            result = f"{subj}→{verb_lemma}→{obj}"

        if ctx:
            result += f"[{ctx}]"
        return result

    # --- Case 5: subject + complement (is beneficial) ---
    if subjects and not objects:
        subj = _subj_str(subjects[0], doc)
        verb_lemma = verb_tok.lemma_.lower()
        return f"{subj}.{verb_lemma}"

    return None


def _detect_contrast_conj(doc) -> bool:
    """Return True if sentence has a contrastive conjunction (but/however)."""
    for t in doc:
        if t.dep_ == "cc" and t.text.lower() in ("but", "yet", "however"):
            return True
        if t.dep_ == "mark" and t.text.lower() in ("although", "though", "whereas", "while"):
            return True
    return False


def _detect_causal_conj(doc) -> bool:
    """Return True if sentence has a causal connective."""
    causal_markers = {"because", "since", "therefore", "thus", "hence", "so"}
    for t in doc:
        if t.text.lower() in causal_markers and t.dep_ in ("mark", "advmod", "cc"):
            return True
    return False


def _process_doc(doc) -> str:
    """
    Main encoding pipeline.
    """
    # Find clause-bearing verbs in order
    clause_verbs = [
        t for t in doc
        if t.pos_ in ("VERB", "AUX") and t.dep_ in (
            "ROOT", "ccomp", "relcl", "advcl", "xcomp", "conj"
        )
        and not (t.pos_ == "AUX" and t.dep_ != "ROOT")
    ]

    if not clause_verbs:
        # Surface fallback
        text = doc.text
        text = CAUSAL_PHRASES.sub(":", text)
        text = CONTRAST_PHRASES.sub("~", text)
        # Strip articles
        text = re.sub(r"\b(a|an|the)\b\s*", "", text, flags=re.IGNORECASE)
        return re.sub(r"\s{2,}", " ", text).strip()

    clause_strings: list[str] = []
    for verb in clause_verbs:
        triple = _encode_clause(verb, doc)
        if triple:
            clause_strings.append(triple)

    if not clause_strings:
        # Surface fallback
        text = doc.text
        text = CAUSAL_PHRASES.sub(":", text)
        text = CONTRAST_PHRASES.sub("~", text)
        text = re.sub(r"\b(a|an|the)\b\s*", "", text, flags=re.IGNORECASE)
        return re.sub(r"\s{2,}", " ", text).strip()

    if len(clause_strings) == 1:
        return clause_strings[0]

    # Determine stitching operator
    has_contrast = _detect_contrast_conj(doc)
    has_causal = _detect_causal_conj(doc)

    if has_contrast and len(clause_strings) >= 2:
        return f"{clause_strings[0]}~{clause_strings[1]}"
    elif has_causal and len(clause_strings) >= 2:
        return f"{clause_strings[0]}: {clause_strings[1]}"
    else:
        return "; ".join(clause_strings)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def encode(text: str, use_ollama: bool = False) -> str:
    """
    Encode English text into SemScript compact notation.

    Parameters
    ----------
    text:
        Input English sentence or paragraph.
    use_ollama:
        If True, send the rule-based result to the semscript-deepseek model
        at http://172.18.0.1:11434 for LLM-based refinement.

    Returns
    -------
    str
        SemScript-encoded string.
    """
    if not text or not text.strip():
        return ""

    nlp = _get_nlp()
    doc = nlp(text.strip())

    temporal = _detect_temporal(doc)
    result = _process_doc(doc)

    if temporal != "[T0]":
        result = f"{temporal} {result}"

    result = re.sub(r"\s{2,}", " ", result).strip()

    if use_ollama:
        from semscript.ollama_client import validate  # noqa: PLC0415
        result = validate(result)

    return result
