# You Are My *Quantum* Penguin
A single-player 2D quantum puzzle-adventure game developed for the Quantum Game Development course at the University of Latvia.

**Developer:** Eli Zobens

## About the Game

You Are My *Quantum* Penguin is set in Antarctica, where a penguin goes on an adventure to find the perfect pebble as a gift for their partner.

The player explores two connected environments — the ice surface and the underwater world — while catching fish, manipulating quantum states, and solving quantum puzzles.

The main objective is to find the special pebble and return home to the penguin's partner.

## How to Run the Game

### Requirements
- Python 3.10 or newer
- Pygame

### Installation
1. Download or clone this repository.
   ```bash
   git clone https://github.com/eli-elio/you-are-my-quantum-penguin.git
   ```
2. Open a terminal in the project directory.
   ```bash
   cd you-are-my-quantum-penguin
   ```
3. Install Pygame:
   ```bash
   python -m pip install pygame
   ```
5. Run the game:
   ```bash
   python main.py
   ```

### Controls

| Key | Action |
|-----|--------|
| Arrow keys | Move the penguin |
| F | Interact / Continue dialogue / Collect the pebble |
| E | Attempt to catch a fish |
| X | Apply the Pauli-X gate (costs 1 fish) |
| H | Apply the Hadamard gate (costs 2 fish) |
| Z | Apply the Pauli-Z gate (costs 3 fish) |
| TAB | Show / hide controls |
| R | Restart the game after completion |
| ESC | Close the controls overlay or exit after completing the game |

### Gameplay

Explore Antarctica, catch fish to power quantum gates, and manipulate the penguin's quantum state to overcome obstacles and solve puzzles.

Different quantum states provide access to different paths, environments, and interactive objects. The player must manage their fish resources and choose the appropriate quantum gates to progress.

After finding the special pebble, the player must travel back through the world and deliver it to their partner.

There is no traditional losing condition. The game encourages exploration, experimentation, and learning through trial and error.

## Quantum Mechanics

The penguin is represented as a qubit with four main gameplay states:

| State | Description |
|-------|-------------|
| `\|0>` | Ice surface |
| `\|1>` | Underwater world |
| `\|+>` | Positive superposition |
| `\|->` | Negative superposition |

The player can manipulate the penguin's quantum state using three quantum gates:

- **Pauli-X (X):** Switches between the ice and underwater basis states.
- **Hadamard (H):** Allows the penguin to enter or leave superposition.
- **Pauli-Z (Z):** Changes the relative phase of the superposition.

In superposition, both environments are displayed simultaneously using a split-screen view.

Fish have independent quantum states. Attempting to catch a fish triggers a quantum measurement, with outcomes determined by the probabilities of its quantum state according to the Born rule.

Quantum interference is also integrated into gameplay through sequences of quantum gates.

Some quantum mechanics are simplified or adapted into game-specific rules to make the concepts accessible and interactive.

## Implemented Features

- Two connected environments: ice and water
- Quantum state manipulation using X, H, and Z gates
- Split-screen visualization of superposition
- Quantum fish with independent states and probabilistic measurement
- Fish collection and resource management
- Frozen Passage puzzle
- Quantum Phase Barrier puzzle
- Underwater Passage puzzle
- Quantum Switches puzzle
- Interference Scanner puzzle
- Hidden Pebble Garden with a phase-dependent special pebble
- Partner dialogue system
- Dynamic quest objectives and tutorial hints
- Controls overlay
- Complete storyline and victory screen
- Game restart functionality
- Original hand-drawn characters, environments, and game assets

## Development Tools
- Python
- Pygame
- PyCharm
- Git and GitHub
  
## Presentations
- [Prototype Presentation (PDF)](presentation/Prototype%20Presentation.pdf)
- [Final Presentation (PDF)](presentation/Final%20Presentation.pdf)
