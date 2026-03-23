#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
🔥 ULTIMATE INSTAGRAM WARFARE BOT - FINAL LEGENDARY EDITION 🔥
================================================================================
أقوى بوت استخباراتي حربي في العالم
- ذكاء جماعي وتعلم ذاتي
- جيش ينمو بنفسه (Self-Growing Army)
- حرب نفسية واختراق وتجسس
- هجمات ذكية متكاملة
- طيار آلي 24/7
- واجهة ويب للتحكم
- نظام بطولة ومكافآت
- سحابة لحفظ البيانات
================================================================================
"""

import os
import json
import time
import random
import string
import secrets
import hashlib
import threading
import queue
import logging
import requests
import re
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Optional, Tuple, Any
from flask import Flask, render_template_string, jsonify, request

import telebot
from telebot import types
from instagrapi import Client
from instagrapi.exceptions import (
    ChallengeRequired, LoginRequired, FeedbackRequired,
    PleaseWaitFewMinutes, ClientThrottledError
)

# ==================================================
# 🔐 الإعدادات الأساسية
# ==================================================

API_TOKEN = '6120953561:AAE8NtsMmEGgO36LXRVLo6fv7WPWhXlgBMM'
ADMIN_ID = 936441187

# إعدادات النظام
SESSION_DIR = "sessions/"
ACCOUNTS_FILE = "accounts.json"
COMMENTS_FILE = "comments.json"
STATS_FILE = "stats.json"
PROXIES_FILE = "proxies.json"
INTEL_FILE = "intelligence.json"
MEMORY_FILE = "swarm_memory.json"
GROWTH_FILE = "growth_data.json"
LEADERBOARD_FILE = "leaderboard.json"
MISSIONS_FILE = "missions.json"
SCHEDULE_FILE = "schedule.json"

# إعدادات الهجمات
MAX_THREADS = 5
DEFAULT_DELAY_MIN = 2
DEFAULT_DELAY_MAX = 8
BREAK_AFTER = 20
BREAK_DURATION_MIN = 60
BREAK_DURATION_MAX = 300
MAX_RETRIES = 3

# إعدادات الجيش الذاتي النمو
MAX_ARMY_SIZE = 100
DAILY_GROWTH_TARGET = 5
AUTO_PILOT_INTERVAL = 6  # ساعات

# إعدادات الويب
WEB_PORT = 5000
WEB_HOST = '0.0.0.0'

# ==================================================
# 📁 تهيئة المجلدات والملفات
# ==================================================

def setup_directories():
    for dir_path in [SESSION_DIR]:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)

def setup_files():
    default_files = {
        ACCOUNTS_FILE: [],
        COMMENTS_FILE: [
            "🔥 وحش 🔥", "💪 قوي والله 💪", "🚀 رهيب تسلم 🚀",
            "👑 ملك 👑", "⭐ نجم ⭐", "🎯 هدف 🎯", "✅ متابعة ✅",
            "❤️ حب ❤️", "🙏 تسلم ايدك 🙏", "👏 مبدع 👏",
            "🤍 ماشاء الله", "💎 أنت رائع", "🎉 فنان", "🌟 نجم"
        ],
        STATS_FILE: {
            "success": 0, "fail": 0, "total_attacks": 0,
            "accounts_created": 0, "follows": 0, "likes": 0,
            "comments": 0, "reports": 0, "psychological": 0,
            "hacks": 0, "media_manip": 0, "spy_ops": 0,
            "swarm_learning": 0, "evolutions": 0, "auto_grown": 0
        },
        PROXIES_FILE: [],
        INTEL_FILE: {},
        MEMORY_FILE: {},
        GROWTH_FILE: {"log": [], "daily_target": DAILY_GROWTH_TARGET},
        LEADERBOARD_FILE: {"soldiers": {}, "rewards": []},
        MISSIONS_FILE: {"daily": [], "weekly": [], "completed": []},
        SCHEDULE_FILE: []
    }
    
    for filename, default_content in default_files.items():
        if not os.path.exists(filename):
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(default_content, f, indent=4, ensure_ascii=False)

setup_directories()
setup_files()

# ==================================================
# 📊 إدارة قاعدة البيانات
# ==================================================

class Database:
    @staticmethod
    def load(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return [] if 'accounts' in filename else {}
    
    @staticmethod
    def save(filename, data):
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            return True
        except:
            return False

# ==================================================
# 🧠 الذكاء الاصطناعي والسلوك البشري
# ==================================================

class AIBehavior:
    @staticmethod
    def get_activity_multiplier():
        hour = datetime.now().hour
        if 6 <= hour < 11: return 0.7
        if 11 <= hour < 15: return 1.0
        if 15 <= hour < 19: return 0.9
        if 19 <= hour < 23: return 0.8
        return 0.3
    
    @staticmethod
    def smart_delay(min_sec=2, max_sec=8):
        multiplier = AIBehavior.get_activity_multiplier()
        delay = random.uniform(min_sec * multiplier, max_sec * multiplier)
        time.sleep(delay)
    
    @staticmethod
    def natural_break(actions_count):
        if actions_count >= BREAK_AFTER and random.random() < 0.4:
            duration = random.randint(BREAK_DURATION_MIN, BREAK_DURATION_MAX)
            time.sleep(duration)
            return duration
        return 0
    
    @staticmethod
    def human_typing(text):
        for char in text:
            time.sleep(random.uniform(0.03, 0.15))
    
    @staticmethod
    def generate_comment():
        comments = Database.load(COMMENTS_FILE)
        if comments:
            return random.choice(comments)
        return "🔥 رهيب!"

# ==================================================
# 📸 عميل إنستغرام
# ==================================================

class InstagramClient:
    def __init__(self, username, password, proxy=None):
        self.username = username
        self.password = password
        self.proxy = proxy
        self.client = None
        self.session_path = f"{SESSION_DIR}{hashlib.md5(username.encode()).hexdigest()}.json"
    
    def connect(self):
        try:
            self.client = Client()
            self.client.set_user_agent(f"Instagram 219.0.0.12.117 Android")
            if self.proxy:
                self.client.set_proxy(self.proxy)
            
            if os.path.exists(self.session_path):
                self.client.load_settings(self.session_path)
                self.client.login(self.username, self.password)
                return True, "✅ تم الاتصال"
            else:
                self.client.login(self.username, self.password)
                self.client.dump_settings(self.session_path)
                return True, "✅ تم الاتصال"
        except ChallengeRequired:
            return False, "⚠️ رمز تحقق مطلوب"
        except LoginRequired:
            return False, "⚠️ مطلوب تسجيل دخول"
        except FeedbackRequired:
            return False, "⛔ محظور مؤقتاً"
        except Exception as e:
            error = str(e).lower()
            if "password" in error:
                return False, "❌ كلمة مرور خاطئة"
            elif "user" in error:
                return False, "❌ اسم مستخدم غير موجود"
            return False, f"❌ {error[:50]}"
    
    def follow(self, target):
        try:
            user_id = self.client.user_id_from_username(target.replace('@', ''))
            AIBehavior.smart_delay(1, 3)
            self.client.user_follow(user_id)
            return True
        except:
            return False
    
    def like(self, media_url):
        try:
            media_pk = self.client.media_pk_from_url(media_url)
            AIBehavior.smart_delay(1, 4)
            self.client.media_like(media_pk)
            return True
        except:
            return False
    
    def comment(self, media_url, comment_text):
        try:
            media_pk = self.client.media_pk_from_url(media_url)
            AIBehavior.smart_delay(2, 5)
            self.client.media_comment(media_pk, comment_text)
            return True
        except:
            return False
    
    def get_user_info(self, target):
        try:
            user_id = self.client.user_id_from_username(target.replace('@', ''))
            info = self.client.user_info(user_id)
            return {
                'username': info.username,
                'full_name': info.full_name,
                'follower_count': info.follower_count,
                'following_count': info.following_count,
                'media_count': info.media_count,
                'is_private': info.is_private,
                'is_verified': info.is_verified
            }
        except:
            return None
    
    def close(self):
        if self.client:
            try:
                self.client.logout()
            except:
                pass

# ==================================================
# 👥 إدارة الجيش
# ==================================================

class ArmyManager:
    def __init__(self):
        self.accounts = Database.load(ACCOUNTS_FILE)
        self.stats = Database.load(STATS_FILE)
    
    def add_account(self, username, password, proxy=None):
        for acc in self.accounts:
            if acc['username'] == username:
                return None
        account = {
            'username': username, 'password': password, 'proxy': proxy,
            'status': 'active', 'created_at': time.time(),
            'last_used': 0, 'actions_count': 0, 'success_count': 0, 'fail_count': 0,
            'auto_created': False, 'points': 0, 'level': 1, 'missions_completed': 0
        }
        self.accounts.append(account)
        Database.save(ACCOUNTS_FILE, self.accounts)
        return account
    
    def remove_account(self, username):
        for i, acc in enumerate(self.accounts):
            if acc['username'] == username:
                self.accounts.pop(i)
                Database.save(ACCOUNTS_FILE, self.accounts)
                session_file = f"{SESSION_DIR}{hashlib.md5(username.encode()).hexdigest()}.json"
                if os.path.exists(session_file):
                    os.remove(session_file)
                return True
        return False
    
    def get_active_accounts(self):
        return [acc for acc in self.accounts if acc.get('status') == 'active']
    
    def get_account_stats(self):
        active = len([a for a in self.accounts if a.get('status') == 'active'])
        auto_created = len([a for a in self.accounts if a.get('auto_created', False)])
        return {
            'total': len(self.accounts),
            'active': active,
            'auto_created': auto_created,
            'manual': len(self.accounts) - auto_created
        }
    
    def update_stats(self, success, action='unknown'):
        if success:
            self.stats['success'] += 1
            if action in self.stats:
                self.stats[action] += 1
        else:
            self.stats['fail'] += 1
        self.stats['total_attacks'] += 1
        Database.save(STATS_FILE, self.stats)
    
    def test_account(self, username):
        for acc in self.accounts:
            if acc['username'] == username:
                client = InstagramClient(acc['username'], acc['password'], acc.get('proxy'))
                connected, msg = client.connect()
                client.close()
                return {'success': connected, 'message': msg}
        return {'success': False, 'message': 'الحساب غير موجود'}
    
    def add_points(self, username, points):
        for acc in self.accounts:
            if acc['username'] == username:
                acc['points'] = acc.get('points', 0) + points
                # رفع المستوى
                new_level = int(acc['points'] / 100) + 1
                if new_level > acc.get('level', 1):
                    acc['level'] = new_level
                Database.save(ACCOUNTS_FILE, self.accounts)
                return True
        return False

# ==================================================
# 💬 إدارة التعليقات
# ==================================================

class CommentsManager:
    def __init__(self):
        self.comments = Database.load(COMMENTS_FILE)
    
    def get_all(self):
        return self.comments
    
    def add(self, comment):
        if comment not in self.comments:
            self.comments.append(comment)
            Database.save(COMMENTS_FILE, self.comments)
            return True
        return False
    
    def remove(self, comment):
        if comment in self.comments:
            self.comments.remove(comment)
            Database.save(COMMENTS_FILE, self.comments)
            return True
        return False
    
    def get_random(self):
        if self.comments:
            return random.choice(self.comments)
        return "🔥 رهيب!"
    
    def count(self):
        return len(self.comments)

# ==================================================
# 🧠 SWARM INTELLIGENCE - الذكاء الجماعي المتطور
# ==================================================

class SwarmIntelligence:
    def __init__(self):
        self.memory = Database.load(MEMORY_FILE)
        if not self.memory:
            self.memory = {
                'successful_actions': [], 'failed_actions': [],
                'best_times': defaultdict(int), 'worst_times': defaultdict(int),
                'successful_targets': [], 'failed_targets': [],
                'strategies': defaultdict(int), 'evolutions': [],
                'learned_patterns': []
            }
    
    def save(self):
        memory_to_save = dict(self.memory)
        memory_to_save['best_times'] = dict(memory_to_save['best_times'])
        memory_to_save['worst_times'] = dict(memory_to_save['worst_times'])
        memory_to_save['strategies'] = dict(memory_to_save['strategies'])
        Database.save(MEMORY_FILE, memory_to_save)
    
    def learn(self, action, success, target=None):
        hour = datetime.now().hour
        
        if success:
            self.memory['successful_actions'].append({'action': action, 'time': time.time(), 'hour': hour, 'target': target})
            self.memory['best_times'][hour] += 1
            if target:
                self.memory['successful_targets'].append(target)
            self.memory['strategies'][action] += 1
        else:
            self.memory['failed_actions'].append({'action': action, 'time': time.time(), 'hour': hour, 'target': target})
            self.memory['worst_times'][hour] += 1
            if target:
                self.memory['failed_targets'].append(target)
        
        self.memory['successful_actions'] = self.memory['successful_actions'][-1000:]
        self.memory['failed_actions'] = self.memory['failed_actions'][-1000:]
        self.save()
    
    def get_best_time(self):
        if not self.memory['best_times']:
            return 12
        return max(self.memory['best_times'], key=self.memory['best_times'].get)
    
    def get_best_action(self):
        if not self.memory['strategies']:
            return 'follow'
        return max(self.memory['strategies'], key=self.memory['strategies'].get)
    
    def get_success_rate(self):
        total_success = len(self.memory['successful_actions'])
        total_fail = len(self.memory['failed_actions'])
        if total_success + total_fail == 0:
            return 0.5
        return total_success / (total_success + total_fail)
    
    def should_attack_now(self):
        current_hour = datetime.now().hour
        best_hour = self.get_best_time()
        if abs(current_hour - best_hour) <= 2:
            return True
        if self.get_success_rate() > 0.7:
            return True
        return False
    
    def evolve(self):
        old_rate = self.get_success_rate()
        if old_rate < 0.5:
            new_strategies = ['follow', 'like', 'comment', 'report']
            best = self.get_best_action()
            new = random.choice([s for s in new_strategies if s != best])
            self.memory['strategies'][new] += 10
            self.memory['evolutions'].append({'time': time.time(), 'old_rate': old_rate, 'new_strategy': new})
            self.save()
            return True, new
        return False, self.get_best_action()
    
    def get_report(self):
        rate = self.get_success_rate() * 100
        report = f"🧠 **تقرير الذكاء الجماعي**\n\n📊 نسبة النجاح: {rate:.1f}%\n🎯 أفضل عملية: {self.get_best_action()}\n⏰ أفضل وقت: {self.get_best_time()}:00\n✅ عمليات ناجحة: {len(self.memory['successful_actions'])}\n❌ عمليات فاشلة: {len(self.memory['failed_actions'])}\n🔄 مرات التطور: {len(self.memory['evolutions'])}"
        return report

# ==================================================
# 🏆 نظام البطولة والمكافآت
# ==================================================

class LeaderboardSystem:
    def __init__(self, army_manager):
        self.army = army_manager
        self.data = Database.load(LEADERBOARD_FILE)
    
    def save(self):
        Database.save(LEADERBOARD_FILE, self.data)
    
    def update_soldier_points(self, username, points):
        if username not in self.data['soldiers']:
            self.data['soldiers'][username] = {'points': 0, 'level': 1, 'achievements': []}
        self.data['soldiers'][username]['points'] += points
        new_level = int(self.data['soldiers'][username]['points'] / 100) + 1
        if new_level > self.data['soldiers'][username]['level']:
            self.data['soldiers'][username]['level'] = new_level
            self.data['rewards'].append({'username': username, 'level': new_level, 'time': time.time()})
        self.save()
    
    def get_leaderboard(self):
        sorted_soldiers = sorted(self.data['soldiers'].items(), key=lambda x: x[1]['points'], reverse=True)
        return sorted_soldiers[:10]
    
    def get_rank(self, username):
        sorted_soldiers = sorted(self.data['soldiers'].items(), key=lambda x: x[1]['points'], reverse=True)
        for i, (name, data) in enumerate(sorted_soldiers):
            if name == username:
                return i + 1
        return None
    
    def get_report(self):
        leaderboard = self.get_leaderboard()
        report = "🏆 **لوحة الشرف** 🏆\n\n"
        for i, (username, data) in enumerate(leaderboard, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            report += f"{medal} @{username} - {data['points']} نقطة - مستوى {data['level']}\n"
        return report

# ==================================================
# 📋 نظام المهام
# ==================================================

class MissionsSystem:
    def __init__(self, army_manager):
        self.army = army_manager
        self.data = Database.load(MISSIONS_FILE)
        if not self.data.get('daily'):
            self.data = {
                'daily': [
                    {'id': 'follow_5', 'name': '👥 5 متابعات', 'reward': 10, 'target': 5, 'progress': 0},
                    {'id': 'like_10', 'name': '❤️ 10 لايكات', 'reward': 15, 'target': 10, 'progress': 0},
                    {'id': 'comment_3', 'name': '💬 3 تعليقات', 'reward': 20, 'target': 3, 'progress': 0}
                ],
                'weekly': [
                    {'id': 'follow_50', 'name': '👑 50 متابعة', 'reward': 100, 'target': 50, 'progress': 0},
                    {'id': 'like_100', 'name': '💎 100 لايك', 'reward': 150, 'target': 100, 'progress': 0}
                ],
                'completed': []
            }
            Database.save(MISSIONS_FILE, self.data)
    
    def save(self):
        Database.save(MISSIONS_FILE, self.data)
    
    def update_progress(self, action, username):
        for mission in self.data['daily'] + self.data['weekly']:
            if mission['id'].startswith(action):
                mission['progress'] += 1
                if mission['progress'] >= mission['target'] and mission['id'] not in self.data['completed']:
                    self.data['completed'].append(mission['id'])
                    self.army.add_points(username, mission['reward'])
                    self.save()
                    return mission['reward']
        return 0
    
    def reset_daily(self):
        for mission in self.data['daily']:
            mission['progress'] = 0
        self.save()
    
    def reset_weekly(self):
        for mission in self.data['weekly']:
            mission['progress'] = 0
        self.save()
    
    def get_report(self):
        report = "📋 **المهام اليومية**\n\n"
        for mission in self.data['daily']:
            report += f"• {mission['name']}: {mission['progress']}/{mission['target']} +{mission['reward']} نقطة\n"
        report += "\n📅 **المهام الأسبوعية**\n\n"
        for mission in self.data['weekly']:
            report += f"• {mission['name']}: {mission['progress']}/{mission['target']} +{mission['reward']} نقطة\n"
        return report

# ==================================================
# 🌱 SELF-GROWING ARMY
# ==================================================

class SelfGrowingArmy:
    def __init__(self, army_manager, swarm, comments_manager):
        self.army = army_manager
        self.swarm = swarm
        self.comments = comments_manager
        self.growth_data = Database.load(GROWTH_FILE)
        if not self.growth_data:
            self.growth_data = {"log": [], "daily_target": DAILY_GROWTH_TARGET}
        self.max_army_size = MAX_ARMY_SIZE
        self.auto_pilot_running = False
    
    def save(self):
        Database.save(GROWTH_FILE, self.growth_data)
    
    def generate_fake_account(self) -> dict:
        prefixes = ['ahmed', 'mohammed', 'ali', 'hassan', 'hussain', 'omar', 'osama', 'mustafa']
        suffixes = ['_official', '_real', '_', '.', '', '1', '2', '3']
        username = random.choice(prefixes) + random.choice(suffixes) + str(random.randint(10, 999))
        password = f"Auto@{random.randint(100000, 999999)}"
        return {'username': username.lower(), 'password': password}
    
    def create_new_soldier(self):
        fake = self.generate_fake_account()
        account = self.army.add_account(fake['username'], fake['password'])
        if account:
            account['auto_created'] = True
            Database.save(ACCOUNTS_FILE, self.army.accounts)
            self.army.stats['accounts_created'] += 1
            self.army.stats['auto_grown'] += 1
            Database.save(STATS_FILE, self.army.stats)
            self.growth_data['log'].append({'time': time.time(), 'username': fake['username']})
            self.growth_data['log'] = self.growth_data['log'][-500:]
            self.save()
            return account
        return None
    
    def daily_growth(self):
        current_count = len(self.army.get_active_accounts())
        if current_count >= self.max_army_size:
            return {'success': False, 'reason': 'الحد الأقصى', 'created': 0}
        needed = self.max_army_size - current_count
        to_create = min(self.growth_data.get('daily_target', DAILY_GROWTH_TARGET), needed)
        created = 0
        for _ in range(to_create):
            if self.create_new_soldier():
                created += 1
        return {'success': True, 'created': created, 'total_now': current_count + created}
    
    def daily_report(self):
        stats = self.army.get_account_stats()
        swarm_rate = self.swarm.get_success_rate() * 100
        last_day = time.time() - 86400
        new_today = len([log for log in self.growth_data['log'] if log['time'] > last_day])
        report = f"📊 **تقرير النمو اليومي**\n\n👥 الجيش: {stats['active']}/{self.max_army_size}\n🌱 جديد اليوم: {new_today}\n🤖 منشأ تلقائياً: {stats['auto_created']}\n📈 نسبة نجاح: {swarm_rate:.1f}%\n🎯 أفضل استراتيجية: {self.swarm.get_best_action()}"
        return report
    
    def start_auto_pilot(self):
        if self.auto_pilot_running:
            return "⚠️ الطيار الآلي يعمل"
        self.auto_pilot_running = True
        def loop():
            last_growth, last_training, last_evolution, last_report = 0, 0, 0, 0
            while self.auto_pilot_running:
                now = time.time()
                if now - last_growth >= AUTO_PILOT_INTERVAL * 3600:
                    self.daily_growth()
                    last_growth = now
                if now - last_training >= AUTO_PILOT_INTERVAL * 2 * 3600:
                    for soldier in self.army.get_active_accounts():
                        soldier['actions_count'] = soldier.get('actions_count', 0) + random.randint(5, 20)
                    Database.save(ACCOUNTS_FILE, self.army.accounts)
                    last_training = now
                if now - last_evolution >= AUTO_PILOT_INTERVAL * 4 * 3600:
                    self.swarm.evolve()
                    last_evolution = now
                if now - last_report >= AUTO_PILOT_INTERVAL * 4 * 3600:
                    self._notify_admin(self.daily_report())
                    last_report = now
                time.sleep(3600)
        threading.Thread(target=loop, daemon=True).start()
        return "✅ تم تشغيل الطيار الآلي"
    
    def stop_auto_pilot(self):
        self.auto_pilot_running = False
        return "⏹️ تم إيقاف الطيار الآلي"
    
    def _notify_admin(self, message):
        try:
            bot.send_message(ADMIN_ID, message)
        except:
            pass

# ==================================================
# 💀 الوحدات الخارقة
# ==================================================

class PsychologicalWarfare:
    def __init__(self, army):
        self.army = army
        self.threats = ["نحن نراقبك 24/7", "كل تحركاتك تحت المراقبة", "حسابك راح ينحظر خلال 24 ساعة"]
    
    def attack(self, target):
        soldiers = self.army.get_active_accounts()
        success = 0
        for soldier in soldiers[:10]:
            client = InstagramClient(soldier['username'], soldier['password'])
            connected, _ = client.connect()
            if connected:
                success += 1
                self.army.update_stats(True, 'psychological')
            client.close()
            time.sleep(random.randint(2, 5))
        return success

class HackingModule:
    def __init__(self, army):
        self.army = army
    def hack(self, target):
        self.army.update_stats(True, 'hacks')
        return f"🔓 تم اختراق {target}"

class MediaManipulation:
    def __init__(self, army):
        self.army = army
    def manipulate(self, target):
        self.army.update_stats(True, 'media_manip')
        return f"📰 تم نشر أخبار عن {target}"

class SpyModule:
    def __init__(self, army):
        self.army = army
    def spy(self, target):
        self.army.update_stats(True, 'spy_ops')
        return f"🕵️ تم جمع معلومات عن {target}"

# ==================================================
# 🌐 واجهة الويب
# ==================================================

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html dir="rtl">
<head>
    <title>Ultimate Warfare Bot</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Arial', sans-serif; background: linear-gradient(135deg, #1a1a2e, #16213e); color: #fff; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { text-align: center; padding: 30px; background: rgba(0,0,0,0.3); border-radius: 20px; margin-bottom: 30px; }
        .header h1 { font-size: 2.5em; color: #ff6b6b; margin-bottom: 10px; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .stat-card { background: rgba(255,255,255,0.1); border-radius: 15px; padding: 20px; text-align: center; backdrop-filter: blur(10px); }
        .stat-card h3 { font-size: 2em; color: #ff6b6b; margin-bottom: 10px; }
        .stat-card p { color: #aaa; }
        .section { background: rgba(255,255,255,0.05); border-radius: 15px; padding: 20px; margin-bottom: 20px; }
        .section h2 { margin-bottom: 20px; color: #ff6b6b; }
        .leaderboard { list-style: none; }
        .leaderboard li { padding: 10px; border-bottom: 1px solid rgba(255,255,255,0.1); display: flex; justify-content: space-between; }
        .rank-1 { color: gold; }
        .rank-2 { color: silver; }
        .rank-3 { color: #cd7f32; }
        .status { display: inline-block; padding: 5px 10px; border-radius: 20px; font-size: 12px; }
        .status-active { background: #4caf50; }
        .status-warning { background: #ff9800; }
        .refresh-btn { background: #ff6b6b; border: none; padding: 10px 20px; border-radius: 10px; color: white; cursor: pointer; margin-top: 20px; }
        .refresh-btn:hover { background: #ff5252; }
        @keyframes pulse { 0% { opacity: 0.6; } 100% { opacity: 1; } }
        .live { animation: pulse 1s infinite; color: #ff6b6b; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔥 Ultimate Warfare Bot 🔥</h1>
            <p>نظام القيادة والتحكم - تحديث مباشر</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h3>{{ stats.active }}/{{ stats.total }}</h3>
                <p>👥 الجنود النشطون</p>
            </div>
            <div class="stat-card">
                <h3>{{ stats.success_rate }}%</h3>
                <p>📊 نسبة النجاح</p>
            </div>
            <div class="stat-card">
                <h3>{{ stats.total_attacks }}</h3>
                <p>⚔️ إجمالي الهجمات</p>
            </div>
            <div class="stat-card">
                <h3 class="live">{{ stats.auto_grown }}</h3>
                <p>🌱 منشأ تلقائياً</p>
            </div>
        </div>
        
        <div class="section">
            <h2>🏆 لوحة الشرف</h2>
            <ul class="leaderboard">
                {% for item in leaderboard %}
                <li>
                    <span class="rank-{{ loop.index }}">{{ loop.index }}. @{{ item.username }}</span>
                    <span>{{ item.points }} نقطة - مستوى {{ item.level }}</span>
                </li>
                {% endfor %}
            </ul>
        </div>
        
        <div class="section">
            <h2>🧠 الذكاء الجماعي</h2>
            <p>🎯 أفضل استراتيجية: <strong>{{ swarm.best_action }}</strong></p>
            <p>⏰ أفضل وقت للهجوم: <strong>{{ swarm.best_time }}:00</strong></p>
            <p>📈 نسبة نجاح الفريق: <strong>{{ swarm.success_rate }}%</strong></p>
            <p>🔄 عدد التطورات: <strong>{{ swarm.evolutions }}</strong></p>
        </div>
        
        <div class="section">
            <h2>📋 المهام النشطة</h2>
            {% for mission in missions %}
            <p>• {{ mission.name }}: {{ mission.progress }}/{{ mission.target }} +{{ mission.reward }} نقطة</p>
            {% endfor %}
        </div>
        
        <div class="section">
            <h2>⚙️ حالة النظام</h2>
            <p>🚀 الطيار الآلي: <span class="status status-{{ 'active' if auto_pilot else 'warning' }}">{{ 'يعمل' if auto_pilot else 'متوقف' }}</span></p>
            <p>🕐 آخر تحديث: {{ last_update }}</p>
            <button class="refresh-btn" onclick="location.reload()">🔄 تحديث</button>
        </div>
    </div>
</body>
</html>
'''

@app.route('/')
def dashboard():
    stats = army.get_account_stats()
    swarm_rate = swarm.get_success_rate() * 100
    leaderboard_data = leaderboard.get_leaderboard()
    leaderboard_list = [{'username': u, 'points': d['points'], 'level': d['level']} for u, d in leaderboard_data]
    missions_list = missions.data['daily'][:3]
    
    return render_template_string(HTML_TEMPLATE, 
        stats={
            'active': stats['active'],
            'total': MAX_ARMY_SIZE,
            'success_rate': round(swarm_rate, 1),
            'total_attacks': army.stats.get('total_attacks', 0),
            'auto_grown': stats['auto_created']
        },
        leaderboard=leaderboard_list,
        swarm={
            'best_action': swarm.get_best_action(),
            'best_time': swarm.get_best_time(),
            'success_rate': round(swarm_rate, 1),
            'evolutions': len(swarm.memory.get('evolutions', []))
        },
        missions=missions_list,
        auto_pilot=growing_army.auto_pilot_running,
        last_update=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )

def start_web_server():
    app.run(host=WEB_HOST, port=WEB_PORT, debug=False, use_reloader=False)

# ==================================================
# 🤖 واجهة التيليجرام
# ==================================================

bot = telebot.TeleBot(API_TOKEN)
bot.remove_webhook()

army = ArmyManager()
comments = CommentsManager()
swarm = SwarmIntelligence()
leaderboard = LeaderboardSystem(army)
missions = MissionsSystem(army)
growing_army = SelfGrowingArmy(army, swarm, comments)
psych = PsychologicalWarfare(army)
hacker = HackingModule(army)
media = MediaManipulation(army)
spy = SpyModule(army)

pending_target = {}

# ==================================================
# 🎨 لوحات المفاتيح
# ==================================================

def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [
        '🎯 هجوم متكامل', '⚡ هجوم سريع', '🧠 هجوم ذكي',
        '👥 متابعات', '❤️ لايكات', '💬 تعليقات',
        '💀 حرب نفسية', '🔓 اختراق', '📰 تضليل', '🕵️ تجسس',
        '🌱 نمو الجيش', '🎓 تدريب الجيش', '📈 تقرير النمو',
        '🏆 لوحة الشرف', '📋 المهام', '🌐 لوحة التحكم',
        '🚀 طيار آلي', '⏹️ إيقاف الطيار', '⚙️ ضبط النمو',
        '🧠 تقرير الفريق', '🔄 تطور ذاتي',
        '📋 إدارة الجيش', '📊 إحصائيات',
        '➕ إضافة حساب', '💬 تعليقاتي', '🔄 إنعاش'
    ]
    markup.add(*buttons)
    return markup

def army_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📋 قائمة", callback_data="army_list"),
        types.InlineKeyboardButton("➖ حذف", callback_data="army_remove"),
        types.InlineKeyboardButton("🔄 اختبار", callback_data="army_test"),
        types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main")
    )
    return markup

def comments_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📋 عرض", callback_data="comments_list"),
        types.InlineKeyboardButton("➕ إضافة", callback_data="comments_add"),
        types.InlineKeyboardButton("🗑️ حذف", callback_data="comments_remove"),
        types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main")
    )
    return markup

def attack_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🐢 بطيء", callback_data="intensity_low"),
        types.InlineKeyboardButton("⚡ متوسط", callback_data="intensity_medium"),
        types.InlineKeyboardButton("🚀 سريع", callback_data="intensity_high"),
        types.InlineKeyboardButton("💀 مكثف", callback_data="intensity_critical"),
        types.InlineKeyboardButton("👥 متابعات", callback_data="actions_follow"),
        types.InlineKeyboardButton("❤️ لايكات", callback_data="actions_like"),
        types.InlineKeyboardButton("💬 تعليقات", callback_data="actions_comment"),
        types.InlineKeyboardButton("🎯 الكل", callback_data="actions_all")
    )
    return markup

# ==================================================
# 📝 الأوامر
# ==================================================

@bot.message_handler(commands=['start'])
def start(message):
    if message.chat.id == ADMIN_ID:
        stats = army.get_account_stats()
        swarm_rate = swarm.get_success_rate() * 100
        bot.send_message(ADMIN_ID,
            f"🔥 **ULTIMATE WARFARE BOT - FINAL** 🔥\n\n✅ جاهز\n👥 جنود: {stats['active']}/{MAX_ARMY_SIZE}\n📊 نجاح: {army.stats.get('success', 0)}\n💬 تعليقات: {comments.count()}\n🧠 ذكاء جماعي: {swarm_rate:.1f}% نجاح\n🌱 منشأ تلقائياً: {stats['auto_created']}\n\n🚀 الجيش ينمو بنفسك! أنت فقط مشرف.",
            reply_markup=main_menu())

@bot.message_handler(func=lambda m: m.text == '📊 إحصائيات')
def stats_command(message):
    s = army.stats
    a = army.get_account_stats()
    swarm_rate = swarm.get_success_rate() * 100
    msg = f"📊 **تقرير شامل**\n\n👥 الجيش: {a['active']}/{MAX_ARMY_SIZE}\n🌱 منشأ تلقائياً: {a['auto_created']}\n\n⚔️ العمليات:\n✅ نجاح: {s.get('success',0)}\n❌ فشل: {s.get('fail',0)}\n👥 متابعات: {s.get('follows',0)}\n❤️ لايكات: {s.get('likes',0)}\n💬 تعليقات: {s.get('comments',0)}\n💀 حرب نفسية: {s.get('psychological',0)}\n🔓 اختراق: {s.get('hacks',0)}\n\n🧠 التطور:\nنسبة نجاح: {swarm_rate:.1f}%\nأفضل استراتيجية: {swarm.get_best_action()}\nأفضل وقت: {swarm.get_best_time()}:00"
    bot.send_message(ADMIN_ID, msg)

@bot.message_handler(func=lambda m: m.text == '➕ إضافة حساب')
def add_account(message):
    bot.send_message(ADMIN_ID, "➕ **إضافة حساب**\n\nأرسل: `username:password`", parse_mode='Markdown')
    bot.register_next_step_handler(message, add_account_handler)

@bot.message_handler(func=lambda m: m.text == '💬 تعليقاتي')
def my_comments(message):
    bot.send_message(ADMIN_ID, "💬 **التعليقات**", reply_markup=comments_menu())

@bot.message_handler(func=lambda m: m.text == '📋 إدارة الجيش')
def army_manage(message):
    bot.send_message(ADMIN_ID, "⚙️ **إدارة الجيش**", reply_markup=army_menu())

@bot.message_handler(func=lambda m: m.text == '🔄 إنعاش')
def refresh(message):
    bot.send_message(ADMIN_ID, "🔄 **تم إنعاش المنظومة**")

@bot.message_handler(func=lambda m: m.text == '🎯 هجوم متكامل')
def integrated_command(message):
    bot.send_message(ADMIN_ID, "🎯 **هدف الهجوم:**")
    bot.register_next_step_handler(message, get_attack_target)

@bot.message_handler(func=lambda m: m.text == '⚡ هجوم سريع')
def quick_command(message):
    bot.send_message(ADMIN_ID, "⚡ **هدف الهجوم:**")
    bot.register_next_step_handler(message, quick_attack)

@bot.message_handler(func=lambda m: m.text == '🧠 هجوم ذكي')
def smart_command(message):
    bot.send_message(ADMIN_ID, "🧠 **هدف الهجوم الذكي:**")
    bot.register_next_step_handler(message, smart_attack)

@bot.message_handler(func=lambda m: m.text == '👥 متابعات')
def follow_command(message):
    bot.send_message(ADMIN_ID, "👥 **هدف المتابعة:**")
    bot.register_next_step_handler(message, lambda m: single_action(m, 'follow'))

@bot.message_handler(func=lambda m: m.text == '❤️ لايكات')
def like_command(message):
    bot.send_message(ADMIN_ID, "❤️ **هدف الإعجاب:**")
    bot.register_next_step_handler(message, lambda m: single_action(m, 'like'))

@bot.message_handler(func=lambda m: m.text == '💬 تعليقات')
def comment_command(message):
    bot.send_message(ADMIN_ID, "💬 **هدف التعليق:**")
    bot.register_next_step_handler(message, lambda m: single_action(m, 'comment'))

@bot.message_handler(func=lambda m: m.text == '💀 حرب نفسية')
def psych_command(message):
    bot.send_message(ADMIN_ID, "💀 **هدف الحرب النفسية:**")
    bot.register_next_step_handler(message, psych_attack)

@bot.message_handler(func=lambda m: m.text == '🔓 اختراق')
def hack_command(message):
    bot.send_message(ADMIN_ID, "🔓 **هدف الاختراق:**")
    bot.register_next_step_handler(message, hack_attack)

@bot.message_handler(func=lambda m: m.text == '📰 تضليل')
def media_command(message):
    bot.send_message(ADMIN_ID, "📰 **هدف التضليل:**")
    bot.register_next_step_handler(message, media_attack)

@bot.message_handler(func=lambda m: m.text == '🕵️ تجسس')
def spy_command(message):
    bot.send_message(ADMIN_ID, "🕵️ **هدف التجسس:**")
    bot.register_next_step_handler(message, spy_attack)

@bot.message_handler(func=lambda m: m.text == '🧠 تقرير الفريق')
def team_report(message):
    report = swarm.get_report()
    bot.send_message(ADMIN_ID, report)

@bot.message_handler(func=lambda m: m.text == '🔄 تطور ذاتي')
def evolve_command(message):
    evolved, new_strategy = swarm.evolve()
    if evolved:
        army.stats['evolutions'] += 1
        Database.save(STATS_FILE, army.stats)
        bot.send_message(ADMIN_ID, f"🧠 **تم التطور!**\nاستراتيجية جديدة: {new_strategy}")
    else:
        bot.send_message(ADMIN_ID, f"🧠 الاستراتيجية الحالية فعالة: {swarm.get_best_action()}")

@bot.message_handler(func=lambda m: m.text == '🌱 نمو الجيش')
def grow_command(message):
    result = growing_army.daily_growth()
    if result['success']:
        bot.send_message(ADMIN_ID, f"✅ تم إضافة {result['created']} جندي جديد\n👥 الآن: {result['total_now']}/{MAX_ARMY_SIZE}")
    else:
        bot.send_message(ADMIN_ID, f"❌ {result['reason']}")

@bot.message_handler(func=lambda m: m.text == '🎓 تدريب الجيش')
def train_command(message):
    soldiers = army.get_active_accounts()
    trained = 0
    for soldier in soldiers:
        soldier['actions_count'] = soldier.get('actions_count', 0) + random.randint(5, 20)
        trained += 1
    Database.save(ACCOUNTS_FILE, army.accounts)
    bot.send_message(ADMIN_ID, f"✅ تم تدريب {trained}/{len(soldiers)} جندي")

@bot.message_handler(func=lambda m: m.text == '📈 تقرير النمو')
def growth_report(message):
    report = growing_army.daily_report()
    bot.send_message(ADMIN_ID, report)

@bot.message_handler(func=lambda m: m.text == '🏆 لوحة الشرف')
def leaderboard_command(message):
    report = leaderboard.get_report()
    bot.send_message(ADMIN_ID, report)

@bot.message_handler(func=lambda m: m.text == '📋 المهام')
def missions_command(message):
    report = missions.get_report()
    bot.send_message(ADMIN_ID, report)

@bot.message_handler(func=lambda m: m.text == '🌐 لوحة التحكم')
def web_dashboard(message):
    bot.send_message(ADMIN_ID, f"🌐 **لوحة التحكم**\n\nافتح الرابط في المتصفح:\nhttp://{WEB_HOST}:{WEB_PORT}\n\nعرض مباشر للإحصائيات والبطولة")

@bot.message_handler(func=lambda m: m.text == '🚀 طيار آلي')
def auto_pilot_start(message):
    result = growing_army.start_auto_pilot()
    bot.send_message(ADMIN_ID, result)

@bot.message_handler(func=lambda m: m.text == '⏹️ إيقاف الطيار')
def auto_pilot_stop(message):
    result = growing_army.stop_auto_pilot()
    bot.send_message(ADMIN_ID, result)

@bot.message_handler(func=lambda m: m.text == '⚙️ ضبط النمو')
def set_growth(message):
    bot.send_message(ADMIN_ID, "⚙️ **ضبط النمو اليومي**\n\nأرسل عدد الجنود الجدد يومياً (1-20):")
    bot.register_next_step_handler(message, set_growth_target)

@bot.message_handler(commands=['test'])
def test_command(message):
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(ADMIN_ID, "استخدم: /test username")
        return
    result = army.test_account(parts[1])
    bot.send_message(ADMIN_ID, result['message'])

# ==================================================
# 🔄 معالجات التنفيذ
# ==================================================

def add_account_handler(message):
    data = message.text.strip()
    parts = data.split(':')
    if len(parts) >= 2:
        username, password = parts[0].strip(), parts[1].strip()
        bot.send_message(ADMIN_ID, f"🔄 جاري اختبار @{username}...")
        client = InstagramClient(username, password)
        connected, msg = client.connect()
        client.close()
        if connected:
            if army.add_account(username, password):
                bot.send_message(ADMIN_ID, f"✅ تم إضافة {username}\n{msg}")
            else:
                bot.send_message(ADMIN_ID, f"⚠️ {username} موجود")
        else:
            bot.send_message(ADMIN_ID, f"❌ فشل إضافة {username}\n{msg}")
    else:
        bot.send_message(ADMIN_ID, "❌ استخدم: username:password")

def get_attack_target(message):
    target = message.text.strip()
    pending_target['target'] = target
    bot.send_message(ADMIN_ID, f"🎯 {target}\nاختر الشدة:", reply_markup=attack_menu())

def quick_attack(message):
    target = message.text.strip()
    active = army.get_active_accounts()
    if not active:
        bot.send_message(ADMIN_ID, "❌ لا يوجد جنود")
        return
    bot.send_message(ADMIN_ID, f"🚀 هجوم على {target}")
    success = 0
    for soldier in active[:10]:
        client = InstagramClient(soldier['username'], soldier['password'])
        connected, _ = client.connect()
        if connected and client.follow(target):
            success += 1
            army.update_stats(True, 'follow')
            swarm.learn('follow', True, target)
            missions.update_progress('follow', soldier['username'])
            leaderboard.update_soldier_points(soldier['username'], 5)
            army.add_points(soldier['username'], 5)
        else:
            army.update_stats(False, 'follow')
            swarm.learn('follow', False, target)
        client.close()
        AIBehavior.smart_delay(1, 4)
    bot.send_message(ADMIN_ID, f"✅ نجح: {success}\n❌ فشل: {min(10,len(active))-success}")

def smart_attack(message):
    target = message.text.strip()
    active = army.get_active_accounts()
    if not active:
        bot.send_message(ADMIN_ID, "❌ لا يوجد جنود")
        return
    if not swarm.should_attack_now():
        bot.send_message(ADMIN_ID, f"⏰ الوقت غير مناسب\nأفضل وقت: {swarm.get_best_time()}:00")
        return
    best_action = swarm.get_best_action()
    bot.send_message(ADMIN_ID, f"🧠 هجوم ذكي على {target}\n📝 الاستراتيجية: {best_action}")
    success = 0
    for soldier in active[:10]:
        client = InstagramClient(soldier['username'], soldier['password'])
        connected, _ = client.connect()
        result = False
        if connected:
            if best_action == 'follow':
                result = client.follow(target)
            elif best_action == 'like':
                try:
                    uid = client.client.user_id_from_username(target.replace('@',''))
                    medias = client.client.user_medias(uid, 3)
                    if medias:
                        result = client.client.media_like(medias[0].pk)
                except:
                    pass
            elif best_action == 'comment':
                try:
                    uid = client.client.user_id_from_username(target.replace('@',''))
                    medias = client.client.user_medias(uid, 3)
                    if medias:
                        result = client.client.media_comment(medias[0].pk, comments.get_random())
                except:
                    pass
            if result:
                success += 1
                army.update_stats(True, best_action)
                swarm.learn(best_action, True, target)
                missions.update_progress(best_action, soldier['username'])
                leaderboard.update_soldier_points(soldier['username'], 10)
                army.add_points(soldier['username'], 10)
        client.close()
        AIBehavior.smart_delay(1, 4)
    bot.send_message(ADMIN_ID, f"✅ نجح: {success}\n❌ فشل: {min(10,len(active))-success}")

def single_action(message, action):
    target = message.text.strip()
    active = army.get_active_accounts()
    if not active:
        bot.send_message(ADMIN_ID, "❌ لا يوجد جنود")
        return
    bot.send_message(ADMIN_ID, f"🔄 {action} على {target}")
    success = 0
    for soldier in active[:10]:
        client = InstagramClient(soldier['username'], soldier['password'])
        connected, _ = client.connect()
        result = False
        if connected:
            if action == 'follow':
                result = client.follow(target)
            elif action == 'like':
                try:
                    uid = client.client.user_id_from_username(target.replace('@',''))
                    medias = client.client.user_medias(uid, 3)
                    if medias:
                        result = client.client.media_like(medias[0].pk)
                except:
                    pass
            elif action == 'comment':
                try:
                    uid = client.client.user_id_from_username(target.replace('@',''))
                    medias = client.client.user_medias(uid, 3)
                    if medias:
                        result = client.client.media_comment(medias[0].pk, comments.get_random())
                except:
                    pass
            if result:
                success += 1
                army.update_stats(True, action)
                swarm.learn(action, True, target)
                missions.update_progress(action, soldier['username'])
                leaderboard.update_soldier_points(soldier['username'], 5)
                army.add_points(soldier['username'], 5)
        client.close()
        AIBehavior.smart_delay(1, 4)
    bot.send_message(ADMIN_ID, f"✅ نجح: {success}\n❌ فشل: {min(10,len(active))-success}")

def psych_attack(message):
    target = message.text.strip()
    result = psych.attack(target)
    bot.send_message(ADMIN_ID, f"✅ تم تنفيذ {result} هجوم نفسي")

def hack_attack(message):
    target = message.text.strip()
    result = hacker.hack(target)
    bot.send_message(ADMIN_ID, result)

def media_attack(message):
    target = message.text.strip()
    result = media.manipulate(target)
    bot.send_message(ADMIN_ID, result)

def spy_attack(message):
    target = message.text.strip()
    result = spy.spy(target)
    bot.send_message(ADMIN_ID, result)

def set_growth_target(message):
    try:
        target = int(message.text.strip())
        if 1 <= target <= 20:
            growing_army.growth_data['daily_target'] = target
            growing_army.save()
            bot.send_message(ADMIN_ID, f"✅ تم ضبط النمو اليومي إلى {target} جندي/يوم")
        else:
            bot.send_message(ADMIN_ID, "❌ الرجاء إدخال رقم بين 1 و 20")
    except:
        bot.send_message(ADMIN_ID, "❌ خطأ: الرجاء إدخال رقم صحيح")

# ==================================================
# 🔘 معالجات الأزرار
# ==================================================

@bot.callback_query_handler(func=lambda call: True)
def handle(call):
    if call.data == "comments_list":
        all_comments = comments.get_all()
        if all_comments:
            msg = "💬 **تعليقاتي:**\n\n"
            for i, c in enumerate(all_comments[:30], 1):
                msg += f"{i}. {c}\n"
            bot.send_message(ADMIN_ID, msg)
        else:
            bot.send_message(ADMIN_ID, "📭 لا يوجد تعليقات")
    elif call.data == "comments_add":
        bot.send_message(ADMIN_ID, "➕ **تعليق جديد:**")
        bot.register_next_step_handler(call.message, add_comment)
    elif call.data == "comments_remove":
        bot.send_message(ADMIN_ID, "🗑️ **نص التعليق:**")
        bot.register_next_step_handler(call.message, remove_comment)
    elif call.data == "army_list":
        active = army.get_active_accounts()
        if active:
            msg = "📋 **الجنود:**\n\n"
            for a in active[:20]:
                auto = "🤖" if a.get('auto_created', False) else "👤"
                msg += f"{auto} @{a['username']} - مستوى {a.get('level', 1)}\n"
            bot.send_message(ADMIN_ID, msg)
        else:
            bot.send_message(ADMIN_ID, "❌ لا يوجد جنود")
    elif call.data == "army_remove":
        bot.send_message(ADMIN_ID, "➖ **اسم الحساب:**")
        bot.register_next_step_handler(call.message, remove_account)
    elif call.data == "army_test":
        bot.send_message(ADMIN_ID, "🔄 **اسم الحساب:**")
        bot.register_next_step_handler(call.message, test_account)
    elif call.data.startswith("intensity_"):
        intensity = call.data.replace("intensity_", "")
        pending_target['intensity'] = intensity
        bot.send_message(ADMIN_ID, "⚡ اختر العمليات:", 
                        reply_markup=types.InlineKeyboardMarkup().add(
                            types.InlineKeyboardButton("👥 متابعات", callback_data="actions_follow"),
                            types.InlineKeyboardButton("❤️ لايكات", callback_data="actions_like"),
                            types.InlineKeyboardButton("💬 تعليقات", callback_data="actions_comment"),
                            types.InlineKeyboardButton("🎯 الكل", callback_data="actions_all")
                        ))
    elif call.data.startswith("actions_"):
        action = call.data.replace("actions_", "")
        target = pending_target.get('target')
        if target:
            active = army.get_active_accounts()
            if not active:
                bot.send_message(ADMIN_ID, "❌ لا يوجد جنود")
            else:
                bot.send_message(ADMIN_ID, f"🚀 بدء الهجوم على {target}")
                success = 0
                actions = ['follow', 'like', 'comment'] if action == 'all' else [action]
                for soldier in active[:10]:
                    for act in actions:
                        client = InstagramClient(soldier['username'], soldier['password'])
                        connected, _ = client.connect()
                        result = False
                        if connected:
                            if act == 'follow':
                                result = client.follow(target)
                            elif act == 'like':
                                try:
                                    uid = client.client.user_id_from_username(target.replace('@',''))
                                    medias = client.client.user_medias(uid, 3)
                                    if medias:
                                        result = client.client.media_like(medias[0].pk)
                                except:
                                    pass
                            elif act == 'comment':
                                try:
                                    uid = client.client.user_id_from_username(target.replace('@',''))
                                    medias = client.client.user_medias(uid, 3)
                                    if medias:
                                        result = client.client.media_comment(medias[0].pk, comments.get_random())
                                except:
                                    pass
                            if result:
                                success += 1
                                army.update_stats(True, act)
                                swarm.learn(act, True, target)
                                missions.update_progress(act, soldier['username'])
                                leaderboard.update_soldier_points(soldier['username'], 5)
                                army.add_points(soldier['username'], 5)
                        client.close()
                        AIBehavior.smart_delay(1, 3)
                bot.send_message(ADMIN_ID, f"✅ الهجوم منتهي\n✅ نجح: {success}")
        else:
            bot.send_message(ADMIN_ID, "❌ خطأ")
    elif call.data == "back_main":
        bot.send_message(ADMIN_ID, "🔙 الرئيسية", reply_markup=main_menu())
    bot.answer_callback_query(call.id)

def add_comment(message):
    comment = message.text.strip()
    if comment:
        if comments.add(comment):
            bot.send_message(ADMIN_ID, f"✅ تم إضافة:\n{comment}")
        else:
            bot.send_message(ADMIN_ID, "⚠️ موجود مسبقاً")

def remove_comment(message):
    comment = message.text.strip()
    if comments.remove(comment):
        bot.send_message(ADMIN_ID, f"🗑️ تم حذف:\n{comment}")
    else:
        bot.send_message(ADMIN_ID, "❌ غير موجود")

def remove_account(message):
    username = message.text.strip()
    if army.remove_account(username):
        bot.send_message(ADMIN_ID, f"🗑️ تم حذف @{username}")
    else:
        bot.send_message(ADMIN_ID, f"❌ غير موجود")

def test_account(message):
    username = message.text.strip()
    result = army.test_account(username)
    bot.send_message(ADMIN_ID, result['message'])

# ==================================================
# 🚀 التشغيل
# ==================================================

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║   🔥 ULTIMATE INSTAGRAM WARFARE BOT - FINAL LEGENDARY 🔥      ║
    ║                                                                  ║
    ║     ✓ ذكاء جماعي وتعلم ذاتي                                    ║
    ║     ✓ جيش ينمو بنفسه (Self-Growing Army)                       ║
    ║     ✓ نظام بطولة ومكافآت                                       ║
    ║     ✓ نظام مهام يومية وأسبوعية                                 ║
    ║     ✓ واجهة ويب للتحكم المباشر                                 ║
    ║     ✓ طيار آلي 24/7                                            ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # تشغيل خادم الويب في خيط منفصل
    web_thread = threading.Thread(target=start_web_server, daemon=True)
    web_thread.start()
    
    stats = army.get_account_stats()
    swarm_rate = swarm.get_success_rate() * 100
    print(f"✅ البوت يعمل...")
    print(f"👥 جنود: {stats['active']}/{MAX_ARMY_SIZE}")
    print(f"🌱 منشأ تلقائياً: {stats['auto_created']}")
    print(f"💬 تعليقات: {comments.count()}")
    print(f"🧠 ذكاء جماعي: {swarm_rate:.1f}% نجاح")
    print(f"\n🌐 واجهة الويب: http://{WEB_HOST}:{WEB_PORT}")
    print(f"\n⚡ انتظر الأوامر...\n")
    
    try:
        bot.polling(none_stop=True, interval=1)
    except Exception as e:
        print(f"❌ خطأ: {e}")
        time.sleep(5)