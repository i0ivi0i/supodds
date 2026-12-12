"""Predictions can only use observations that have already settled."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines import common


@pytest.mark.parametrize('changes,expected', [
    ({}, True),
    ({'result_available_at': '2026-01-01T10:00:00.001Z'}, False),
    ({'result_available_at': '2026-01-01 15:59'}, False),
    ({'result_available_at': None}, False),
    ({'known_answer_replay': 'true'}, False),
    ({'kickoff_at': None}, False),
    ({'kickoff_at': '2026-01-01 18:01'}, False),
    ({'cutoff_time': '2026-01-01 16:00'}, False),
    ({'cutoff_time': '2026-01-01'}, False),
    ({'evidence_cutoff_at': '2026-01-01T07:00:00Z'}, True),
    ({'evidence_cutoff_at': '2026-01-01T07:01:00Z'}, False),
])
def test_history_clock(changes, expected):
    row = {'cutoff_time': '2026-01-01 15:00', 'kickoff_at': '2026-01-01 16:00',
           'result_available_at': '2026-01-01 18:00', **changes}
    assert common.history_visible(row, common.parse_timestamp('2026-01-01T13:00:00Z')) is expected


def test_first_settlement_observation_uses_instants_and_ignores_replay():
    base = {'match_id': '1', 'kickoff_at': '2026-01-02T08:00Z'}
    old = dict(base, result_available_at='2026-01-02T18:00+08:00')
    later = dict(base, result_available_at='2026-01-02T11:00Z')
    invalid = dict(base, result_available_at='2026-01-02T07:00Z')
    replay = dict(base, result_available_at='2026-01-02T09:00Z', known_answer_replay=True)
    assert common.first_result_times([later, invalid], [replay, old, {}, base]) == {'1': old['result_available_at']}
