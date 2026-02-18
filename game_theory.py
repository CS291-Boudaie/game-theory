import itertools
import copy

class Game:
	SAME = 'same_moves'   # Constant for letting the class know 
	PLAYER1 = 0
	PLAYER2 = 1
	def __init__(self, moves, payoffs):
		"""
		Initialize a two-player normal-form game.

		Args:
			moves: The available actions for each player. Can be provided in two formats:
				- 1D list: e.g. ['rock', 'paper', 'scissors']
				  Both players share the same move set.
				- 2D list: e.g. [['go', 'stop'], ['left', 'right']]
				  moves[0] = player 1's moves, moves[1] = player 2's moves.

			payoffs: A matrix (list of lists) of size |P1_moves| x |P2_moves|.
				payoffs[i][j] is a tuple (p1_payoff, p2_payoff) representing the
				outcome when Player 1 plays their i-th move and Player 2 plays
				their j-th move.

		Example (Prisoner's Dilemma):
			Game(
				['silent', 'defect'],
				[
					[(-1, -1), (-12, 0)],   # P1 plays 'silent'
					[(0, -12), (-8, -8)]     # P1 plays 'defect'
				]
			)
			Here payoffs[0][1] = (-12, 0) means: P1 plays 'silent', P2 plays
			'defect' → P1 gets -12, P2 gets 0.
		"""
		if moves and type(moves[0]) == list:
			self.moves = [copy.copy(moves[0]), copy.copy(moves[1])]
		else:
			self.moves = [copy.copy(moves), copy.copy(moves)]
		self.payoffs = payoffs

	def get_all_moves(self):
		"""
		Return an iterator over all possible move pairs (p1_move, p2_move).

		Yields every combination of a Player 1 move with a Player 2 move.

		Returns:
			Iterator of tuples (p1_move, p2_move).

		Example:
			If moves are ['rock', 'paper'] for both players, yields:
			('rock','rock'), ('rock','paper'), ('paper','rock'), ('paper','paper')
		"""
		return itertools.product(self.moves[Game.PLAYER1], self.moves[Game.PLAYER2])

	def get_strategy_payoff(self, player1_move, player2_move):
		"""
		Look up the payoff tuple for a specific pair of pure moves.

		Args:
			player1_move: A move name from Player 1's move list.
			player2_move: A move name from Player 2's move list.

		Returns:
			A tuple (p1_payoff, p2_payoff) from the payoff matrix.

		Example:
			game.get_strategy_payoff('silent', 'defect')  →  (-12, 0)
		"""
		r = self.get_move_index(Game.PLAYER1, player1_move)
		c = self.get_move_index(Game.PLAYER2, player2_move)
		return self.payoffs[r][c]

	def get_move_index(self, player, move):
		"""
		Return the index of a move in the given player's move list.

		Args:
			player: Game.PLAYER1 (0) or Game.PLAYER2 (1).
			move:   A move name string.

		Returns:
			int index into self.moves[player].
		"""
		return self.moves[player].index(move)

	def get_strictly_dominated_strategies(self, ignore=None, return_after_first=False):
		"""
		Find all strictly dominated strategies for both players.

		A strategy S is strictly dominated if there exists another strategy S'
		such that S' gives a STRICTLY better payoff than S against EVERY possible
		opponent move. "Strictly" means S' must be better in at least one case
		and never worse — if payoffs are identical across all opponent moves,
		that does NOT count as domination.

		Args:
			ignore: A list of two lists [p1_ignored, p2_ignored] of moves to
				exclude from consideration (already eliminated). Defaults to [[], []].
			return_after_first: If True, return immediately after finding the
				first dominated strategy for either player (useful for IESDS
				which eliminates one at a time).

		Returns:
			A list of two lists: [p1_dominated, p2_dominated].
			Each inner list contains the move names that are strictly dominated.

		Pseudocode:
			result = [[], []]
			for each player (0 and 1):
				let my_moves    = this player's moves, excluding ignored ones
				let opp_moves   = opponent's moves, excluding ignored ones

				for each move in my_moves:
					for each alt_move in my_moves (skip if same as move):
						# Check: does alt_move strictly dominate move?
						dominated = True
						all_equal = True
						for each opp_move in opp_moves:
							my_payoff  = payoff when I play move     vs opp_move
							alt_payoff = payoff when I play alt_move vs opp_move
							if my_payoff > alt_payoff:
								dominated = False   # move did better here, so alt doesn't dominate
								break
							if my_payoff != alt_payoff:
								all_equal = False

						if dominated and not all_equal:
							# alt_move beats move everywhere (and strictly in ≥1 spot)
							add move to result[player]
							break  # no need to check more alt_moves for this move

			return result

		Example (Prisoner's Dilemma):
			'silent' is strictly dominated by 'defect' for both players.
			→ returns [['silent'], ['silent']]
		"""
		# TODO: Student implement
		return [[], []]

	def get_surviving_strategies_iesds(self):
		"""
		Iterated Elimination of Strictly Dominated Strategies (IESDS).

		Repeatedly remove strictly dominated strategies from both players
		until no more can be removed. The surviving strategies are the ones
		that a rational player might actually play.

		Returns:
			A list of two lists: [p1_surviving, p2_surviving].
			Each inner list contains the move names that survive elimination.

		Pseudocode:
			ignored = [[], []]   # tracks eliminated moves per player
			loop forever:
				dominated = get_strictly_dominated_strategies(ignore=ignored,
				                                              return_after_first=True)
				if no dominated strategies found for either player:
					break
				add newly dominated moves to ignored

			return the moves for each player that are NOT in ignored

		Example (Prisoner's Dilemma):
			Round 1: 'silent' is dominated by 'defect' for both players → eliminated
			No more dominated strategies remain.
			→ returns [['defect'], ['defect']]
		"""
		# TODO: Student implement
		return [[], []]
	
	def get_pure_nash_equilibria(self):
		"""
		Find all pure-strategy Nash equilibria by checking every move pair.

		A move pair (p1_move, p2_move) is a Nash equilibrium if NEITHER player
		can improve their payoff by unilaterally switching to a different move
		while the other player's move stays fixed.

		Returns:
			A list of tuples (p1_move, p2_move) that are pure Nash equilibria.
			May be empty (no pure NE), have one, or have multiple.

		Pseudocode:
			equilibria = []
			for each (p1_move, p2_move) in all move pairs:
				payoff = get_strategy_payoff(p1_move, p2_move)

				# Can Player 1 do better by deviating?
				p1_wants_to_deviate = False
				for each alternative p1 move:
					if payoff from (alt, p2_move) for P1 > current P1 payoff:
						p1_wants_to_deviate = True
						break

				# Can Player 2 do better by deviating?
				p2_wants_to_deviate = False
				for each alternative p2 move:
					if payoff from (p1_move, alt) for P2 > current P2 payoff:
						p2_wants_to_deviate = True
						break

				if neither wants to deviate:
					add (p1_move, p2_move) to equilibria

			return equilibria

		Example (Prisoner's Dilemma):
			Only ('defect', 'defect') is a Nash equilibrium.
			→ returns [('defect', 'defect')]
		"""
		# TODO: Student implement
		return []

	def get_pure_nash_equilibrium_best_response_method(self):
		"""
		Find pure Nash equilibria using the Best Response method.

		This is an alternative (and often faster) approach to finding pure NE.
		Instead of checking every pair for deviations, we first compute each
		player's "best response" set, then look for overlaps.

		A best response for Player 1 to a given P2 move is the P1 move(s)
		that maximize P1's payoff. Similarly for Player 2. A move pair that
		is a best response for BOTH players simultaneously is a Nash equilibrium.

		Returns:
			A list of tuples (p1_move, p2_move) that are pure Nash equilibria.

		Pseudocode:
			# Step 1: Find P1's best responses
			p1_best = empty set of (p1_move, p2_move) pairs
			for each p2_move:
				best_payoff = max P1 payoff over all p1 moves against this p2_move
				for each p1_move:
					if P1's payoff from (p1_move, p2_move) == best_payoff:
						add (p1_move, p2_move) to p1_best

			# Step 2: Find P2's best responses
			p2_best = empty set of (p1_move, p2_move) pairs
			for each p1_move:
				best_payoff = max P2 payoff over all p2 moves against this p1_move
				for each p2_move:
					if P2's payoff from (p1_move, p2_move) == best_payoff:
						add (p1_move, p2_move) to p2_best

			# Step 3: Nash equilibria = intersection
			return all (p1_move, p2_move) that appear in BOTH p1_best and p2_best

		Tip: This is equivalent to the "underline" method you may have seen in
		lecture — underline P1's best payoff in each column, underline P2's best
		payoff in each row, and cells with both underlined are Nash equilibria.
		"""
		# TODO: Student implement
		return []
	
	def get_mixed_nash_equilibrium_2x2(self):
		"""
		Compute the mixed-strategy Nash equilibrium for a 2x2 game.

		In a mixed NE, each player randomizes over their moves with specific
		probabilities. The key insight: Player 1's mixing probabilities are
		chosen to make Player 2 INDIFFERENT between P2's moves (and vice versa).

		Only works for 2x2 games (each player has exactly 2 moves).

		Returns:
			A list [p1_mix, p2_mix] where:
				p1_mix = [prob_of_move0, prob_of_move1] for Player 1
				p2_mix = [prob_of_move0, prob_of_move1] for Player 2
			Returns None if no mixed NE exists (e.g., dominant strategy game,
			or the algebra yields a probability outside [0, 1]).

		Pseudocode:
			Let p1 = [move_A, move_B] and p2 = [move_C, move_D].
			Let sigma_1 = probability P1 plays move_A  (so 1 - sigma_1 for move_B).
			Let sigma_2 = probability P2 plays move_C  (so 1 - sigma_2 for move_D).

			# Step 1: Solve for sigma_1 by making P2 indifferent.
			#   P2's expected utility from move_C must equal P2's EU from move_D.
			#   EU_P2(move_C) = sigma_1 * payoff(A,C)[P2] + (1-sigma_1) * payoff(B,C)[P2]
			#   EU_P2(move_D) = sigma_1 * payoff(A,D)[P2] + (1-sigma_1) * payoff(B,D)[P2]
			#   Set equal and solve for sigma_1:
			#     let a = payoff(A,C)[P2], b = payoff(B,C)[P2]
			#         c = payoff(A,D)[P2], d = payoff(B,D)[P2]
			#     sigma_1 = (d - b) / (a - b - c + d)
			#   If denominator is 0 or sigma_1 not in [0,1] -> no mixed NE.

			# Step 2: Solve for sigma_2 by making P1 indifferent.
			#   Same idea but using P1's payoffs:
			#     let a = payoff(A,C)[P1], b = payoff(A,D)[P1]
			#         c = payoff(B,C)[P1], d = payoff(B,D)[P1]
			#     sigma_2 = (d - b) / (a - b - c + d)
			#   If denominator is 0 or sigma_2 not in [0,1] -> no mixed NE.

			return [[sigma_1, 1-sigma_1], [sigma_2, 1-sigma_2]]

		Example (Matching Pennies):
			Both players mix 50/50 -> returns [[0.5, 0.5], [0.5, 0.5]]
		"""
		# TODO: Student implement
		return None

	def calculate_expected_payoff(self, p1_strategy, p2_strategy):
		"""
		Compute the expected payoff for both players given mixed strategies.

		A mixed strategy is a probability distribution over a player's moves.
		The expected payoff is the weighted sum of all outcome payoffs, where
		each outcome's weight is the product of the two players' probabilities
		for that move pair.

		Args:
			p1_strategy: A list of probabilities for Player 1's moves.
				p1_strategy[i] = probability P1 plays their i-th move.
				Must sum to 1. A pure strategy is e.g. [1, 0] or [0, 1].
			p2_strategy: Same format for Player 2.

		Returns:
			A tuple (p1_expected_payoff, p2_expected_payoff).

		Pseudocode:
			p1_payoff = 0
			p2_payoff = 0
			for each p1_move (index i):
				for each p2_move (index j):
					1. Calculate the probability p1 chooses p1_move and p2 chooses p2 move
						If you don't know how, Google or ask ChatGPT "How to calculate probability of two independent events occurring"
					2. Get get_strategy_payoff(p1_move, p2_move)
					3. p1_payoff += probability from #1 times payoff from this move for p1
					4. p2_payoff += probability from #1 times payoff from this move for p2
			return (p1_payoff, p2_payoff)

		Example (Matching Pennies, both play 50/50):
			get_payoff([0.5, 0.5], [0.5, 0.5])
			= 0.25*(1) + 0.25*(-1) + 0.25*(-1) + 0.25*(1) = 0 for P1
			→ returns (0.0, 0.0)
		"""
		# TODO: Student implement
		return (0, 0)
