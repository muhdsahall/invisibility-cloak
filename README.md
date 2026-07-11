# 🧙‍♂️ Invisibility Cloak (Harry Potter Style)

This project makes a colored cloth (default: red) invisible using **Python + OpenCV**.  
It captures the background, detects the cloak’s color in HSV space, and replaces it with the background.

## Steps to run:
```bash
# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate # macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Calibrate HSV for your cloth
python calibrate.py

# 4. Run cloak app
python cloak.py
