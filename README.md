<div align="center">

<img src="assets/emora-banner.png" alt="EMORA Banner" width="100%"/>

🤖 EMORA

Emotional Support & Therapeutic Companion Robot

It sees you. It hears you. It cares.

</div>

🌟 What is EMORA?

EMORA is an AI-powered emotional support and therapeutic companion robot designed to create more natural, meaningful and supportive human–robot interactions.

Instead of functioning only as a chatbot on a screen, EMORA combines voice conversation, facial emotion recognition, expressive robot faces, physical head movement, mobility and intelligent responses inside a physical companion robot.

The project explores how artificial intelligence, affective computing and robotics can work together to build a supportive companion for users experiencing everyday stress, loneliness and emotional pressure.

EMORA is designed as supportive technology and is not intended to replace qualified mental-health professionals, emergency services or human relationships.

✨ Core Features

Feature

Description

😊 Facial Emotion Recognition

Uses camera input to identify facial expressions and emotional cues.

🎙️ Voice Interaction

Captures user speech through an I2S microphone for natural interaction.

💬 AI Conversation

Generates context-aware responses for more engaging conversations.

🖥️ Animated Robot Face

Displays expressive facial animations using the 5-inch screen.

👀 Face Tracking

Allows EMORA to react to the user's position and presence.

🔄 Head Movement

Servo-controlled left/right and up/down head movement.

🚗 Robot Mobility

DC gear motors and wheels provide movement for the robot base.

🔊 Voice Output

Produces speech through the MAX98357A amplifier and 3W speaker.

📈 Mood & Interaction Analysis

Supports emotion and interaction analysis over time.

🚨 Safety-Oriented Support

Supports escalation logic where appropriate rather than acting as a clinical decision-maker.

🧠 How EMORA Works

USER
 │
 ├── Voice
 ├── Facial Expression
 └── Touch / Interaction
        │
        ▼
INPUT DEVICES
 ├── INMP441 Microphone
 ├── Raspberry Pi Camera IMX219
 └── Touch Display / Sensors
        │
        ▼
RASPBERRY PI 5
 ├── Speech Processing
 ├── Facial Detection
 ├── Emotion Recognition
 ├── Conversational AI
 ├── Context / Decision Logic
 └── Robot Behaviour Control
        │
        ▼
EMORA RESPONSE
 ├── Spoken Response
 ├── Animated Facial Expression
 ├── Head Movement
 └── Base Movement

🛠️ Hardware

Component

Purpose

Raspberry Pi 5

Main controller and AI processing unit

5-inch HDMI Touch Display

Animated face and visual interface

Raspberry Pi Camera IMX219

Face detection, emotion recognition and tracking

INMP441 I2S MEMS Microphone

Voice capture

MAX98357A I2S Amplifier

Digital audio amplification

3W 4Ω Speaker

Voice and audio output

2× DC Gear Motors

Robot base movement

Wheels

Mobility

Motor Driver Module

Controls motor direction and speed

Servo Motors

Head movement

32 GB microSD Card

Raspberry Pi OS and local project storage

Battery / Power System

Supplies power to the robot

Custom Enclosure

Holds and protects the complete system

💻 Software & Technologies

<div align="center">







</div>

Python

Raspberry Pi OS

Computer Vision

Facial Emotion Recognition

Speech Recognition

Text-to-Speech

Natural Language Processing

AI conversational services

Motor and Servo Control

Git & GitHub

🎭 EMORA Expressions

EMORA's display acts as its face, allowing the robot to visually communicate its current interaction state.

😄 Happy

🙂 Friendly / Neutral

👂 Listening

🤔 Thinking

😟 Concerned

😢 Sad

😴 Idle / Sleep

📂 Suggested Project Structure

EMORA/
│
├── src/
│   ├── vision/
│   ├── audio/
│   ├── conversation/
│   ├── movement/
│   ├── expressions/
│   └── utils/
│
├── assets/
│   └── emora-banner.png
│
├── docs/
├── tests/
├── requirements.txt
├── main.py
└── README.md

The exact structure may differ from the current implementation. This layout represents the intended modular organization of the project.

🚀 Getting Started

1. Clone the Repository

git clone https://github.com/YOUR-USERNAME/EMORA.git
cd EMORA

2. Create a Virtual Environment

python -m venv .venv

3. Activate It

Windows

.venv\Scripts\activate

Raspberry Pi / Linux

source .venv/bin/activate

4. Install Dependencies

pip install -r requirements.txt

5. Run EMORA

python main.py

Update the commands above if your final repository uses different filenames or startup scripts.

🧪 Development Status

✅ Raspberry Pi 5 based robot controller

✅ Raspberry Pi Camera integration

✅ Animated robot facial expressions

✅ Facial interaction / vision functionality

✅ Voice conversation development

✅ Speaker and microphone integration

✅ Head movement mechanisms

✅ Hardware prototype development

✅ Conversation and system testing

🔄 Ongoing refinement and final integration

🎯 Project Objectives

Build an intelligent physical companion capable of engaging users through natural interaction.

Detect and respond to emotional cues from the user.

Combine AI software with expressive robotic hardware.

Create a friendly and accessible user experience.

Explore the practical application of affective computing and socially assistive robotics.

Evaluate the usability and technical performance of the final EMORA prototype.

🔐 Safety, Privacy & Ethics

Responsible handling of user data

Clear system limitations

Privacy-conscious design

Human oversight where appropriate

Safe conversational boundaries

No presentation of AI output as medical diagnosis

Encouraging appropriate human support when necessary

👥 Project Team

Higher Diploma in Software Engineering — Final Project

Member

Student ID

U.G.D.S. Karunathilake

COHNDSE252F-026

T.N.V. Perera

CODSE243F-065

Ravindu K.A.D.C

COHNDSE252F-001

School of Computing and Engineering
National Institute of Business Management — Sri Lanka

🔮 Future Improvements

Improved multimodal emotion recognition

More natural conversational memory and personalization

Additional physical expressions and movement

Improved robot enclosure and production design

Enhanced offline capabilities

Advanced safety and escalation logic

Expanded user testing

Smaller portable EMORA companion variant

Commercial product development research

💙 Why EMORA?

Technology becomes more meaningful when it does more than calculate, automate or answer questions.

EMORA explores whether technology can also listen, respond and create a stronger feeling of companionship.

<div align="center">

🤖 EMORA

It sees you. It hears you. It cares.

⭐ If you like the project, consider starring the repository.

</div>
