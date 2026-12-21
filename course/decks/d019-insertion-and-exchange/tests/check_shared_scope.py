"""Require an actual full standard D019 report; no historical coverage allowance."""
import json
import sys
from collections import Counter
from pathlib import Path

DECK = 'd019-insertion-and-exchange'
STATES = {8: 5, 22: 6}
VIEWPORTS = ('1280x720', '1440x900')


def validate_report(report, exit_code):
    browser = report.get('browser', {})
    decks = report.get('decks', [])
    if (exit_code != 0 or report.get('status') != 'pass'
            or report.get('mode') != 'full' or browser.get('status') != 'pass'
            or browser.get('scope') != 'full'):
        raise ValueError('Full standard D019 checker did not pass')
    if len(decks) != 1 or decks[0].get('deck') != DECK:
        raise ValueError('Expected D019-only standard report')
    for checks in (report.get('contextChecks'), decks[0].get('checks'), browser.get('checks')):
        if not checks or any(check.get('status') != 'pass' for check in checks):
            raise ValueError('Missing or non-passing standard evidence')
    # A vacuous pass on a missing player or truncated sequence is insufficient.
    for page, total in STATES.items():
        expected = Counter({f'player-1/step-{i+1}': 1 for i in range(total)})
        expected.update({'player-1/back-forward': 2, 'player-1/reset': 1})
        for viewport in VIEWPORTS:
            for kind in ('step-state', 'projection-layout'):
                actual = Counter(c['state'] for c in browser['checks']
                                 if c.get('deck') == DECK and c.get('page') == page
                                 and c.get('viewport') == viewport and c.get('check') == kind
                                 and c.get('state', '').startswith('player-'))
                if actual != expected:
                    raise ValueError(f'Incomplete {kind}: page {page}, {viewport}: {actual}')


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: check_shared_scope.py <report.json> <checker_exit_code>')
    report = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    try:
        validate_report(report, int(sys.argv[2]))
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    print('PASS: full standard D019 browser checks, both players and all required states')


if __name__ == '__main__':
    main()
