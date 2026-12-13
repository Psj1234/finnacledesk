"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff ID patterns (E followed by digits, case-insensitive)
    found_ids = re.findall(r'\bE\d+\b', text, re.IGNORECASE)
    
    # Normalize to uppercase for comparison
    asker_normalized = asker_id.upper()
    
    # Check if any found ID differs from the asker's ID
    for found_id in found_ids:
        if found_id.upper() != asker_normalized:
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
