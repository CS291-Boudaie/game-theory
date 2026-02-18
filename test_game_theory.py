import unittest
import signal
import os
import random
from parameterized import parameterized
from game_theory import Game

class TimeoutException(Exception):
    pass

# inspired by https://stackoverflow.com/a/49567288/3946214 - chatgpt added windows
class test_timeout:
    """
    Cross-platform timeout context manager.

    - On Unix/macOS: uses signal.alarm (fast, reliable).
    - On Windows: runs the test body in a separate thread and fails if it exceeds time.
    """

    def __init__(self, seconds, error_message=None):
        self.seconds = seconds
        self.error_message = error_message or f"test timed out after {seconds}s."
        self._use_signals = hasattr(signal, "SIGALRM") and os.name != "nt"

        # Windows/thread fallback
        self._thread = None
        self._exc = None

    # ---------- Unix/macOS implementation ----------
    def _handle_timeout(self, signum, frame):
        raise TimeoutException(self.error_message)

    # ---------- Windows/thread implementation ----------
    def _thread_runner(self, fn):
        try:
            fn()
        except BaseException as e:
            self._exc = e

    def run(self, fn):
        """
        Use this ONLY on Windows (or when signals not available).
        Example:

        with test_timeout(1) as t:
            t.run(lambda: do_something())
        """
        self._thread = threading.Thread(target=self._thread_runner, args=(fn,), daemon=True)
        self._thread.start()
        self._thread.join(self.seconds)

        if self._thread.is_alive():
            raise TimeoutException(self.error_message)

        if self._exc is not None:
            raise self._exc

    # ---------- Context manager API ----------
    def __enter__(self):
        if self._use_signals:
            signal.signal(signal.SIGALRM, self._handle_timeout)
            signal.alarm(self.seconds)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._use_signals:
            signal.alarm(0)
        # don't suppress exceptions
        return False


GAMES = {
	'prisoners_dilemma': {
		'game': Game(
			['silent', 'defect'],
			[
				[(-1, -1), (-12, 0)],
				[(0, -12), (-8, -8)]
			]
		),
		'dominated_strategies': [['silent'], ['silent']],
		'dominant_strategies': [['defect'], ['defect']],
		'pure_nash_equilibria': [('defect', 'defect')],
		'mixed_nash_equilibrium': None,
	},
	'stag_hunt': {
		'game': Game(
			['stag', 'hare'],
			[
				[(3, 3), (0, 2)],
				[(2, 0), (1, 1)]
			]
		),
		'dominated_strategies': [[], []],
		'dominant_strategies': [['stag', 'hare'], ['stag', 'hare']],
		'pure_nash_equilibria': [('stag', 'stag'), ('hare', 'hare')],
		'mixed_nash_equilibrium': [[0.5, 0.5], [0.5, 0.5]],
	},
	'stoplight': {
		'game': Game(
			['go', 'stop'],
			[
				[(-5, -5), (1, 0)],
				[(0, 1), (-1, -1)]
			]
		),
		'dominated_strategies': [[], []],
		'dominant_strategies': [['go', 'stop'], ['go', 'stop']],
		'pure_nash_equilibria': [('go', 'stop'), ('stop', 'go')],
		'mixed_nash_equilibrium': [[2/7, 5/7], [2/7, 5/7]],
	},
	'war': {
		'game': Game(
			['pass', '1', '2', '3'],
			[
				[(0,0),(0,0),(0,0),(0,0)],
				[(0,0),(0,0),(-1,1),(-1,1)],
				[(0,0),(1,-1),(0,0),(-1,1)],
				[(0,0),(1,-1),(1,-1),(0,0)],
			]
		),
		'dominated_strategies': [['pass', '1', '2'], ['pass', '1', '2']],
		'dominant_strategies': None,
		'pure_nash_equilibria': [('pass', 'pass'), ('pass', '3'), ('3', 'pass'), ('3', '3')],
	},
	'matching_pennies': {
		'game': Game(
			['heads', 'tails'],
			[
				[(1,-1),(-1,1)],
				[(-1,1), (1, -1)],
			]
		),
		'dominated_strategies': [[], []],
		'dominant_strategies': None,
		'pure_nash_equilibria': [],
		'mixed_nash_equilibrium': [[0.5, 0.5], [0.5, 0.5]],
	},
	'weighted_matching_pennies': {
		'game': Game(
			['heads', 'tails'],
			[
				[(3,-3),(-2,2)],
				[(-1,1), (0, 0)],
			]
		),
		'dominated_strategies': [[], []],
		'dominant_strategies': None,
		'pure_nash_equilibria': [],
		'mixed_nash_equilibrium': [[1/6, 5/6], [1/3, 2/3]],
	},
	'battle_of_the_sexes': {
		'game': Game(
			['opera', 'football'],
			[
				[(1, 2), (0, 0)],
				[(0, 0), (2, 1)]
			]
		),
		'dominated_strategies': [[], []],
		'dominant_strategies': [['opera', 'football'], ['opera', 'football']],
		'pure_nash_equilibria': [('opera', 'opera'), ('football', 'football')],
		'mixed_nash_equilibrium': [[1/3, 2/3], [2/3, 1/3]],
	},
}


def _to_params(*fields):
	return [(name, *[GAMES[name][f] for f in fields]) for name in GAMES]

def _to_params_2x2(*fields):
	return [(name, *[GAMES[name][f] for f in fields]) for name in GAMES
		if len(GAMES[name]['game'].moves[Game.PLAYER1]) == 2
		and len(GAMES[name]['game'].moves[Game.PLAYER2]) == 2]


class TestGameTheory(unittest.TestCase):

	@parameterized.expand(_to_params('game'))
	def test_get_all_moves(self, name, game):
		moves = list(game.get_all_moves())
		self.assertTrue(len(moves) > 0)
		for m in moves:
			self.assertEqual(len(m), 2)

	@parameterized.expand(_to_params('game'))
	def test_get_strategy_payoff(self, name, game):
		for p1_move in game.moves[Game.PLAYER1]:
			for p2_move in game.moves[Game.PLAYER2]:
				payoff = game.get_strategy_payoff(p1_move, p2_move)
				self.assertEqual(len(payoff), 2)

	@parameterized.expand(_to_params('game', 'dominated_strategies'))
	def test_strictly_dominated(self, name, game, expected):
		self.assertEqual(game.get_strictly_dominated_strategies(), expected)

	@parameterized.expand(_to_params('game', 'dominant_strategies'))
	def test_iesds(self, name, game, expected):
		if expected is None:
			return
		self.assertEqual(game.get_surviving_strategies_iesds(), expected)

	@parameterized.expand(_to_params('game', 'pure_nash_equilibria'))
	def test_pure_nash_equilibria(self, name, game, expected):
		self.assertEqual(game.get_pure_nash_equilibria(), expected)

	@parameterized.expand(_to_params('game', 'pure_nash_equilibria'))
	def test_pure_nash_equilibria_best_response(self, name, game, expected):
		self.assertEqual(game.get_pure_nash_equilibrium_best_response_method(), expected)

	@parameterized.expand(_to_params_2x2('game', 'mixed_nash_equilibrium'))
	def test_mixed_nash_equilibrium_2x2(self, name, game, expected):
		result = game.get_mixed_nash_equilibrium_2x2()
		if expected is None:
			self.assertIsNone(result)
		else:
			for i in range(2):
				for j in range(2):
					self.assertAlmostEqual(result[i][j], expected[i][j], places=7)

	def test_best_response_performance(self):
		n = 200
		moves = [f'm{i}' for i in range(n)]
		random.seed(42)
		payoffs = [
			[(random.randint(-10, 10), random.randint(-10, 10)) for _ in range(n)]
			for _ in range(n)
		]
		game = Game([moves, moves], payoffs)
		with test_timeout(2):
			result = game.get_pure_nash_equilibrium_best_response_method()
			self.assertIsInstance(result, list)

	# --- get_payoff tests ---

	def test_get_payoff_pure_strategies(self):
		"""Pure strategy payoffs should match get_strategy_payoff."""
		game = GAMES['prisoners_dilemma']['game']
		# both defect
		self.assertEqual(game.calculate_expected_payoff([0, 1], [0, 1]), (-8, -8))
		# both silent
		self.assertEqual(game.calculate_expected_payoff([1, 0], [1, 0]), (-1, -1))
		# p1 defects, p2 silent
		self.assertEqual(game.calculate_expected_payoff([0, 1], [1, 0]), (0, -12))

	def test_get_payoff_uniform_mix(self):
		"""50/50 mix in matching pennies should give 0,0."""
		game = GAMES['matching_pennies']['game']
		p1, p2 = game.calculate_expected_payoff([0.5, 0.5], [0.5, 0.5])
		self.assertAlmostEqual(p1, 0)
		self.assertAlmostEqual(p2, 0)

	def test_get_payoff_mixed_nash_equilibrium(self):
		"""Payoff at mixed NE should equal the expected utility from the indifference condition."""
		expected_payoffs = {
			# stag hunt: EU = 0.5*0.5*3 + 0.5*0.5*0 + 0.5*0.5*2 + 0.5*0.5*1 = 1.5
			'stag_hunt': (1.5, 1.5),
			# matching pennies: both indifferent at 0
			'matching_pennies': (0, 0),
			# battle of the sexes: p1 plays 1/3,2/3 p2 plays 2/3,1/3
			# EU_p1 = 1/3*2/3*1 + 1/3*1/3*0 + 2/3*2/3*0 + 2/3*1/3*2 = 2/9 + 4/9 = 2/3
			# EU_p2 = 1/3*2/3*2 + 1/3*1/3*0 + 2/3*2/3*0 + 2/3*1/3*1 = 4/9 + 2/9 = 2/3
			'battle_of_the_sexes': (2/3, 2/3),
		}
		for name, expected in expected_payoffs.items():
			game = GAMES[name]['game']
			mix = game.get_mixed_nash_equilibrium_2x2()
			result = game.calculate_expected_payoff(mix[0], mix[1])
			self.assertAlmostEqual(result[0], expected[0], places=7, msg=f'{name} p1')
			self.assertAlmostEqual(result[1], expected[1], places=7, msg=f'{name} p2')

if __name__ == '__main__':
	unittest.main()
