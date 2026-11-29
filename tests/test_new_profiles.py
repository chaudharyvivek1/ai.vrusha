"""The seven profiles wave 149 added, tested against a sentence each.

Wave 149 said, honestly:

> **"Seven profiles were added from linguistic knowledge, not from measured text. A profile that has
> never seen a sentence is a hypothesis."**

This file turns the hypothesis into a check. **It is not a corpus test** — one sentence per language
proves the markers *discriminate*, not that detection is accurate on real text.

**The hard cases are the pairs that share a script**: Hindi/Marathi (both Devanagari) and
Bengali/Assamese (both the Bengali block). A profile that detects Telugu is easy; one that separates
Assamese from Bengali is the actual claim.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.languages import load_registry

#: One sentence per language, written in that language. **The stopwords are what a real sentence
#: contains**, so a profile whose markers are wrong fails here.
SENTENCES = {
    "te": "ఇది ఒక తెలుగు వాక్యం మరియు ఇది పరీక్ష",
    "kn": "ಇದು ಒಂದು ಕನ್ನಡ ವಾಕ್ಯ ಮತ್ತು ಇದು ಪರೀಕ್ಷೆ",
    "ml": "ഇത് ഒരു മലയാളം വാക്യമാണ് എന്ന് ഇത് പരീക്ഷണം",
    "gu": "આ એક ગુજરાતી વાક્ય છે અને આ પરીક્ષણ છે",
    "pa": "ਇਹ ਇੱਕ ਪੰਜਾਬੀ ਵਾਕ ਹੈ ਅਤੇ ਇਹ ਪਰਖ ਹੈ",
    "or": "ଏହା ଏକ ଓଡ଼ିଆ ବାକ୍ୟ ଏବଂ ଏହା ପରୀକ୍ଷା",
    "as": "এইটো এটা অসমীয়া বাক্য আৰু এইটো পৰীক্ষা",
}

#: The pairs that share a script. **These are the ones a profile can get wrong.**
SHARED_SCRIPT = {
    "hi": "यह एक हिंदी वाक्य है और यह परीक्षण है",
    "mr": "हे एक मराठी वाक्य आहे आणि ही चाचणी आहे",
    "bn": "এটি একটি বাংলা বাক্য এবং এটি পরীক্ষা",
}


@pytest.fixture(scope="module")
def registry():
    return load_registry()


@pytest.mark.parametrize("code", sorted(SENTENCES))
def test_a_sentence_in_the_language_is_detected(registry, code):
    detected, confidence = registry.detect(SENTENCES[code])
    assert detected == code, f"{code} detected as {detected}"
    assert confidence > 0.4, confidence


@pytest.mark.parametrize("code", sorted(SHARED_SCRIPT))
def test_a_shared_script_pair_is_separated(registry, code):
    """**The actual claim.** Hindi/Marathi share Devanagari, Bengali/Assamese share a block —
    a profile that cannot separate them is a profile that only knows the script."""
    detected, confidence = registry.detect(SHARED_SCRIPT[code])
    assert detected == code, f"{code} detected as {detected}"
    assert confidence > 0.4, confidence


def test_the_assamese_markers_are_not_the_bengali_ones(registry):
    """Assamese's ৰ and ৱ are what separate it from Bengali. If the two marker sets were the
    same, the pair test above could only pass by accident of ordering."""
    assamese = set(registry._by_code["as"].markers)
    bengali = set(registry._by_code["bn"].markers)
    assert assamese != bengali
    assert assamese - bengali, "Assamese has no marker Bengali lacks"


def test_every_natural_profile_has_markers_and_stopwords(registry):
    """A profile without markers cannot be detected; without stopwords it cannot be scored."""
    empty = [profile.code for profile in registry._by_code.values()
             if profile.kind == "natural" and (not profile.markers or not profile.stopwords)]
    assert not empty, empty


def test_the_module_states_that_one_sentence_is_not_a_corpus(registry):
    """**The limit, in the file itself** — this proves the markers discriminate, not that detection
    is accurate on real text."""
    source = open(os.path.join(ROOT, "tests", "test_new_profiles.py"), encoding="utf-8").read()
    assert "not a corpus test" in source
