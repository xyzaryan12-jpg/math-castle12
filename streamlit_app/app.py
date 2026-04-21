import streamlit as st
import time
from game_logic import generate_question, Enemy, spawn_enemy, update_game_state, update_game_loop
from database import register_user, login_user, get_user, update_highscore


# Custom modules (will create next)
# from game_logic import generate_question, Enemy, update_enemies, etc.
# from database import init_db, register_user, login_user, submit_score, get_highscore

st.set_page_config(
    page_title="Math Castle Streamlit",
    page_icon="🏰",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ------------------- SESSION STATE INIT -------------------
def init_session_state():
    defaults = {
        'page': 'start',
        'user': None,
        'score': 0,
        'lives': 3,
        'timer_start': None,
        'time_left': 300,  # 5 min
        'difficulty': 'medium',
        'enemies': [],
        'selected_enemy': None,
        'question_history': [],
        'wave': 1,
        'enemies_killed': 0,
        'frozen': False,
        'game_state': 'menu',  # menu, running, paused, gameover
        'combo': 0,
        'powerups': {'freeze': False, 'shield': False, 'double': False}
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()

# ------------------- PAGES -------------------
def show_start_page():
    st.title("🏰 Math Castle")
    st.markdown("### Defend the castle by solving math questions!")
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.image("https://via.placeholder.com/300x200/e74c3c/ffffff?text=Castle", use_column_width=True)
    with col2:
        st.markdown("""
        **Instructions:**
        - Enemies spawn with math questions
        - Click enemy → Enter answer
        - Correct: +score, destroy enemy
        - Wrong/Miss: Lose castle life
        - Survive 5 minutes to win!
        """)
    
    if st.button("⚔️ Play Game", type="primary", use_container_width=True):
        st.session_state.page = 'difficulty'

def show_difficulty_page():
    st.title("Choose Difficulty")
    
    diffs = {
        'easy': {'range': 5, 'ops': ['+', '-']},
        'medium': {'range': 10, 'ops': ['+', '-', '×']},
        'hard': {'range': 30, 'ops': ['+', '-', '×']},
        'insane': {'range': 100, 'ops': ['+', '-', '×', '÷']}
    }
    
    cols = st.columns(2)
    for i, (diff, info) in enumerate(diffs.items()):
        with cols[i%2]:
            if st.button(f"**{diff.upper()}**\nRange: 1-{info['range']}\nOps: {', '.join(info['ops'])}", 
                        use_container_width=True):
                st.session_state.difficulty = diff
                st.session_state.page = 'login'
                st.rerun()

def show_login_page():
    if st.session_state.get('user'):
        st.success(f"Welcome, {st.session_state.user}!")
        highscore = get_user(st.session_state.user).get('highscore', 0)
        st.info(f"Personal Best: {highscore:,}")
        if st.button("⚔️ Start Game"):
            st.session_state.game_state = 'running'
            st.session_state.timer_start = time.time()
            st.session_state.page = 'game'
            st.session_state.enemies = []
            st.session_state.enemy_counter = 0
            st.rerun()
        return
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        username = st.text_input("⚔️ Username")
        password = st.text_input("🔑 Password", type="password")
        if st.button("Enter Castle"):
            success, msg = login_user(username, password)
            if success:
                st.session_state.user = username
                st.success(f"Welcome back, {username}! 🏰")
                st.rerun()
            else:
                st.error(msg)
    
    with tab2:
        username = st.text_input("⚔️ Username (3-20 chars)")
        email = st.text_input("📧 Email")
        password = st.text_input("🔑 Password (min 8)")
        if st.button("Create Account"):
            success, msg = register_user(username, email, password)
            if success:
                st.session_state.user = username
                st.success(f"Account created! Welcome, {username}! 🏰")
                st.rerun()
            else:
                st.error(msg)

def show_game_page():
    # Game state management
    if st.button("🏠 Home"):
        for key in ['game_state', 'timer_start', 'enemies', 'selected_enemy', 'enemy_counter']:
            if key in st.session_state: delattr(st.session_state, key)
        st.session_state.page = 'start'
        st.rerun()
    
    game_state = st.session_state.get('game_state', 'menu')
    
    if game_state == 'menu':
        st.info("👈 Login first to start game!")
        return
    
    # Update timer
    if st.session_state.timer_start:
        elapsed = time.time() - st.session_state.timer_start
        st.session_state.time_left = max(0, 300 - elapsed)  # 5 min
        if st.session_state.time_left <= 0:
            st.session_state.game_state = 'win'
            st.session_state.score += 10000  # win bonus
            update_highscore(st.session_state.user, st.session_state.score)
            st.rerun()
    
    # HUD
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    with col1: st.metric("🏆 Score", f"{st.session_state.score:,}")
    with col2: st.metric("❤️ Lives", st.session_state.lives)
    with col3: st.metric("⚔️ Wave", st.session_state.wave)
    with col4: st.metric("🔥 Combo", st.session_state.combo)
    with col5: st.metric("⏱️ Time", f"{int(st.session_state.time_left//60):02}:{int(st.session_state.time_left%60):02}")
    with col6: 
        if st.button("⏸️ Pause", key="pause"):
            st.session_state.game_state = 'paused' if game_state == 'running' else 'running'
            st.rerun()
    
    if game_state == 'paused':
        st.warning("⏸️ Game Paused")
        return
    
    # === GAME CANVAS ===
    canvas_container = st.container()
    with canvas_container:
        st.markdown("## 🎮 Game Board")
        # TODO: st.canvas drawing (next step)
        board_placeholder = st.empty()
        
        # Enemy list (demo buttons)
        enemies = st.session_state.get('enemies', [])
        if enemies:
            st.subheader("👹 Enemies")
            cols = st.columns(3)
            for i, enemy in enumerate(enemies):
                with cols[i%3]:
                    is_selected = st.session_state.get('selected_enemy') == enemy.id
                    if st.button(f"Enemy {enemy.id}\n{enemy.question['text']}", 
                                key=f"enemy_{enemy.id}", use_container_width=True):
                        st.session_state.selected_enemy = enemy.id
                        st.rerun()
            
            # Answer input
            if st.session_state.selected_enemy:
                selected = next(e for e in enemies if e.id == st.session_state.selected_enemy)
                answer = st.number_input("Your Answer:", min_value=0, max_value=10000, key="answer")
                col_sub1, col_sub2 = st.columns(2)
                if col_sub1.button("✅ Submit", use_container_width=True):
                    if answer == selected.question['answer']:
                        st.session_state.score += 100 * (st.session_state.combo + 1)
                        st.session_state.combo += 1
                        st.session_state.enemies_killed += 1
                        st.session_state.enemies = [e for e in enemies if e.id != selected.id]
                        del st.session_state.selected_enemy
                        st.session_state.combo = max(0, st.session_state.combo - 1 if st.session_state.combo > 5 else st.session_state.combo)
                        st.rerun()
                    else:
                        st.error("❌ Wrong!")
                        st.session_state.combo = 0
                        st.rerun()
                if col_sub2.button("💥 Wrong (test)", use_container_width=True):
                    st.session_state.lives -= 1
                    st.session_state.combo = 0
                    if st.session_state.lives <= 0:
                        st.session_state.game_state = 'gameover'
                        update_highscore(st.session_state.user, st.session_state.score)
                    st.rerun()
        else:
            st.info("No enemies - spawn with demo button below")
        
        # Demo controls
        # Auto game loop (runs every rerun)
        if st.session_state.get('auto_loop', False):
            enemies = st.session_state.get('enemies', [])
            enemies, killed = update_game_loop(enemies)
            st.session_state.enemies_killed += killed
            st.session_state.enemies = enemies
            st.session_state.wave = 1 + st.session_state.enemies_killed // 10
            st.session_state.enemy_speed = 2 + st.session_state.wave * 0.5
            
            # Auto spawn every 10 enemies killed or <3
            if len(enemies) < 3 or st.session_state.enemies_killed % 10 == 0:
                counter = st.session_state.get('enemy_counter', 0)
                spawn_enemy(enemies, counter, {
                    'difficulty': st.session_state.difficulty,
                    'enemy_speed': st.session_state.get('enemy_speed', 2.0)
                })
                st.session_state.enemies = enemies
                st.session_state.enemy_counter = counter + 1
        
        col_loop1, col_loop2, col_loop3 = st.columns(3)
        with col_loop1:
            if st.button("▶️ Auto Loop ON", use_container_width=True):
                st.session_state.auto_loop = True
                st.rerun()
        with col_loop2:
            if st.button("⏹️ Auto Loop OFF", use_container_width=True):
                st.session_state.auto_loop = False
                st.rerun()
        with col_loop3:
            if st.button("👹 Manual Spawn", use_container_width=True):
                counter = st.session_state.get('enemy_counter', 0)
                enemies = st.session_state.get('enemies', [])
                spawn_enemy(enemies, counter, {
                    'difficulty': st.session_state.difficulty,
                    'enemy_speed': st.session_state.get('enemy_speed', 2.0)
                })
                st.session_state.enemies = enemies
                st.session_state.enemy_counter = counter + 1
                st.rerun()
        
        # Game over/win
        if st.session_state.game_state in ['gameover', 'win']:
            st.markdown("### 🎮 " + ("Game Over 💀" if st.session_state.game_state == 'gameover' else "🏆 Victory!"))
            st.metric("Final Score", st.session_state.score)
            if st.button("🔄 Restart"):
                st.session_state.game_state = 'menu'
                st.session_state.page = 'login'
                st.rerun()


# ------------------- MAIN -------------------
if __name__ == "__main__":
    st.markdown("### 🎮 Math Castle - Streamlit Edition")
    
    if st.session_state.page == 'start':
        show_start_page()
    elif st.session_state.page == 'difficulty':
        show_difficulty_page()
    elif st.session_state.page == 'login':
        show_login_page()
    elif st.session_state.page == 'game':
        show_game_page()

