"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.

class GetMyExpenseClaimsInput(BaseModel):
    """Empty input model: this tool takes no parameters, so the AI model cannot specify an employee."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON list of the authenticated employee's own expense claims,
    newest first (sorted by submitted_on date). Each claim has these fields:
    - claim_id: claim reference (e.g. EXP-0033)
    - employee_id: who submitted the claim (always the asker)
    - expense_date: when the expense occurred (YYYY-MM-DD format)
    - vendor: where the money was spent
    - category: expense type (meal, local_conveyance, client_entertainment, etc.)
    - amount: amount in rupees (integer, no currency symbol)
    - status: approved, pending, or rejected
    - decided_by: who approved/rejected (empty string if still pending)
    - submitted_on: when the claim was submitted (YYYY-MM-DD format)
    
    Returns only claims for the authenticated employee. An employee with no claims gets an empty list.
    """
    # Read who is asking from the request metadata (set by the system, not the model)
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    if asker_id is None:
        raise ValueError("No asker_id found in request metadata: authentication required")
    
    # Load all claims from CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    all_claims = []
    
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert amount to integer
            row["amount"] = int(row["amount"])
            all_claims.append(row)
    
    # Filter to only the asker's claims
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Sort by submitted_on descending (newest first)
    my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    return json.dumps(my_claims, ensure_ascii=False)
