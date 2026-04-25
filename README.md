# YNCrypt

A simple desktop encryption tool built with PyQt5 and PyQt-Fluent-Widgets.

![Screenshot](screenshot.png)

![Screenshot (Windows)](screenshot-fluent.png)

## What it does

YNCrypt encrypts and decrypts text using a Vigenere-style substitution cipher. Instead of a fixed alphabet, it uses a custom character list loaded from `chars.txt`. Any character in that list can be encrypted as long as the keyword is also composed of characters from the same list.

## Requirements

- Python 3.10 or later
- PyQt5
- PyQt-Fluent-Widgets

```
pip install PyQt5 pyqt-fluent-widgets
```

## Running

```
python main.py
```

`chars.txt` must be in the same directory. Each line in the file represents one character.

On Windows, `win.py` is recommended instead. It uses PyQt-Fluent-Widgets for a native Windows 11 look with automatic theme and accent color detection.

```
python win.py
```

## Features

- Encrypts and decrypts any text supported by the character list
- Automatic Windows system theme detection (light / dark / auto)
- Theme preference saved between sessions
- Interface available in Turkish, English, French, Spanish, Italian and Russian
- Language preference saved between sessions
- Windows accent color applied automatically

## How it works

Each character in the input text is mapped to its index in `chars.txt`. The keyword is cycled over the input and its indices are added (encryption) or subtracted (decryption) modulo the list length. The result is looked up in the same list to produce the output.

## Notes

- Both the keyword and the input text must consist entirely of characters present in `chars.txt`.
- The `win.py` file uses PyQt-Fluent-Widgets for a modern Windows 11 look.
- The `main.py` file is a plain PyQt5 fallback with no external widget dependencies beyond PyQt5 itself.
