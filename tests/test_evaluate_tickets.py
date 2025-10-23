import csv
import os
import tempfile
from typing import List, Dict
from unittest import mock
import pytest

import importlib.util
import sys

# Load evaluate_tickets.py from the project root directory
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
spec = importlib.util.spec_from_file_location('evaluate_tickets', os.path.join(root, 'evaluate_tickets.py'))
evaluate_tickets = importlib.util.module_from_spec(spec)
sys.modules['evaluate_tickets'] = evaluate_tickets
spec.loader.exec_module(evaluate_tickets)


def make_csv(path: str, rows: List[Dict[str, str]]) -> None:
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['ticket','reply'])
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def read_csv(path: str) -> List[Dict[str, str]]:
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def test_evaluate_file_success(tmp_path):
    inp = tmp_path / 'tickets.csv'
    out = tmp_path / 'tickets_evaluated.csv'
    rows = [
        {'ticket': 'My internet is down', 'reply': 'Please restart your router.'},
    ]
    make_csv(inp, rows)

    fake_resp = {
        'content_score': 4,
        'content_explanation': 'Relevant and mostly correct.',
        'format_score': 5,
        'format_explanation': 'Clear and well-formatted.'
    }

    with mock.patch.object(evaluate_tickets, 'call_llm', return_value=fake_resp):
        evaluate_tickets.evaluate_file(str(inp), str(out))

    result = read_csv(out)
    assert len(result) == 1
    r = result[0]
    assert r['content_score'] == '4'
    assert 'Relevant' in r['content_explanation']
    assert r['format_score'] == '5'


def test_evaluate_file_missing_and_llm_error(tmp_path):
    inp = tmp_path / 'tickets.csv'
    out = tmp_path / 'tickets_evaluated.csv'
    rows = [
        {'ticket': '', 'reply': 'Some reply'},
        {'ticket': 'Ok', 'reply': 'Ok'},
    ]
    make_csv(inp, rows)

    def raise_error(ticket, reply):
        raise RuntimeError('api down')

    # When LLM raises, evaluate_file should raise and not create the output file
    with mock.patch.object(evaluate_tickets, 'call_llm', side_effect=raise_error):
        with pytest.raises(RuntimeError):
            evaluate_tickets.evaluate_file(str(inp), str(out))

    assert not out.exists()
