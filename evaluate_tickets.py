"""Evaluate ticket replies using an LLM and write results to CSV.

Usage:
  python evaluate_tickets.py --input tickets.csv --output tickets_evaluated.csv

Configure your OpenAI API key in the environment variable OPENAI_API_KEY.
"""
import csv
import os
import sys
import time
import argparse
from typing import Any, Dict, List

try:
    # Newer openai package exposes OpenAI client
    from openai import OpenAI
except Exception:
    OpenAI = None

# Optionally load .env variables for local development (python-dotenv)
try:
    from dotenv import load_dotenv
    load_dotenv()  # load variables from .env into environment if present
except Exception:
    # dotenv is optional; if not installed we continue and expect env vars to be set
    pass

PROMPT_TEMPLATE = (
    "You are a helpful evaluator.\n"
    "Given the customer support ticket and an AI-generated reply, rate the reply on two dimensions:\n"
    "1) Content (relevance, correctness, completeness) and 2) Format (clarity, structure, grammar/spelling).\n"
    "Return ONLY a single valid JSON object (no extra text) enclosed inside a ```json code block```.\n"
    "The JSON object must have these keys: content_score, content_explanation, format_score, format_explanation.\n"
    "Scores must be integers 1-5. Explanations should be 1-2 short sentences.\n"
    "Input JSON: {\"ticket\": <ticket text>, \"reply\": <reply text>}\n"
)


def call_llm(ticket: str, reply: str, max_retries: int = 3, retry_delay: float = 1.0) -> Dict[str, Any]:
    """Call the OpenAI API and return the parsed JSON response.

    Uses the installed openai package and the OPENAI_API_KEY env var.
    """

    if OpenAI is None:
        raise RuntimeError("openai package not installed. Install requirements.txt or use uv add openai")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable not set")

    # Build prompt by inserting the ticket and reply as a JSON-like input
    prompt = PROMPT_TEMPLATE + "\nInput: {\"ticket\": " + repr(ticket) + ", \"reply\": " + repr(reply) + "}"

    # Initialize the new client; it will use api_key provided here
    client = OpenAI(api_key=api_key)

    for attempt in range(1, max_retries + 1):
        try:
            # Use the new client.chat.completions API
            resp = client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o"),
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=300,
            )
            # response message content
            text = resp.choices[0].message.content.strip()
            # Try to extract JSON enclosed in a ```json ... ``` code block
            import json
            import re

            # Regex to find ```json ... ``` blocks (non-greedy)
            m = re.search(r"```json\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
            if m:
                json_text = m.group(1)
                data = json.loads(json_text)
                return data

            # If no explicit json block, try to find the first { ... } substring
            m2 = re.search(r"(\{.*?\})", text, flags=re.DOTALL)
            if m2:
                json_text = m2.group(1)
                data = json.loads(json_text)
                return data

            # As a last resort, try to parse whole text
            data = json.loads(text)
            return data
        except Exception as e:
            if attempt == max_retries:
                raise
            time.sleep(retry_delay * attempt)


def safe_int_score(val: Any) -> int:
    """Convert a value to an integer score in the range 1..5.

    If conversion fails, return the minimum score (1). Values outside the range
    are clipped to the nearest boundary.
    """
    try:
        v = int(val)
    except Exception:
        try:
            v = int(float(val))
        except Exception:
            v = 1
    if v < 1:
        v = 1
    if v > 5:
        v = 5
    return v


def evaluate_file(input_path: str, output_path: str) -> None:
    """Read input CSV, evaluate each reply with the LLM and write results.

    The input CSV must contain headers: `ticket` and `reply`. The output CSV will
    include the extra columns specified by the assignment.
    """
    rows: List[Dict[str, str]] = []
    with open(input_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        if 'ticket' not in reader.fieldnames or 'reply' not in reader.fieldnames:
            raise RuntimeError('Input CSV must have ticket and reply columns')
        for r in reader:
            rows.append(r)

    out_fields = ['ticket', 'reply', 'content_score', 'content_explanation', 'format_score', 'format_explanation']
    # Write to a temporary file first. If any LLM error occurs, delete the temp
    # file and raise so the caller knows the output was not produced.
    tmp_path = output_path + '.tmp'
    had_error = False
    try:
        with open(tmp_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=out_fields)
            writer.writeheader()
            for r in rows:
                ticket = r.get('ticket', '')
                reply = r.get('reply', '')
                if not ticket or not reply:
                    # Missing data: return minimum scores and an explanatory message
                    result: Dict[str, Any] = {
                        'ticket': ticket,
                        'reply': reply,
                        'content_score': 1,
                        'content_explanation': 'Missing ticket or reply',
                        'format_score': 1,
                        'format_explanation': 'Missing ticket or reply',
                    }
                    writer.writerow(result)
                    continue
                try:
                    resp = call_llm(ticket, reply)
                except Exception as e:
                    import traceback
                    tb = traceback.format_exc()
                    print(f"LLM evaluation error for ticket={ticket!r}: {e}", file=sys.stderr)
                    print(tb, file=sys.stderr)
                    had_error = True
                    break
                else:
                    cs = safe_int_score(resp.get('content_score', 1))
                    fs = safe_int_score(resp.get('format_score', 1))
                    ce = resp.get('content_explanation', '')
                    fe = resp.get('format_explanation', '')
                    result = {
                        'ticket': ticket,
                        'reply': reply,
                        'content_score': cs,
                        'content_explanation': ce,
                        'format_score': fs,
                        'format_explanation': fe,
                    }
                    writer.writerow(result)
    except Exception:
        # If an unexpected exception occurred while writing, ensure temp is removed
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass
        raise

    if had_error:
        # Remove the temp output file and signal failure
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass
        raise RuntimeError('LLM errors occurred; output file not created. See stderr for details')

    # No errors: replace/move temp to final path
    os.replace(tmp_path, output_path)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', '-i', default='data/tickets.csv',
                        help='Path to input CSV (default: data/tickets.csv)')
    parser.add_argument('--output', '-o', default='data/tickets_evaluated.csv',
                        help='Path to output CSV (default: data/tickets_evaluated.csv)')
    args = parser.parse_args(argv)
    evaluate_file(args.input, args.output)


if __name__ == '__main__':
    main()
