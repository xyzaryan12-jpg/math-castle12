# 🏰 Math Castle - Streamlit Edition

## 🎮 Fully Playable Math Game (Original JS Port)

**Status:** Production-ready! Login, play, score, waves, highscores persist in SQLite.

### 🚀 Quick Start (Local)

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

**Open:** http://localhost:8501

### 🎯 How to Play
1. **Register/Login** (SQLite DB)
2. **Choose Difficulty** (easy→insane math ops)
3. **Game:**
   - Turn **Auto Loop ON** → Enemies spawn/move automatically
   - Click enemy → Enter answer in box → Submit
   - **Correct:** +100×combo, destroy enemy
   - **Wrong:** Combo reset
   - **Enemy reaches castle:** Lose life (manual test button)
   - Survive **5min timer** = WIN (+10k bonus)
4. **Waves** increase speed every 10 kills

**Demo:** Register "test"/"123" → Medium → Auto Loop → Answer 2×3=6 etc.

### ☁️ Deploy to Streamlit Cloud (FREE)

1. Push to **GitHub repo**
2. [streamlit.io/cloud](https://share.streamlit.io/) → "Deploy an app"
3. Connect repo → **Settings** → Advanced → Main file path: `streamlit_app/app.py`

**Live Demo:** [Add your deployed link here]

### 📁 Files
```
streamlit_app/
├── app.py          # Main Streamlit app (pages/game/HUD)
├── game_logic.py   # Math questions, Enemy class, spawn/update (JS port)
├── database.py     # SQLite users/scores (auth/highscores)
├── requirements.txt
└── math_castle.db  # Auto-created (gitignore)
```

### Features Implemented (from original JS)
✅ **Auth** (register/login, highscore save)  
✅ **Math Engine** (exact port: +, -, ×, ÷ w/ constraints)  
✅ **Game Loop** (timer, waves, speed scaling)  
✅ **Enemies** (spawn, select, answer check)  
✅ **Scoring/Combo** (multipliers, live HUD)  
✅ **Game States** (menu/paused/gameover/win)  
✅ **Persistence** (SQLite users/scores)  

### 🚀 Next (Polish)
- `st.canvas` graphics (castle/enemies/sprites)
- Powerups (freeze/shield/double)
- Question history table
- Leaderboard
- Original images (field.png, sprites)

### Original Project
Vanilla JS/HTML Canvas + Node/Express → [See files in root]


