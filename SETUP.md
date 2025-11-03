# Setup Guide

## Quick Start

1. **Install dependencies using Python 3:**
   ```bash
   python3 -m pip install -r requirements.txt
   ```

2. **Verify Python version:**
   ```bash
   python3 --version
   ```
   Should show Python 3.9 or higher.

3. **Run the example:**
   ```bash
   python3 example_usage.py
   ```

## Important Notes

- This project requires **Python 3.9 or higher**
- Use `python3` command instead of `python` on macOS
- All scripts have been updated with `#!/usr/bin/env python3` shebang lines

## Troubleshooting

### If `python3` is not found:
- Install Python 3 via Homebrew: `brew install python3`
- Or download from [python.org](https://www.python.org/downloads/)

### If pip3 is not found:
- Install pip for Python 3: `python3 -m ensurepip --upgrade`
- Or use: `python3 -m pip install -r requirements.txt`

### If you get import errors:
- Make sure you've installed all dependencies: `python3 -m pip install -r requirements.txt`
- Verify you're in the correct directory
- Check that virtual environment is activated (if using one)


