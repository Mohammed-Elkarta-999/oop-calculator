# GUI Digital Calculator (OOP in Python)

## Run
    python calculator.py          # opens the GUI
    python calculator.py --test   # runs the tests

## Classes
- `Operation` (abstract) -> `Add`, `Subtract`, `Multiply`, `Divide` (each overrides `execute`)
- `Calculator`: engine, private state, no GUI dependency
- `CalculatorGUI`: window, buttons, display, keyboard support

## OOP concepts
- Abstraction: `Operation`   - Inheritance/Polymorphism: operation subclasses
- Encapsulation: private state in `Calculator`   - Separation of concerns: logic vs GUI

## User guide
Click the buttons or use the keyboard (0-9, . + - * /, Enter, Backspace, Esc).
`C` clears, `⌫` deletes the last digit. Operations are evaluated left to right (2 + 3 × 4 = 20).
Division by zero shows `Error`; pressing any digit starts again.
