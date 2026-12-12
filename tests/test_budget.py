"""Offline integration test: play three positions through the engine's JSON transport."""
import io
import json
import os
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

ENGINE = Path(__file__).resolve().parents[1] / 'main.py'


class BudgetTest(unittest.TestCase):
    def test_budget_applies_to_the_whole_turn(self):
        opening = {
            'game': 1, 'status': 'your_move',
            'position': 'b' * 12 + '.' * 8 + 'w' * 12 + ' b',
            'legal_moves': 'a3b4 c3b4 c3d4 e3d4 e3f4 g3f4 g3h4'.split()
        }
        white = dict(opening, game=2, position=opening['position'][:-1] + 'w',
                     legal_moves='b6a5 b6c5 d6c5 d6e5 f6e5 f6g5 h6g5'.split())
        # The last position has exactly one legal capture.
        capture = {
            'game': 3, 'status': 'your_move',
            'position': '.' * 8 + 'b' + '.' * 3 + 'w' + '.' * 19 + ' b',
            'legal_moves': ['a3c5']
        }
        def responses():
            for position in [opening, white, capture]:
                yield position
                yield dict(game=position['game'], status='over', outcome='win', reason='test')
            yield dict(status='done', wins=3, draws=0, losses=0)

        replies = responses()
        moves, nodes = [], []

        def serve(request):
            if request.full_url == 'http://game.test/move':
                moves.append(json.loads(request.data)['move'])
            else:
                self.assertEqual(request.full_url, 'http://game.test/game')
            return io.BytesIO(json.dumps(next(replies)).encode())

        def count(frame, event, arg):
            if event != 'call' or frame.f_code.co_filename != str(ENGINE):
                return
            if frame.f_code.co_name == 'D':
                nodes.append(0)
            elif frame.f_code.co_name == 'R':
                nodes[-1] += 1

        with patch.dict(os.environ, {'MAKEFUN_ENV_URL': 'http://game.test'}), \
                patch('urllib.request.urlopen', side_effect=serve):
            previous = sys.getprofile()
            try:
                sys.setprofile(count)
                runpy.run_path(str(ENGINE), run_name='__main__')
            finally:
                sys.setprofile(previous)

        self.assertEqual(len(moves), 3)
        self.assertIn(moves[0], opening['legal_moves'])
        self.assertIn(moves[1], white['legal_moves'])
        self.assertEqual(moves[2], 'a3c5')
        self.assertEqual(len(nodes), 3)
        for count in nodes[:2]:
            self.assertGreater(count, 1)  # Each non-forced turn gets a fresh budget.
            self.assertLessEqual(count, 4001)  # Final call aborts before expansion.
        self.assertEqual(nodes[2], 0)


if __name__ == '__main__':
    unittest.main()
