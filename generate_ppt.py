import sys
import os
import subprocess

# Self-install python-pptx if it is not installed
try:
    import pptx
except ImportError:
    print("python-pptx not found. Installing now...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-pptx"])
    import pptx

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# Color Palette Definitions
COLOR_PRIMARY_DARK = RGBColor(13, 92, 117)     # Deep Teal (#0D5C75)
COLOR_SECONDARY = RGBColor(46, 125, 50)       # Emerald Green (#2E7D32)
COLOR_ACCENT = RGBColor(230, 81, 0)           # Amber/Coral (#E65100)
COLOR_TEXT_DARK = RGBColor(44, 62, 80)        # Dark Slate (#2C3E50)
COLOR_TEXT_LIGHT = RGBColor(240, 240, 240)    # Soft White
COLOR_TEXT_MUTED = RGBColor(110, 120, 130)    # Muted Slate
COLOR_BG_LIGHT = RGBColor(250, 252, 252)      # Off-white / Mint Hue
COLOR_CARD_BG = RGBColor(240, 247, 246)       # Soft Teal/Gray Card Bg
COLOR_WHITE = RGBColor(255, 255, 255)

def set_slide_background(slide, color):
    """Sets a solid color background for the slide."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_header(slide, title_text):
    """Adds a standard header with title and decorative bottom bar for content slides."""
    # Textbox for title
    tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.73), Inches(0.8))
    tf = tx_box.text_frame
    tf.word_wrap = True
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.margin_left = 0
    tf.margin_right = 0
    
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = 'Calibri'
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_DARK
    
    # Decorative line under header
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.3), Inches(1.8), Inches(0.06)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_SECONDARY
    line.line.fill.background()

def create_card_shape(slide, left, top, width, height, bg_color=COLOR_CARD_BG, border_color=None):
    """Creates a rectangle shape to act as a visual background card."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(1.5)
    else:
        card.line.fill.background()
    return card

def add_bullet_points(tf, bullet_list, default_font_size=16, is_bold_headers=True):
    """
    Formats and adds bullet points to a text frame.
    Supports a mini-syntax where **text** makes a portion bold.
    """
    for index, text in enumerate(bullet_list):
        if index == 0 and len(tf.paragraphs[0].text) == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
            
        p.space_after = Pt(10)
        p.level = 0
        
        # Check if it starts with a dash/tab level
        if text.startswith("  - "):
            p.level = 1
            text = text[4:]
            p.space_after = Pt(6)
        elif text.startswith("- "):
            text = text[2:]

        # Custom bold text parsing (**text**)
        parts = text.split("**")
        for i, part in enumerate(parts):
            run = p.add_run()
            run.text = part
            run.font.name = 'Calibri'
            run.font.size = Pt(default_font_size - 2 if p.level == 1 else default_font_size)
            run.font.color.rgb = COLOR_TEXT_DARK
            if i % 2 == 1:
                run.font.bold = True
                if p.level == 0 and is_bold_headers and len(parts) > 1 and parts[0] == "":
                    # If the entire beginning is bold, let's keep it primary color or accent
                    run.font.color.rgb = COLOR_PRIMARY_DARK

def generate_presentation():
    prs = Presentation()
    
    # Set to 16:9 Widescreen standard layout
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    
    blank_slide_layout = prs.slide_layouts[6]
    
    # ==========================================
    # SLIDE 1: Title Slide (Dark Theme)
    # ==========================================
    slide_1 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_1, COLOR_PRIMARY_DARK)
    
    # Subtle geometric decorative background shape on the left
    bg_decor = slide_1.shapes.add_shape(
        MSO_SHAPE.RIGHT_TRIANGLE, Inches(-1), Inches(-1), Inches(6), Inches(9.5)
    )
    bg_decor.fill.solid()
    bg_decor.fill.fore_color.rgb = RGBColor(10, 80, 102) # Slightly darker teal
    bg_decor.line.fill.background()
    bg_decor.rotation = 180
    
    # Title Text Frame
    title_box = slide_1.shapes.add_textbox(Inches(1.5), Inches(2.2), Inches(10.33), Inches(3.5))
    tf = title_box.text_frame
    tf.word_wrap = True
    
    p1 = tf.paragraphs[0]
    p1.text = "MediTrack"
    p1.font.name = 'Calibri'
    p1.font.size = Pt(64)
    p1.font.bold = True
    p1.font.color.rgb = COLOR_WHITE
    p1.space_after = Pt(5)
    
    p2 = tf.add_paragraph()
    p2.text = "Medicine Reminder & Adherence Tracking App"
    p2.font.name = 'Calibri'
    p2.font.size = Pt(24)
    p2.font.color.rgb = RGBColor(170, 220, 220)  # Pale mint
    p2.space_after = Pt(45)
    
    p3 = tf.add_paragraph()
    p3.text = "Track: Healthcare  |  Tech: Python (Flask) · Firebase · PWA\nBuilt by: MediTrack Team  |  Hackathon 2026"
    p3.font.name = 'Calibri'
    p3.font.size = Pt(14)
    p3.font.color.rgb = COLOR_TEXT_LIGHT
    
    # Accent dot
    dot = slide_1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(6.8), Inches(2.2), Inches(0.4), Inches(0.4))
    dot.fill.solid()
    dot.fill.fore_color.rgb = COLOR_ACCENT
    dot.line.fill.background()

    # ==========================================
    # SLIDE 2: The Problem (Light Theme - Highlight Boxes)
    # ==========================================
    slide_2 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_2, COLOR_BG_LIGHT)
    add_header(slide_2, "The Problem: Medication Non-Adherence")
    
    # Left Card: Big Stat Callout
    stat_card = create_card_shape(slide_2, Inches(0.8), Inches(1.8), Inches(4.5), Inches(4.8), bg_color=COLOR_PRIMARY_DARK)
    stat_tf = stat_card.text_frame
    stat_tf.word_wrap = True
    stat_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    stat_tf.margin_left = Inches(0.4)
    stat_tf.margin_right = Inches(0.4)
    
    p_stat_num = stat_tf.paragraphs[0]
    p_stat_num.text = "50%"
    p_stat_num.font.name = 'Calibri'
    p_stat_num.font.size = Pt(72)
    p_stat_num.font.bold = True
    p_stat_num.font.color.rgb = COLOR_ACCENT
    p_stat_num.alignment = PP_ALIGN.CENTER
    
    p_stat_lbl = stat_tf.add_paragraph()
    p_stat_lbl.text = "of chronic disease patients do not take their medications as prescribed."
    p_stat_lbl.font.name = 'Calibri'
    p_stat_lbl.font.size = Pt(18)
    p_stat_lbl.font.bold = True
    p_stat_lbl.font.color.rgb = COLOR_WHITE
    p_stat_lbl.alignment = PP_ALIGN.CENTER
    p_stat_lbl.space_after = Pt(20)
    
    p_stat_sub = stat_tf.add_paragraph()
    p_stat_sub.text = "Results in ~125,000 preventable deaths and $300 Billion in annual costs in the US alone."
    p_stat_sub.font.name = 'Calibri'
    p_stat_sub.font.size = Pt(13)
    p_stat_sub.font.color.rgb = COLOR_TEXT_LIGHT
    p_stat_sub.alignment = PP_ALIGN.CENTER
    
    # Right Text: Key Pain Points
    pain_points_box = slide_2.shapes.add_textbox(Inches(5.8), Inches(1.8), Inches(6.7), Inches(4.8))
    pp_tf = pain_points_box.text_frame
    pp_tf.word_wrap = True
    
    p_intro = pp_tf.paragraphs[0]
    p_intro.text = "Why do patients struggle with consistency?"
    p_intro.font.name = 'Calibri'
    p_intro.font.size = Pt(22)
    p_intro.font.bold = True
    p_intro.font.color.rgb = COLOR_PRIMARY_DARK
    p_intro.space_after = Pt(15)
    
    bullets_s2 = [
        "**Forgetfulness:** Busy lives and daily distractions cause people to simply forget.",
        "**Complex Schedules:** Taking 3-4 different pills at varying times makes tracking extremely confusing.",
        "**No Visual Feedback:** Unlike fitness tracking apps, patients never 'see' their consistency improvements.",
        "**Basic Alarms Fail:** Regular phone alarms are easily dismissed and do not maintain historical logs or follow-ups.",
        "**Lack of Motivation:** Sticking to a long regimen feels isolated and unrewarding without positive feedback loops."
    ]
    add_bullet_points(pp_tf, bullets_s2, default_font_size=16)

    # ==========================================
    # SLIDE 3: The Solution (Light Theme - Split Column Comparison)
    # ==========================================
    slide_3 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_3, COLOR_BG_LIGHT)
    add_header(slide_3, "Our Solution: MediTrack App")
    
    # Core Pitch Box (Top sub-header)
    pitch_box = slide_3.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.73), Inches(0.8))
    pitch_tf = pitch_box.text_frame
    pitch_tf.word_wrap = True
    p_pitch = pitch_tf.paragraphs[0]
    p_pitch.text = "A mobile-first, installable PWA that transforms medication tracking from a chore into a rewarding habit."
    p_pitch.font.name = 'Calibri'
    p_pitch.font.size = Pt(18)
    p_pitch.font.italic = True
    p_pitch.font.color.rgb = COLOR_TEXT_DARK
    
    # Left Column: Standard Alarms
    create_card_shape(slide_3, Inches(0.8), Inches(2.5), Inches(5.6), Inches(4.2), bg_color=COLOR_WHITE, border_color=RGBColor(230, 230, 230))
    col1_box = slide_3.shapes.add_textbox(Inches(1.0), Inches(2.7), Inches(5.2), Inches(3.8))
    col1_tf = col1_box.text_frame
    col1_tf.word_wrap = True
    
    p_c1_h = col1_tf.paragraphs[0]
    p_c1_h.text = "Standard Alarm Apps"
    p_c1_h.font.name = 'Calibri'
    p_c1_h.font.size = Pt(20)
    p_c1_h.font.bold = True
    p_c1_h.font.color.rgb = COLOR_TEXT_MUTED
    p_c1_h.space_after = Pt(15)
    
    bullets_s3_1 = [
        "**One-off alert** with no follow-up if dismissed.",
        "**Zero adherence tracking** or historical analytics.",
        "**No distinction** between taken, skipped, or snoozed doses.",
        "**No extra utilities** like emergency contacts or water intake tracking.",
        "**Requires constant internet** for cloud-dependent apps."
    ]
    add_bullet_points(col1_tf, bullets_s3_1, default_font_size=15)
    
    # Right Column: MediTrack (Primary Accent Highlighted)
    create_card_shape(slide_3, Inches(6.9), Inches(2.5), Inches(5.6), Inches(4.2), bg_color=COLOR_CARD_BG, border_color=COLOR_PRIMARY_DARK)
    col2_box = slide_3.shapes.add_textbox(Inches(7.1), Inches(2.7), Inches(5.2), Inches(3.8))
    col2_tf = col2_box.text_frame
    col2_tf.word_wrap = True
    
    p_c2_h = col2_tf.paragraphs[0]
    p_c2_h.text = "MediTrack Adherence App"
    p_c2_h.font.name = 'Calibri'
    p_c2_h.font.size = Pt(20)
    p_c2_h.font.bold = True
    p_c2_h.font.color.rgb = COLOR_PRIMARY_DARK
    p_c2_h.space_after = Pt(15)
    
    bullets_s3_2 = [
        "**Interactive notifications** supporting Take / Skip / Snooze actions directly.",
        "**Full audit trail** logs timestamped actions for every scheduled dose.",
        "**Adherence metrics** dynamically visualize weekly/monthly scores.",
        "**Integrated health features** like emergency speed dial and water tracker.",
        "**Offline accessibility** supported natively by PWA caching."
    ]
    add_bullet_points(col2_tf, bullets_s3_2, default_font_size=15)

    # ==========================================
    # SLIDE 4: Key Features - Core Flow (Light Theme - 3 Cards)
    # ==========================================
    slide_4 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_4, COLOR_BG_LIGHT)
    add_header(slide_4, "Key Features: Core Application Flow")
    
    card_width = Inches(3.64)
    card_height = Inches(4.8)
    card_top = Inches(1.8)
    
    # Card 1: Auth & Dashboard
    create_card_shape(slide_4, Inches(0.8), card_top, card_width, card_height, bg_color=COLOR_WHITE)
    box1 = slide_4.shapes.add_textbox(Inches(0.95), Inches(1.95), card_width - Inches(0.3), card_height - Inches(0.3))
    tf1 = box1.text_frame
    tf1.word_wrap = True
    tf1.paragraphs[0].text = "1. Auth & Dashboard"
    tf1.paragraphs[0].font.name = 'Calibri'
    tf1.paragraphs[0].font.size = Pt(18)
    tf1.paragraphs[0].font.bold = True
    tf1.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    tf1.paragraphs[0].space_after = Pt(12)
    bullets_s4_1 = [
        "**Secure Authentication:** Signup, login, password reset working with Firebase.",
        "**Zero-Setup Demo Mode:** In-memory fallback allows instant testing.",
        "**Daily Overview:** Shows active medicine schedules categorized by times.",
        "**Consistency Streak:** Streak counter gamifies adherence habits."
    ]
    add_bullet_points(tf1, bullets_s4_1, default_font_size=14)
    
    # Card 2: Medicine Management
    create_card_shape(slide_4, Inches(4.84), card_top, card_width, card_height, bg_color=COLOR_WHITE)
    box2 = slide_4.shapes.add_textbox(Inches(4.99), Inches(1.95), card_width - Inches(0.3), card_height - Inches(0.3))
    tf2 = box2.text_frame
    tf2.word_wrap = True
    tf2.paragraphs[0].text = "2. Med Management"
    tf2.paragraphs[0].font.name = 'Calibri'
    tf2.paragraphs[0].font.size = Pt(18)
    tf2.paragraphs[0].font.bold = True
    tf2.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    tf2.paragraphs[0].space_after = Pt(12)
    bullets_s4_2 = [
        "**Full CRUD System:** Seamless add, edit, and delete capability.",
        "**Smart Autocomplete:** Populates dosage from 40+ common medications.",
        "**Flexible Scheduling:** Custom dosage, start/end dates, and frequencies.",
        "**Clean UI Cards:** Displays prescriptions using a glassmorphism style."
    ]
    add_bullet_points(tf2, bullets_s4_2, default_font_size=14)
    
    # Card 3: Interactive Reminders
    create_card_shape(slide_4, Inches(8.88), card_top, card_width, card_height, bg_color=COLOR_CARD_BG, border_color=COLOR_SECONDARY)
    box3 = slide_4.shapes.add_textbox(Inches(9.03), Inches(1.95), card_width - Inches(0.3), card_height - Inches(0.3))
    tf3 = box3.text_frame
    tf3.word_wrap = True
    tf3.paragraphs[0].text = "3. Interactive Alerts"
    tf3.paragraphs[0].font.name = 'Calibri'
    tf3.paragraphs[0].font.size = Pt(18)
    tf3.paragraphs[0].font.bold = True
    tf3.paragraphs[0].font.color.rgb = COLOR_SECONDARY
    tf3.paragraphs[0].space_after = Pt(12)
    bullets_s4_3 = [
        "**Service Worker Push:** Browser alerts trigger even when app is closed.",
        "**Interactive Buttons:** Take, Snooze, or Skip options in the popup.",
        "**Smart Snooze:** Reschedules warning after 10 min if snoozed.",
        "**Audit Logs:** Records actual action and timestamp to Firestore."
    ]
    add_bullet_points(tf3, bullets_s4_3, default_font_size=14)

    # ==========================================
    # SLIDE 5: Key Features - Analytics & Engagement (Light Theme - 3 Cards)
    # ==========================================
    slide_5 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_5, COLOR_BG_LIGHT)
    add_header(slide_5, "Key Features: Insights & Engagement")
    
    # Card 1: Adherence Analytics
    create_card_shape(slide_5, Inches(0.8), card_top, card_width, card_height, bg_color=COLOR_CARD_BG, border_color=COLOR_PRIMARY_DARK)
    box5_1 = slide_5.shapes.add_textbox(Inches(0.95), Inches(1.95), card_width - Inches(0.3), card_height - Inches(0.3))
    tf5_1 = box5_1.text_frame
    tf5_1.word_wrap = True
    tf5_1.paragraphs[0].text = "Adherence Analytics"
    tf5_1.paragraphs[0].font.name = 'Calibri'
    tf5_1.paragraphs[0].font.size = Pt(18)
    tf5_1.paragraphs[0].font.bold = True
    tf5_1.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    tf5_1.paragraphs[0].space_after = Pt(12)
    bullets_s5_1 = [
        "**Visual Dashboards:** Built using Chart.js to render beautiful graphs.",
        "**Weekly & Monthly Trends:** Monitors overall score over 7 and 30 days.",
        "**Missed Meds Insights:** Highlights specific pills frequently missed.",
        "**Temporal Analysis:** pinpoints weekend vs weekday misses."
    ]
    add_bullet_points(tf5_1, bullets_s5_1, default_font_size=14)
    
    # Card 2: Engagement Loops
    create_card_shape(slide_5, Inches(4.84), card_top, card_width, card_height, bg_color=COLOR_WHITE)
    box5_2 = slide_5.shapes.add_textbox(Inches(4.99), Inches(1.95), card_width - Inches(0.3), card_height - Inches(0.3))
    tf5_2 = box5_2.text_frame
    tf5_2.word_wrap = True
    tf5_2.paragraphs[0].text = "Habits & Engagement"
    tf5_2.paragraphs[0].font.name = 'Calibri'
    tf5_2.paragraphs[0].font.size = Pt(18)
    tf5_2.paragraphs[0].font.bold = True
    tf5_2.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    tf5_2.paragraphs[0].space_after = Pt(12)
    bullets_s5_2 = [
        "**Water Intake Tracker:** Incremental glass counter with dynamic goals.",
        "**Streaks & Goals:** Motivates compliance via daily target milestones.",
        "**Educational Tips:** Rotates a library of 30+ health and medication tips.",
        "**Interactive Modals:** Encourages compliance when user logs in."
    ]
    add_bullet_points(tf5_2, bullets_s5_2, default_font_size=14)
    
    # Card 3: Offline & Emergency
    create_card_shape(slide_5, Inches(8.88), card_top, card_width, card_height, bg_color=COLOR_WHITE)
    box5_3 = slide_5.shapes.add_textbox(Inches(9.03), Inches(1.95), card_width - Inches(0.3), card_height - Inches(0.3))
    tf5_3 = box5_3.text_frame
    tf5_3.word_wrap = True
    tf5_3.paragraphs[0].text = "PWA & Emergency Dial"
    tf5_3.paragraphs[0].font.name = 'Calibri'
    tf5_3.paragraphs[0].font.size = Pt(18)
    tf5_3.paragraphs[0].font.bold = True
    tf5_3.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    tf5_3.paragraphs[0].space_after = Pt(12)
    bullets_s5_3 = [
        "**PWA Standalone Mode:** Installable on Android, iOS, and PC.",
        "**Offline Caching:** Caches core static styles, scripts, and views.",
        "**Emergency Contacts:** One-click speed dial buttons in sidebars.",
        "**Instant Loading:** Local cache loads pages immediately."
    ]
    add_bullet_points(tf5_3, bullets_s5_3, default_font_size=14)

    # ==========================================
    # SLIDE 6: Architecture & Tech Stack (Light Theme - Split Layout)
    # ==========================================
    slide_6 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_6, COLOR_BG_LIGHT)
    add_header(slide_6, "Technical Architecture & Dual-Mode DB")
    
    # Left Box: Tech Stack Table / List
    create_card_shape(slide_6, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=COLOR_WHITE)
    left_stack_box = slide_6.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(5.2), Inches(4.4))
    ls_tf = left_stack_box.text_frame
    ls_tf.word_wrap = True
    
    p_ls_h = ls_tf.paragraphs[0]
    p_ls_h.text = "Optimized Tech Stack"
    p_ls_h.font.name = 'Calibri'
    p_ls_h.font.size = Pt(20)
    p_ls_h.font.bold = True
    p_ls_h.font.color.rgb = COLOR_PRIMARY_DARK
    p_ls_h.space_after = Pt(15)
    
    bullets_s6_1 = [
        "**Backend:** Python 3.8+, Flask framework (Modular Blueprints).",
        "**Database Admin:** Firebase Admin SDK & Firestore NoSQL DB.",
        "**Frontend Views:** HTML5 and Jinja2 template rendering.",
        "**Styling System:** Vanilla CSS3 variables with Dark Mode theme support.",
        "**Charts Engine:** Chart.js version 4 for detailed rendering.",
        "**Asset Management:** PWA manifest and service worker caching."
    ]
    add_bullet_points(ls_tf, bullets_s6_1, default_font_size=15)
    
    # Right Box: Architectural Decisions
    create_card_shape(slide_6, Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=COLOR_CARD_BG, border_color=COLOR_SECONDARY)
    right_arch_box = slide_6.shapes.add_textbox(Inches(7.1), Inches(2.0), Inches(5.2), Inches(4.4))
    ra_tf = right_arch_box.text_frame
    ra_tf.word_wrap = True
    
    p_ra_h = ra_tf.paragraphs[0]
    p_ra_h.text = "Dual-Mode Architecture"
    p_ra_h.font.name = 'Calibri'
    p_ra_h.font.size = Pt(20)
    p_ra_h.font.bold = True
    p_ra_h.font.color.rgb = COLOR_SECONDARY
    p_ra_h.space_after = Pt(15)
    
    bullets_s6_2 = [
        "**Unified Interfaces:** Services encapsulate all data access tasks.",
        "**In-Memory Demo:** Running `DEMO_MODE=True` stores records locally in Python data structures.",
        "  - *Impact:* Judges bypass complicated serviceAccountKey configurations and evaluate immediately.",
        "**Firebase Production:** Set `DEMO_MODE=False` for scalable persistence.",
        "  - *Impact:* Plugs directly into live cloud Firestore databases.",
        "**No Framework Overhead:** Avoiding React/Vite saved hours of configurations under pressure."
    ]
    add_bullet_points(ra_tf, bullets_s6_2, default_font_size=14)

    # ==========================================
    # SLIDE 7: Database Schema (Light Theme - Structured Columns)
    # ==========================================
    slide_7 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_7, COLOR_BG_LIGHT)
    add_header(slide_7, "Database Design (NoSQL Firestore)")
    
    col_w = Inches(3.64)
    col_h = Inches(4.8)
    col_t = Inches(1.8)
    
    # Column 1: Users
    create_card_shape(slide_7, Inches(0.8), col_t, col_w, col_h, bg_color=COLOR_WHITE)
    db_box1 = slide_7.shapes.add_textbox(Inches(0.95), Inches(1.95), col_w - Inches(0.3), col_h - Inches(0.3))
    db_tf1 = db_box1.text_frame
    db_tf1.word_wrap = True
    db_tf1.paragraphs[0].text = "users Collection"
    db_tf1.paragraphs[0].font.name = 'Calibri'
    db_tf1.paragraphs[0].font.size = Pt(18)
    db_tf1.paragraphs[0].font.bold = True
    db_tf1.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    db_tf1.paragraphs[0].space_after = Pt(12)
    bullets_s7_1 = [
        "**uid:** Unique identifier string.",
        "**name:** User display name.",
        "**email:** Linked account email.",
        "**emergencyContacts:** Array of name-phone dictionaries.",
        "**preferences:** Theme config object."
    ]
    add_bullet_points(db_tf1, bullets_s7_1, default_font_size=14)
    
    # Column 2: Medicines
    create_card_shape(slide_7, Inches(4.84), col_t, col_w, col_h, bg_color=COLOR_WHITE)
    db_box2 = slide_7.shapes.add_textbox(Inches(4.99), Inches(1.95), col_w - Inches(0.3), col_h - Inches(0.3))
    db_tf2 = db_box2.text_frame
    db_tf2.word_wrap = True
    db_tf2.paragraphs[0].text = "medicines Collection"
    db_tf2.paragraphs[0].font.name = 'Calibri'
    db_tf2.paragraphs[0].font.size = Pt(18)
    db_tf2.paragraphs[0].font.bold = True
    db_tf2.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    db_tf2.paragraphs[0].space_after = Pt(12)
    bullets_s7_2 = [
        "**medicineId:** Autogenerated ID.",
        "**userId:** Owner user association.",
        "**medicineName:** Name string.",
        "**dosage & type:** Quantity & unit details.",
        "**reminderTimes:** String array, e.g., `['08:00', '20:00']`.",
        "**status:** active / paused."
    ]
    add_bullet_points(db_tf2, bullets_s7_2, default_font_size=14)
    
    # Column 3: History
    create_card_shape(slide_7, Inches(8.88), col_t, col_w, col_h, bg_color=COLOR_CARD_BG)
    db_box3 = slide_7.shapes.add_textbox(Inches(9.03), Inches(1.95), col_w - Inches(0.3), col_h - Inches(0.3))
    db_tf3 = db_box3.text_frame
    db_tf3.word_wrap = True
    db_tf3.paragraphs[0].text = "history Collection"
    db_tf3.paragraphs[0].font.name = 'Calibri'
    db_tf3.paragraphs[0].font.size = Pt(18)
    db_tf3.paragraphs[0].font.bold = True
    db_tf3.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    db_tf3.paragraphs[0].space_after = Pt(12)
    bullets_s7_3 = [
        "**historyId:** Autogenerated ID.",
        "**userId / medicineId:** Relational foreign keys.",
        "**scheduledTime / actionTime:** Compliance timestamps.",
        "**action:** taken / skipped.",
        "**date:** ISO date (YYYY-MM-DD)."
    ]
    add_bullet_points(db_tf3, bullets_s7_3, default_font_size=14)

    # ==========================================
    # SLIDE 8: Challenges We Overcame (Light Theme - Key Takeaways)
    # ==========================================
    slide_8 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_8, COLOR_BG_LIGHT)
    add_header(slide_8, "Challenges & Key Learnings")
    
    # Split Layout
    # Left: Challenges
    create_card_shape(slide_8, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=COLOR_WHITE)
    chall_box = slide_8.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(5.2), Inches(4.4))
    ch_tf = chall_box.text_frame
    ch_tf.word_wrap = True
    
    p_ch_h = ch_tf.paragraphs[0]
    p_ch_h.text = "Technical Challenges Faced"
    p_ch_h.font.name = 'Calibri'
    p_ch_h.font.size = Pt(20)
    p_ch_h.font.bold = True
    p_ch_h.font.color.rgb = COLOR_PRIMARY_DARK
    p_ch_h.space_after = Pt(15)
    
    bullets_s8_1 = [
        "**Reliable Push Notifications:** Handling service worker cycles and notification clicks consistently on varying OS constraints.",
        "**Double Database Logic:** Dual operations created complex services. Solved by putting internal checks directly inside service interfaces.",
        "**Responsiveness on Canvas:** Scaling Chart.js grids properly on small mobile viewports was problematic.",
        "**Theming Syncing:** synchronizing colors across 5 standalone stylesheet templates using uniform CSS root parameters."
    ]
    add_bullet_points(ch_tf, bullets_s8_1, default_font_size=14)
    
    # Right: Learnings
    create_card_shape(slide_8, Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=COLOR_CARD_BG, border_color=COLOR_PRIMARY_DARK)
    learn_box = slide_8.shapes.add_textbox(Inches(7.1), Inches(2.0), Inches(5.2), Inches(4.4))
    le_tf = learn_box.text_frame
    le_tf.word_wrap = True
    
    p_le_h = le_tf.paragraphs[0]
    p_le_h.text = "Key Takeaways"
    p_le_h.font.name = 'Calibri'
    p_le_h.font.size = Pt(20)
    p_le_h.font.bold = True
    p_le_h.font.color.rgb = COLOR_PRIMARY_DARK
    p_le_h.space_after = Pt(15)
    
    bullets_s8_2 = [
        "**Demo Mode Advantage:** Building zero-config in-memory modes increases presentation reliability under rigid hackathon time slots.",
        "**PWAs are Powerful:** Modern progressive structures provide near-native installation speeds without app store complications.",
        "**Structure Pays Off:** Clear separations (Routes vs Services) prevent massive debug time as scope expands.",
        "**Habit Loops Work:** Visual streak elements noticeably change test user engagement parameters."
    ]
    add_bullet_points(le_tf, bullets_s8_2, default_font_size=14)

    # ==========================================
    # SLIDE 9: Future Roadmap (Light Theme - Timeline / Cards)
    # ==========================================
    slide_9 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_9, COLOR_BG_LIGHT)
    add_header(slide_9, "Future Roadmap: Scaling MediTrack")
    
    # Three Roadmap Boxes representing Timeline
    box_w = Inches(3.64)
    box_h = Inches(4.8)
    box_t = Inches(1.8)
    
    # Near Term
    create_card_shape(slide_9, Inches(0.8), box_t, box_w, box_h, bg_color=COLOR_WHITE)
    rm_box1 = slide_9.shapes.add_textbox(Inches(0.95), Inches(1.95), box_w - Inches(0.3), box_h - Inches(0.3))
    rm_tf1 = rm_box1.text_frame
    rm_tf1.word_wrap = True
    rm_tf1.paragraphs[0].text = "Short-Term (Weeks)"
    rm_tf1.paragraphs[0].font.name = 'Calibri'
    rm_tf1.paragraphs[0].font.size = Pt(18)
    rm_tf1.paragraphs[0].font.bold = True
    rm_tf1.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    rm_tf1.paragraphs[0].space_after = Pt(12)
    bullets_s9_1 = [
        "**SMS/WhatsApp integration:** Send urgent alerts to families if doses are missed.",
        "**Interaction Checks:** Connect public APIs to check conflicts between prescriptions.",
        "**Export functionality:** Generate medical-grade PDF adherence reports for doctors."
    ]
    add_bullet_points(rm_tf1, bullets_s9_1, default_font_size=14)
    
    # Medium Term
    create_card_shape(slide_9, Inches(4.84), box_t, box_w, box_h, bg_color=COLOR_WHITE)
    rm_box2 = slide_9.shapes.add_textbox(Inches(4.99), Inches(1.95), box_w - Inches(0.3), box_h - Inches(0.3))
    rm_tf2 = rm_box2.text_frame
    rm_tf2.word_wrap = True
    rm_tf2.paragraphs[0].text = "Medium-Term (Months)"
    rm_tf2.paragraphs[0].font.name = 'Calibri'
    rm_tf2.paragraphs[0].font.size = Pt(18)
    rm_tf2.paragraphs[0].font.bold = True
    rm_tf2.paragraphs[0].font.color.rgb = COLOR_PRIMARY_DARK
    rm_tf2.paragraphs[0].space_after = Pt(12)
    bullets_s9_2 = [
        "**Prescription OCR Scanner:** Capture camera images to auto-populate pill parameters.",
        "**Shared Profiles:** Manage elderly dependents from main parent accounts.",
        "**Physician Portals:** Secure web consoles for doctor monitoring of compliance logs."
    ]
    add_bullet_points(rm_tf2, bullets_s9_2, default_font_size=14)
    
    # Long Term
    create_card_shape(slide_9, Inches(8.88), box_t, box_w, box_h, bg_color=COLOR_CARD_BG, border_color=COLOR_SECONDARY)
    rm_box3 = slide_9.shapes.add_textbox(Inches(9.03), Inches(1.95), box_w - Inches(0.3), box_h - Inches(0.3))
    rm_tf3 = rm_box3.text_frame
    rm_tf3.word_wrap = True
    rm_tf3.paragraphs[0].text = "Long-Term (Scale)"
    rm_tf3.paragraphs[0].font.name = 'Calibri'
    rm_tf3.paragraphs[0].font.size = Pt(18)
    rm_tf3.paragraphs[0].font.bold = True
    rm_tf3.paragraphs[0].font.color.rgb = COLOR_SECONDARY
    rm_tf3.paragraphs[0].space_after = Pt(12)
    bullets_s9_3 = [
        "**Smart Watch Syncing:** Native notification displays directly on wearable screens.",
        "**Pharmacy Refills:** Integrated pipelines to request refills automatically.",
        "**Hospital Partnerships:** Standard post-discharge management deployments."
    ]
    add_bullet_points(rm_tf3, bullets_s9_3, default_font_size=14)

    # ==========================================
    # SLIDE 10: Conclusion & Final Pitch (Dark Theme)
    # ==========================================
    slide_10 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide_10, COLOR_PRIMARY_DARK)
    
    # Background decoration (mirror of Slide 1)
    bg_decor10 = slide_10.shapes.add_shape(
        MSO_SHAPE.RIGHT_TRIANGLE, Inches(8.33), Inches(-1), Inches(6), Inches(9.5)
    )
    bg_decor10.fill.solid()
    bg_decor10.fill.fore_color.rgb = RGBColor(10, 80, 102)
    bg_decor10.line.fill.background()
    bg_decor10.rotation = 90
    
    # Text Box
    end_box = slide_10.shapes.add_textbox(Inches(1.5), Inches(1.8), Inches(10.33), Inches(4.5))
    tf10 = end_box.text_frame
    tf10.word_wrap = True
    
    p10_1 = tf10.paragraphs[0]
    p10_1.text = "MediTrack"
    p10_1.font.name = 'Calibri'
    p10_1.font.size = Pt(56)
    p10_1.font.bold = True
    p10_1.font.color.rgb = COLOR_WHITE
    p10_1.space_after = Pt(15)
    
    p10_2 = tf10.add_paragraph()
    p10_2.text = "Empowering patients to build consistent, life-saving adherence habits."
    p10_2.font.name = 'Calibri'
    p10_2.font.size = Pt(22)
    p10_2.font.italic = True
    p10_2.font.color.rgb = RGBColor(170, 220, 220)
    p10_2.space_after = Pt(25)
    
    bullets_s10 = [
        "- **Fully Functional PWA:** Working dashboards, streak counts, history database, and push warnings.",
        "- **Impact Ready:** Addressing a major healthcare challenge with a zero-friction, user-friendly implementation.",
        "- **No Placeholders:** A complete production-ready pipeline configured for instant evaluation."
    ]
    
    # Add dark mode styled bullet points manually
    for b_text in bullets_s10:
        p_b = tf10.add_paragraph()
        p_b.space_after = Pt(8)
        p_b.level = 0
        run = p_b.add_run()
        run.text = b_text
        run.font.name = 'Calibri'
        run.font.size = Pt(16)
        run.font.color.rgb = COLOR_TEXT_LIGHT
        
    p10_thx = tf10.add_paragraph()
    p10_thx.space_before = Pt(30)
    p10_thx.text = "Thank You!"
    p10_thx.font.name = 'Calibri'
    p10_thx.font.size = Pt(28)
    p10_thx.font.bold = True
    p10_thx.font.color.rgb = COLOR_ACCENT
    
    # Save Presentation
    output_filename = "MediTrack_PitchDeck.pptx"
    prs.save(output_filename)
    print(f"Presentation successfully created: {os.path.abspath(output_filename)}")

if __name__ == "__main__":
    generate_presentation()
