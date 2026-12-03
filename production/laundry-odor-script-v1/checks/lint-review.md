# Raw lint review
Dialogue-format exception: short speakerturns intentionally below30-word paragraphminimum; do not pad comedy. Approvedhook retained even if keywordheuristic low. These scores are not audience retention evidence. No audio timing measured. Any punctuation/namesfindings are checked editorially against pronounceability, not addressed by changing factualmeaning.

{
  "words": 826,
  "warnings": [],
  "non_paragraph_errors": [
    "opening scores 40 on hookscore.py (need 60): 'Same wash. Same detergent. Why does only THIS shirt stink?'"
  ],
  "top_two_hooks": [
    {
      "hook": "Same wash. Same detergent. Why does only THIS shirt stink?",
      "properties": {
        "SPECIFICITY": 52,
        "ADDRESS": 26,
        "STAKES": 22,
        "CURIOSITY": 59,
        "BREVITY": 100
      },
      "verdict": 40,
      "band": "WEAK",
      "formula": "The Question"
    },
    {
      "hook": "The washer finished. Why does this shirt still smell dirty?",
      "properties": {
        "SPECIFICITY": 40,
        "ADDRESS": 26,
        "STAKES": 22,
        "CURIOSITY": 59,
        "BREVITY": 100
      },
      "verdict": 38,
      "band": "WEAK",
      "formula": "The Question"
    }
  ]
}
