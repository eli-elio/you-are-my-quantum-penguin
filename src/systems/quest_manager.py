"""Simple quest tracking for the playable prototype."""
class QuestManager:
    def __init__(self):
        self.talked_to_partner = False
        self.has_caught_fish = False
        self.has_pebble = False
        self.reached_barrier = False
        self.touched_barrier = False
        self.passed_barrier = False
        self.passed_switches = False
        self.scanner_found = False
        self.garden_discovered = False
        self.pebble_seen = False
        self.main_quest = "Find the perfect pebble"
        self.objective = "Talk to your partner (F)"

    def talk_to_partner(self):
        self.talked_to_partner = True

    def record_fish_caught(self):
        self.has_caught_fish = True

    def touch_barrier(self):
        self.touched_barrier = True

    def update(self, player_x, barrier_x, barrier_open):
        if barrier_open and player_x >= barrier_x + 80:
            self.passed_barrier = True
        if self.touched_barrier:
            self.reached_barrier = True
        if not self.talked_to_partner:
            self.objective = "Talk to your partner (F)"
        elif self.has_pebble:
            self.objective = "Return home to your partner (F)"
        elif self.pebble_seen:
            self.objective = "Return to ice and collect the perfect pebble"
        elif self.garden_discovered:
            self.objective = "Reveal the perfect pebble"
        elif self.scanner_found:
            self.objective = "Solve the interference puzzle"
        elif self.passed_switches:
            self.objective = "Find the interference scanner"
        elif self.passed_barrier:
            self.objective = "Explore further east"
        elif self.reached_barrier:
            self.objective = "Open the |+> phase barrier"
        else:
            self.objective = "Explore Antarctica"

    def get_hints(self, fish_count, player_x, barrier_x, is_superposition, state_name):
        """Return independent active tutorials; completing one does not hide another."""
        if not self.talked_to_partner:
            return ["Arrow keys: move  |  F: talk to your partner"]

        hints = []
        # Fishing is a one-time tutorial, independent of the barrier puzzle.
        if not self.has_caught_fish:
            hints.append("Find fish and press E to catch them")

        if self.reached_barrier and not self.passed_barrier:
            if state_name == "|+> SUPERPOSITION":
                hints.append("Barrier open! Move through it")
            elif not is_superposition:
                hints.append("Barrier needs |+>  |  H: superposition (2 fish)")
            else:
                hints.append("Z: change |-> into |+> (3 fish)")
        if self.has_pebble:
            hints.append("Bring the perfect pebble home to your partner")
        elif self.passed_switches and not self.scanner_found:
            hints.append("Explore the far northeast, near the mountains")
        elif self.garden_discovered and not self.pebble_seen:
            hints.append("Observe the pebble garden in the |+> phase")
        return hints

    def get_hint(self, fish_count, player_x, barrier_x, is_superposition, state_name):
        """Compatibility with callers expecting one tutorial string."""
        hints = self.get_hints(fish_count, player_x, barrier_x, is_superposition, state_name)
        return hints[0] if hints else ""
