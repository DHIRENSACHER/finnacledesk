"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern: word boundary, E or e, exactly 3 digits, word boundary
STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is different from the asker's ID
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "Access not permitted",
                "reason": "You can only view your own expense information. For questions about another employee's data, please contact the Finance team."
            }
    
    # No different IDs found (empty list, or only asker's own ID)
    return None
