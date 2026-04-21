# Ported from src/modules/questionGenerator.js + game mechanics

import random
import math
import time

def generate_question(difficulty='medium'):
    """Port of questionGenerator.js - exact logic preserved"""
    operator_difficulty = {
        'easy': ['+', '-'],
        'medium': ['+', '-', '×'],
        'hard': ['+', '-', '×'],
        'insane': ['+', '-', '×', '÷']
    }
    
    def whole_number_generator(max_num):
        return random.randint(0, max_num - 1)
    
    def generate_difficulty(diff):
        return {'easy': 5, 'medium': 10, 'hard': 30, 'insane': 100}[diff]
    
    def index_operator_generator(diff):
        ops = operator_difficulty[diff]
        return whole_number_generator(len(ops))
    
    def operator_selector(diff):
        ops = operator_difficulty[diff]
        return ops[index_operator_generator(diff)]
    
    def question_number_generator(diff):
        return whole_number_generator(generate_difficulty(diff)) + 1
    
    def answer_question(question_text):
        parts = question_text.split(' ')
        num1, op, num2 = int(parts[0]), parts[1], int(parts[2])
        if op == '+': return num1 + num2
        if op == '-': return num1 - num2
        if op == '×': return num1 * num2
        if op == '÷': return num1 // num2  # integer div
        return 0
    
    op = operator_selector(difficulty)
    num1 = question_number_generator(difficulty)
    num2 = question_number_generator(difficulty)
    
    # Constraints (exact port)
    while op == '÷' and num1 % num2 != 0:
        num1 = question_number_generator(difficulty)
        num2 = question_number_generator(difficulty)
    
    while op == '-' and num1 - num2 < 0:
        num1 = question_number_generator(difficulty)
        num2 = question_number_generator(difficulty)
    
    max_prod = 150
    while op == '×' and num1 * num2 > max_prod:
        num1 = question_number_generator(difficulty)
        num2 = question_number_generator(difficulty)
    
    while op == '+' and num1 + num2 > max_prod:
        num1 = question_number_generator(difficulty)
        num2 = question_number_generator(difficulty)
    
    question_text = f"{num1} {op} {num2}"
    answer = answer_question(question_text)
    
    return {'text': question_text, 'answer': answer}

class Enemy:
    def __init__(self, enemy_id, question, speed=2.0, field_width=800):
        self.id = enemy_id
        self.question = question
        self.x = random.randint(0, 100)  # spawn left/top
        self.y = random.randint(50, 300)
        self.speed = speed
        self.field_width = field_width
        self.selected = False
        self.alive = True
    
    def update(self, delta_time):
        if self.alive:
            self.x += self.speed * delta_time
            if self.x > self.field_width:
                self.alive = False  # hit castle
        return self.alive
    
    def draw_info(self):
        return {
            'id': self.id,
            'x': self.x,
            'y': self.y,
            'question': self.question['text'],
            'selected': self.selected
        }

def spawn_enemy(enemies, enemy_counter, difficulty_settings):
    """Spawn logic ported from game.js"""
    question = generate_question(difficulty_settings['difficulty'])
    new_enemy = Enemy(enemy_counter, question, speed=2.0 + enemy_counter * 0.1)
    enemies.append(new_enemy)
    return enemy_counter + 1

def update_game_loop(enemies, delta_time=1/60, field_width=800):
    """Simulate game update - called per rerun"""
    enemies = update_game_state(enemies, delta_time, field_width)
    
    # Auto-remove dead (hit castle)
    enemies = [e for e in enemies if e.alive]
    
    # Wave progression
    killed = len([e for e in enemies if not e.alive])
    return enemies, killed

# Game state update function (called per rerun)
def update_game_state(enemies, delta_time, field_width=800):
    """Update all enemies, remove dead"""
    enemies = [e for e in enemies if e.update(delta_time)]
    return enemies

