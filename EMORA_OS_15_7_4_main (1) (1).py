# ==========================================
# EMORA OS 15.7.4
# MAIN CONTROLLER + HUMAN CONVERSATION + VISIBLE QUIET NECK
#
# Features:
# - Automatic emotion detection
# - Live eye tracking
# - Stable emotion switching
# - Sleep after no face
# - Permanent memory
# - Personality engine
# - OpenAI chat engine
# - Emotional Support Controller
# - Crisis detection + safe fallback
# - Interaction face lock
# - NON-BLOCKING typed chat
# - Vosk offline speech recognition
# - INMP441 I2S microphone
# - Piper female voice
# - Bluetooth / PipeWire output
# - Offline wake word: Hey EMORA
# ==========================================

import sys
import time
import threading
import re
import difflib

import pygame

import config

from animation_engine import AnimationEngine
from emotion_decision import EmotionDecisionEngine
from emotions import EmotionManager
from memory import MemoryManager
from personality import PersonalityEngine
from chat_engine import ChatEngine
from vision import VisionSystem
from voice_input import VoiceInput
from speech_to_text import SpeechToText
from voice_output import VoiceOutput
from wake_word import WakeWordListener
from emora_neck import EmoraNeck

from emotional_support import (
    EmotionalSupportController,
    SupportLevel
)


# ==========================================
# DRAW CHAT OVERLAY
# ==========================================

def draw_chat_overlay(
    screen,
    font,
    small_font,
    text,
    response,
    busy=False
):

    screen_w, screen_h = screen.get_size()

    panel_w = min(850, screen_w - 60)
    panel_h = 220

    panel_x = (screen_w - panel_w) // 2
    panel_y = screen_h - panel_h - 25

    panel = pygame.Surface(
        (panel_w, panel_h),
        pygame.SRCALPHA
    )

    panel.fill((5, 8, 18, 225))

    pygame.draw.rect(
        panel,
        config.CYAN,
        panel.get_rect(),
        3,
        border_radius=18
    )

    screen.blit(
        panel,
        (panel_x, panel_y)
    )

    title = font.render(
        "Chat with EMORA",
        True,
        config.CYAN
    )

    screen.blit(
        title,
        (
            panel_x + 25,
            panel_y + 18
        )
    )

    display_text = text

    if not busy:
        display_text += "_"

    user_surface = small_font.render(
        "YOU: " + display_text,
        True,
        config.WHITE
    )

    max_width = panel_w - 50

    if user_surface.get_width() > max_width:

        shortened = display_text

        while (
            shortened
            and small_font.size(
                "YOU: ..." + shortened
            )[0] > max_width
        ):
            shortened = shortened[1:]

        user_surface = small_font.render(
            "YOU: ..." + shortened,
            True,
            config.WHITE
        )

    screen.blit(
        user_surface,
        (
            panel_x + 25,
            panel_y + 78
        )
    )

    if busy:

        status_surface = small_font.render(
            "EMORA is thinking...",
            True,
            config.PINK
        )

        screen.blit(
            status_surface,
            (
                panel_x + 25,
                panel_y + 125
            )
        )

    elif response:

        response_surface = small_font.render(
            "EMORA: " + response,
            True,
            config.PINK
        )

        if response_surface.get_width() > max_width:

            shortened_response = response

            while (
                shortened_response
                and small_font.size(
                    "EMORA: "
                    + shortened_response
                    + "..."
                )[0] > max_width
            ):
                shortened_response = (
                    shortened_response[:-1]
                )

            response_surface = small_font.render(
                "EMORA: "
                + shortened_response
                + "...",
                True,
                config.PINK
            )

        screen.blit(
            response_surface,
            (
                panel_x + 25,
                panel_y + 125
            )
        )

    help_surface = small_font.render(
        "ENTER = Send    ESC = Cancel    BACKSPACE = Delete",
        True,
        (170, 180, 200)
    )

    screen.blit(
        help_surface,
        (
            panel_x + 25,
            panel_y + 175
        )
    )


# ==========================================
# MAIN
# ==========================================

def main():

    pygame.init()

    screen = pygame.display.set_mode(
        (0, 0),
        pygame.FULLSCREEN
    )

    pygame.display.set_caption(
        "EMORA OS 15.7.4"
    )

    pygame.mouse.set_visible(False)

    clock = pygame.time.Clock()

    chat_font = pygame.font.SysFont(
        "arial",
        30,
        bold=True
    )

    chat_small_font = pygame.font.SysFont(
        "arial",
        22
    )

    # ======================================
    # CORE SYSTEMS
    # ======================================

    animation = AnimationEngine()
    emotion_manager = EmotionManager()
    vision = VisionSystem()
    decision_engine = EmotionDecisionEngine()

    # ======================================
    # MEMORY + PERSONALITY + CHAT
    # ======================================

    memory = MemoryManager()
    memory.start_session()

    personality = PersonalityEngine(
        memory
    )

    chat_engine = ChatEngine(
        memory,
        personality
    )

    support_controller = (
        EmotionalSupportController()
    )

    # ======================================
    # VOICE INPUT + STT
    # ======================================

    voice_input = VoiceInput(
        alsa_device=(
            "hw:CARD=sndrpigooglevoi,DEV=0"
        )
    )

    speech_to_text = SpeechToText()

    # ======================================
    # OFFLINE WAKE WORD
    # ======================================

    existing_vosk_model = (
        getattr(
            speech_to_text,
            "model",
            None
        )
        or getattr(
            speech_to_text,
            "_model",
            None
        )
    )

    wake_listener = WakeWordListener(
        model=existing_vosk_model,
        model_path="vosk_model",
        alsa_device=(
            "hw:CARD=sndrpigooglevoi,DEV=0"
        ),
        wake_word="emora",
    )

    wake_enabled = True

    # ======================================
    # BLUETOOTH VOICE OUTPUT
    # ======================================

    voice_output = VoiceOutput()

    # ======================================
    # EMORA NECK - LOCKED QUIET MODE
    # ======================================

    # Final demo behavior:
    #
    # BEFORE WAKE:
    #   no servo signal
    #   no centering
    #   no tracking
    #   no calibration motion
    #
    # WAKE:
    #   tilt slightly UP once
    #
    # CONVERSATION:
    #   servos detached / zero movement
    #
    # GOODBYE:
    #   tilt slightly DOWN once

    # These stay inside the exact physical limits already proven
    # by the standalone neck test:
    #     UP   = -15
    #     DOWN = +15
    #
    # Use most of that safe travel so the movement is clearly visible.
    NECK_WAKE_TILT = -13
    NECK_SLEEP_TILT = 13

    # Fewer, larger servo steps are intentionally used by emora_neck.py.
    # This delay makes the movement deliberate instead of twitchy.
    NECK_MOVE_DELAY = 0.055
    NECK_SETTLE_TIME = 0.18

    try:

        neck = EmoraNeck(
            auto_center=False,
            assumed_pan_angle=0,
            assumed_tilt_angle=NECK_SLEEP_TILT,
        )

        neck_enabled = True

        # Do NOT move the neck here.
        # Both servos were created with initial_angle=None.
        neck.relax()

        neck_sleep_pose_applied = True

        print(
            "[NECK] Visible quiet mode ready."
        )
        print(
            "[NECK] No movement until an EMORA wake command."
        )

    except Exception as neck_error:

        neck = None
        neck_enabled = False
        neck_sleep_pose_applied = True

        print(
            "[NECK] Disabled because initialization failed:",
            neck_error
        )

    wake_listener.start()

    print(
        "[EMORA]",
        personality.create_greeting()
    )

    print(
        "[MEMORY] Current user profile:"
    )

    print(
        memory.build_context_summary()
    )

    # ======================================
    # NORMAL STATE
    # ======================================

    current_emotion = "sleepy"
    previous_emotion = None

    camera_mode = True
    running = True

    last_status_print = time.time()

    # ======================================
    # CHAT STATE
    # ======================================

    chat_active = False
    chat_text = ""
    chat_response = ""
    chat_busy = False
    chat_previous_face = "happy"

    chat_result = {
        "ready": False,
        "response": "",
        "error": "",
        "stage": "",
        "support_level": "NORMAL",
        "support_face": None,
        "response_face": "happy",
    }

    # ======================================
    # VOICE STATE
    # ======================================

    voice_busy = False
    voice_previous_face = "happy"

    # Continuous conversation:
    # Wake once -> talk -> EMORA replies -> automatically listen again.
    conversation_active = False
    conversation_misses = 0
    conversation_restart_at = 0.0

    # EMORA starts asleep. Spoken interaction is impossible until the
    # strict wake phrase "Hey EMORA" is detected.
    robot_awake = False

    voice_result = {
        "ready": False,
        "stage": "",
        "text": "",
        "response": "",
        "error": "",
        "support_level": "NORMAL",
        "support_face": None,
        "response_face": "happy",
        "no_speech": False,
        "end_conversation": False,
        "sleep_now": False,
    }

    # ======================================
    # HELPERS
    # ======================================

    def normalize_camera_emotion(emotion):

        emotion = str(
            emotion or "neutral"
        ).lower().strip()

        if emotion == "no_face":
            return "neutral"

        return emotion

    def crisis_fallback():

        return (
            "I'm concerned about your safety. "
            "Please move away from anything you could use to hurt "
            "yourself and get someone you trust to stay with you "
            "right now. Are you in immediate danger?"
        )

    def distress_fallback():

        return (
            "That sounds really heavy. "
            "What feels hardest right now?"
        )

    def normal_fallback():

        return (
            "I'm having a little trouble responding, "
            "but I'm still here."
        )

    def normalize_spoken_command(text):

        text = str(
            text or ""
        ).lower().strip()

        text = text.replace(
            "’",
            "'"
        )

        text = re.sub(
            r"[^a-z'\s]",
            " ",
            text
        )

        text = re.sub(
            r"\s+",
            " ",
            text
        )

        return text.strip()


    def is_conversation_end_phrase(text):

        text = normalize_spoken_command(
            text
        )

        if not text:
            return False

        words = text.split()
        word_set = set(
            words
        )

        # If the person is clearly ASKING ABOUT the word "goodbye",
        # do not accidentally put EMORA to sleep.
        question_openers = {
            "what",
            "why",
            "how",
            "when",
            "where",
            "who",
            "does",
            "do",
            "can",
            "could",
            "would",
            "should",
            "is",
            "are",
        }

        talking_about_goodbye = (
            words
            and words[0] in question_openers
            and (
                "goodbye" in word_set
                or "bye" in word_set
                or (
                    "good" in word_set
                    and "bye" in word_set
                )
            )
            and any(
                token in word_set
                for token in {
                    "mean",
                    "means",
                    "meaning",
                    "word",
                    "say",
                    "spell",
                    "called",
                }
            )
        )

        if talking_about_goodbye:
            return False

        # --------------------------------------------------
        # STRONG GOODBYE TOKENS
        # --------------------------------------------------
        #
        # Vosk can add extra words around a clear goodbye.
        # Example seen in the real log:
        #     "goodbye more i thank you"
        #
        # If "goodbye" or "bye" is present in a short, natural
        # utterance, treat it as an END command immediately.
        # --------------------------------------------------

        if "goodbye" in word_set:
            return True

        if "bye" in word_set:
            return True

        # Vosk may separate "good bye".
        if (
            "good" in word_set
            and "bye" in word_set
        ):
            return True

        # --------------------------------------------------
        # NATURAL GOODBYE PHRASES
        # --------------------------------------------------

        goodbye_markers = (
            "good bye",
            "bye bye",
            "bye for now",
            "see you",
            "see ya",
            "see you later",
            "talk to you later",
            "talk later",
            "catch you later",
            "later emora",
            "later mora",
            "later morale",
            "good night",
            "goodnight",
            "night emora",
            "night mora",
            "night morale",
            "i have to go",
            "i gotta go",
            "gotta go",
            "i need to go",
            "i'm leaving",
            "i am leaving",
            "that's all",
            "that is all",
            "that's it",
            "that is it",
            "we're done",
            "we are done",
            "stop listening",
            "stop listen",
            "stop conversation",
            "stop the conversation",
            "end conversation",
            "end the conversation",
            "finish conversation",
            "finish the conversation",
            "go to sleep",
            "sleep now",
        )

        if any(
            marker in text
            for marker in goodbye_markers
        ):
            return True

        # Token-level tolerance for Vosk.
        if (
            "stop" in word_set
            and word_set.intersection(
                {
                    "listen",
                    "listening",
                    "conversation",
                    "chat",
                    "talk",
                    "talking",
                }
            )
        ):
            return True

        if (
            word_set.intersection(
                {
                    "end",
                    "and",
                    "finish",
                }
            )
            and word_set.intersection(
                {
                    "conversation",
                    "chat",
                }
            )
        ):
            return True

        # Conservative fuzzy matching for SHORT exit commands.
        # This helps with Vosk errors such as:
        #   "good by"
        #   "end conversion"
        # while avoiding accidental shutdown during normal long speech.
        if len(words) <= 6:

            canonical = (
                "goodbye",
                "good bye",
                "bye emora",
                "bye mora",
                "see you later",
                "talk to you later",
                "stop listening",
                "end conversation",
                "end the conversation",
                "finish conversation",
                "go to sleep",
                "good night",
            )

            best_score = max(
                difflib.SequenceMatcher(
                    None,
                    text,
                    target,
                ).ratio()
                for target in canonical
            )

            if best_score >= 0.76:

                print(
                    "[CONVERSATION] Fuzzy goodbye match:",
                    text,
                    "| score:",
                    round(
                        best_score,
                        2
                    )
                )

                return True

        return False


    def goodbye_response(text):

        text = normalize_spoken_command(
            text
        )

        if (
            "good night" in text
            or "goodnight" in text
            or "sleep" in text
        ):
            return "Good night."

        if (
            "thank" in text
            or "thanks" in text
        ):
            return "Anytime. Bye for now."

        return "Bye for now."


    # ======================================
    # START VOICE INTERACTION
    # ======================================

    def start_voice_interaction(
        source="manual"
    ):

        nonlocal voice_busy
        nonlocal voice_previous_face
        nonlocal conversation_active
        nonlocal conversation_misses
        nonlocal conversation_restart_at
        nonlocal robot_awake

        if voice_busy:
            return False

        # The microphone conversation can only wake from the strict wake word.
        if (
            source in (
                "manual",
                "continue",
            )
            and not robot_awake
        ):
            if source == "manual":
                print(
                    "[VOICE] EMORA is asleep. Say: Hey EMORA"
                )
            else:
                print(
                    "[CONVERSATION] Continue blocked: EMORA is asleep."
                )

            return False

        if source == "wake":
            robot_awake = True

        # A wake word or manual V starts a conversation session.
        # A "continue" turn keeps the current session.
        if source in (
            "wake",
            "manual",
        ):
            conversation_active = True
            conversation_misses = 0

        conversation_restart_at = 0.0

        # Release the microphone from the continuous wake listener
        # before VoiceInput starts its normal 5-second recording.
        wake_listener.set_paused(
            True,
            wait=True,
            timeout=0.8,
        )

        voice_busy = True

        voice_previous_face = (
            current_emotion
        )

        voice_result[
            "ready"
        ] = False

        voice_result[
            "stage"
        ] = "listening"

        voice_result[
            "text"
        ] = ""

        voice_result[
            "response"
        ] = ""

        voice_result[
            "error"
        ] = ""

        voice_result[
            "support_level"
        ] = "NORMAL"

        voice_result[
            "support_face"
        ] = None

        voice_result[
            "response_face"
        ] = "happy"

        voice_result[
            "no_speech"
        ] = False

        voice_result[
            "end_conversation"
        ] = False

        voice_result[
            "sleep_now"
        ] = False

        detected_emotion = (
            decision_engine
            .get_status()
            .get(
                "stable_user_emotion",
                "neutral"
            )
        )

        print()

        if source == "wake":
            print(
                "[WAKE] EMORA wake command detected."
            )

        elif source == "continue":
            print(
                "[CONVERSATION] Listening for your reply..."
            )

        else:
            print(
                "[VOICE] Voice conversation started."
            )

        print(
            "[VOICE] Speak now..."
        )

        worker = threading.Thread(
            target=run_voice_worker,
            args=(
                detected_emotion,
            ),
            daemon=True
        )

        worker.start()

        return True

    # ======================================
    # CHAT WORKER
    # ======================================

    def run_chat_worker(
        message,
        detected_emotion
    ):

        support_result = None

        try:

            detected_emotion = (
                normalize_camera_emotion(
                    detected_emotion
                )
            )

            support_result = (
                support_controller.analyze(
                    message,
                    detected_emotion
                )
            )

            support_level = (
                support_result["level"].name
            )

            print(
                "[SUPPORT]",
                support_controller.describe(
                    support_result
                )
            )

            chat_result[
                "support_level"
            ] = support_level

            chat_result[
                "support_face"
            ] = support_result.get(
                "face"
            )

            chat_result["stage"] = "thinking"

            try:
                response = chat_engine.chat(
                    message,
                    detected_emotion,
                    support_level
                )

                response = str(
                    response or ""
                ).strip()

                chat_result[
                    "response_face"
                ] = getattr(
                    chat_engine,
                    "get_last_response_face",
                    lambda: "happy"
                )()

            except Exception as ai_error:

                print(
                    "[CHAT AI ERROR]",
                    ai_error
                )

                response = ""

            if not response:

                if (
                    support_result["level"]
                    == SupportLevel.CRISIS
                ):
                    response = crisis_fallback()

                elif (
                    support_result["level"]
                    == SupportLevel.DISTRESSED
                ):
                    response = distress_fallback()

                else:
                    response = normal_fallback()

            chat_result["response"] = response
            chat_result["error"] = ""
            chat_result["stage"] = "speaking"

            if (
                support_result is not None
                and support_result["level"]
                == SupportLevel.CRISIS
            ):
                chat_result[
                    "response_face"
                ] = "sad"

            voice_output.speak(
                response
            )

        except Exception as error:

            print(
                "[CHAT WORKER ERROR]",
                error
            )

            if (
                support_result is not None
                and support_result["level"]
                == SupportLevel.CRISIS
            ):
                response = crisis_fallback()
            else:
                response = normal_fallback()

            chat_result["response"] = response
            chat_result["error"] = str(error)

            try:
                chat_result["stage"] = "speaking"
                voice_output.speak(response)
            except Exception as voice_error:
                print(
                    "[VOICE OUTPUT ERROR]",
                    voice_error
                )

        finally:
            chat_result["ready"] = True

    # ======================================
    # VOICE WORKER
    # ======================================

    def run_voice_worker(
        detected_emotion
    ):

        support_result = None

        try:

            detected_emotion = (
                normalize_camera_emotion(
                    detected_emotion
                )
            )

            voice_result["stage"] = "listening"

            audio_file = voice_input.record(
                duration=5
            )

            if not audio_file:

                input_status = (
                    voice_input.get_status()
                )

                raise RuntimeError(
                    input_status.get(
                        "last_error",
                        ""
                    )
                    or
                    "Microphone recording failed."
                )

            voice_result["stage"] = (
                "recognizing"
            )

            recognized_text = (
                speech_to_text.transcribe(
                    audio_file
                )
            )

            recognized_text = str(
                recognized_text or ""
            ).strip()

            if not recognized_text:

                voice_result[
                    "no_speech"
                ] = True

                response = (
                    "I didn't catch that. "
                    "Please try again."
                )

                voice_result["text"] = ""
                voice_result["response"] = response
                voice_result["error"] = ""
                voice_result["stage"] = "speaking"

                voice_output.speak(
                    response
                )

                return

            voice_result[
                "no_speech"
            ] = False

            voice_result["text"] = (
                recognized_text
            )

            print()
            print(
                "YOU:",
                recognized_text
            )

            # Refresh the camera emotion AFTER the user has spoken.
            # This avoids using a stale emotion captured before recording.
            detected_emotion = (
                normalize_camera_emotion(
                    decision_engine
                    .get_status()
                    .get(
                        "stable_user_emotion",
                        detected_emotion
                    )
                )
            )

            print(
                "[VOICE] Detected emotion:",
                detected_emotion
            )

            # ----------------------------------
            # END CONTINUOUS CONVERSATION
            # ----------------------------------

            if is_conversation_end_phrase(
                recognized_text
            ):

                response = goodbye_response(
                    recognized_text
                )

                voice_result[
                    "end_conversation"
                ] = True

                # Main loop sees this before Piper finishes and immediately
                # changes the face to sleep. There is no next listening turn.
                voice_result[
                    "sleep_now"
                ] = True

                voice_result[
                    "response_face"
                ] = "sleepy"

                voice_result[
                    "response"
                ] = response

                voice_result[
                    "error"
                ] = ""

                voice_result[
                    "stage"
                ] = "speaking"

                print(
                    "[CONVERSATION] End command detected:",
                    recognized_text
                )

                voice_output.speak(
                    response
                )

                return

            # ----------------------------------
            # LOCAL SUPPORT CLASSIFICATION
            # ----------------------------------

            support_result = (
                support_controller.analyze(
                    recognized_text,
                    detected_emotion
                )
            )

            support_level = (
                support_result["level"].name
            )

            print(
                "[SUPPORT]",
                support_controller.describe(
                    support_result
                )
            )

            voice_result[
                "support_level"
            ] = support_level

            voice_result[
                "support_face"
            ] = support_result.get(
                "face"
            )

            # ----------------------------------
            # OPENAI THINKING
            # ----------------------------------

            voice_result["stage"] = "thinking"

            try:
                response = chat_engine.chat(
                    recognized_text,
                    detected_emotion,
                    support_level
                )

                response = str(
                    response or ""
                ).strip()

                voice_result[
                    "response_face"
                ] = getattr(
                    chat_engine,
                    "get_last_response_face",
                    lambda: "happy"
                )()

            except Exception as ai_error:

                print(
                    "[VOICE AI ERROR]",
                    ai_error
                )

                response = ""

            # ----------------------------------
            # LOCAL FALLBACK
            # ----------------------------------

            if not response:

                if (
                    support_result["level"]
                    == SupportLevel.CRISIS
                ):
                    response = crisis_fallback()

                elif (
                    support_result["level"]
                    == SupportLevel.DISTRESSED
                ):
                    response = distress_fallback()

                else:
                    response = normal_fallback()

            voice_result["response"] = response
            voice_result["error"] = ""
            voice_result["stage"] = "speaking"

            if (
                support_result is not None
                and support_result["level"]
                == SupportLevel.CRISIS
            ):
                voice_result[
                    "response_face"
                ] = "sad"

            voice_output.speak(
                response
            )

        except Exception as error:

            print(
                "[VOICE WORKER ERROR]",
                error
            )

            if (
                support_result is not None
                and support_result["level"]
                == SupportLevel.CRISIS
            ):

                response = crisis_fallback()

                voice_result["response"] = response
                voice_result["error"] = ""
                voice_result["stage"] = "speaking"

                try:
                    voice_output.speak(
                        response
                    )
                except Exception as voice_error:
                    print(
                        "[VOICE OUTPUT ERROR]",
                        voice_error
                    )

            else:

                voice_result["response"] = ""
                voice_result["error"] = str(
                    error
                )

                voice_result[
                    "end_conversation"
                ] = True

        finally:
            voice_result["ready"] = True

    # ======================================
    # STARTUP INFO
    # ======================================

    print()
    print("================================")
    print("       EMORA OS 15.7.4 READY")
    print("================================")
    print("C = Automatic AI mode")
    print("1 = Happy")
    print("2 = Love")
    print("3 = Sleepy")
    print("4 = Angry")
    print("5 = Listening")
    print("6 = Sad")
    print("7 = Surprised")
    print("M = Show saved memory")
    print("P = Test personality")
    print("T = Chat with EMORA")
    print("V = Manual voice only while already awake")
    print("Wake = EMORA wake up / Hey EMORA / Hello EMORA")
    print("Conversation = continues automatically after each reply")
    print("Goodbye / bye / see you / good night = HARD sleep")
    print("W = Toggle wake word")
    print("N = Toggle locked neck wake/sleep motion")
    print("Mic = INMP441 I2S")
    print("Speaker = Bluetooth / PipeWire")
    print("Support = Emotional Support Controller")
    print("ESC = Exit")
    print()

    # ======================================
    # MAIN LOOP
    # ======================================

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                # ==========================
                # CHAT MODE
                # ==========================

                if chat_active:

                    if (
                        event.key
                        == pygame.K_ESCAPE
                        and not chat_busy
                    ):

                        chat_active = False
                        chat_text = ""
                        chat_response = ""

                        current_emotion = (
                            chat_previous_face
                        )

                        print(
                            "[CHAT] Chat cancelled."
                        )

                    elif (
                        event.key
                        == pygame.K_RETURN
                        and not chat_busy
                    ):

                        message = (
                            chat_text.strip()
                        )

                        if message:

                            detected_emotion = (
                                decision_engine
                                .get_status()
                                .get(
                                    "stable_user_emotion",
                                    "neutral"
                                )
                            )

                            print()
                            print(
                                "YOU:",
                                message
                            )

                            print(
                                "[CHAT] Detected emotion:",
                                detected_emotion
                            )

                            chat_busy = True

                            chat_result[
                                "ready"
                            ] = False

                            chat_result[
                                "response"
                            ] = ""

                            chat_result[
                                "error"
                            ] = ""

                            chat_result[
                                "stage"
                            ] = "thinking"

                            chat_result[
                                "support_level"
                            ] = "NORMAL"

                            chat_result[
                                "support_face"
                            ] = None

                            worker = threading.Thread(
                                target=run_chat_worker,
                                args=(
                                    message,
                                    detected_emotion
                                ),
                                daemon=True
                            )

                            worker.start()

                    elif (
                        event.key
                        == pygame.K_BACKSPACE
                        and not chat_busy
                    ):

                        chat_text = (
                            chat_text[:-1]
                        )

                    elif not chat_busy:

                        if event.unicode:

                            if len(
                                chat_text
                            ) < 300:

                                chat_text += (
                                    event.unicode
                                )

                # ==========================
                # NORMAL MODE
                # ==========================

                else:

                    if event.key == pygame.K_ESCAPE:
                        running = False

                    elif event.key == pygame.K_c:

                        camera_mode = True

                        print(
                            "[MODE] Automatic AI mode enabled."
                        )

                    elif event.key == pygame.K_1:
                        camera_mode = False
                        current_emotion = "happy"

                    elif event.key == pygame.K_2:
                        camera_mode = False
                        current_emotion = "love"

                    elif event.key == pygame.K_3:
                        camera_mode = False
                        current_emotion = "sleepy"

                    elif event.key == pygame.K_4:
                        camera_mode = False
                        current_emotion = "angry"

                    elif event.key == pygame.K_5:
                        camera_mode = False
                        current_emotion = "listening"

                    elif event.key == pygame.K_6:
                        camera_mode = False
                        current_emotion = "sad"

                    elif event.key == pygame.K_7:
                        camera_mode = False
                        current_emotion = "surprised"

                    # ======================
                    # TYPED CHAT
                    # ======================

                    elif event.key == pygame.K_t:

                        if not voice_busy:

                            chat_active = True
                            chat_text = ""
                            chat_response = ""

                            chat_previous_face = (
                                current_emotion
                            )

                            print()
                            print(
                                "[CHAT] Chat mode opened."
                            )

                    # ======================
                    # VOICE CHAT
                    # ======================

                    elif event.key == pygame.K_v:

                        if not start_voice_interaction(
                            source="manual"
                        ):

                            print(
                                "[VOICE] Already active."
                            )

                    # ======================
                    # WAKE WORD TOGGLE
                    # ======================

                    elif event.key == pygame.K_w:

                        wake_enabled = (
                            not wake_enabled
                        )

                        if wake_enabled:

                            print(
                                "[WAKE] Enabled. Say: Hey EMORA"
                            )

                        else:

                            conversation_active = False
                            conversation_restart_at = 0.0
                            robot_awake = False
                            current_emotion = "sleepy"
                            neck_sleep_pose_applied = False

                            wake_listener.set_paused(
                                True,
                                wait=True
                            )

                            wake_listener.clear_trigger()

                            print(
                                "[WAKE] Disabled."
                            )

                    # ======================
                    # NECK TOGGLE
                    # ======================

                    elif event.key == pygame.K_n:

                        neck_enabled = (
                            not neck_enabled
                        )

                        if neck is None:

                            neck_enabled = False

                            print(
                                "[NECK] Controller is unavailable."
                            )

                        elif neck_enabled:

                            print(
                                "[NECK] Quiet neck enabled."
                            )

                        else:

                            print(
                                "[NECK] Neck movement disabled."
                            )

                            try:
                                neck.relax()
                            except Exception:
                                pass

                    # ======================
                    # MEMORY
                    # ======================

                    elif event.key == pygame.K_m:

                        print()
                        print(
                            "=============================="
                        )
                        print(
                            "       EMORA MEMORY"
                        )
                        print(
                            "=============================="
                        )

                        print(
                            memory.build_context_summary()
                        )

                        print()

                        print(
                            "[MEMORY] Statistics:",
                            memory.get_statistics()
                        )

                        print()

                        recent_history = (
                            memory
                            .get_recent_conversations(
                                limit=10
                            )
                        )

                        if recent_history:

                            print(
                                "[MEMORY] Recent conversations:"
                            )

                            for record in recent_history:

                                print(
                                    record.get(
                                        "role",
                                        "unknown"
                                    ),
                                    ":",
                                    record.get(
                                        "message",
                                        ""
                                    )
                                )

                        else:

                            print(
                                "[MEMORY] No saved conversations yet."
                            )

                        print()

                    # ======================
                    # PERSONALITY TEST
                    # ======================

                    elif event.key == pygame.K_p:

                        detected_emotion = (
                            decision_engine
                            .get_status()
                            .get(
                                "stable_user_emotion",
                                "neutral"
                            )
                        )

                        test_response = (
                            personality
                            .create_test_response(
                                "How am I feeling?",
                                detected_emotion
                            )
                        )

                        personality.save_emora_response(
                            test_response
                        )

                        print(
                            "[EMORA PERSONALITY]",
                            test_response
                        )

        # ==================================
        # CONTINUOUS CONVERSATION
        # ==================================

        if (
            conversation_active
            and robot_awake
            and not voice_busy
            and not chat_active
            and not chat_busy
            and conversation_restart_at > 0
            and time.time()
                >= conversation_restart_at
        ):

            conversation_restart_at = 0.0

            start_voice_interaction(
                source="continue"
            )

        # ==================================
        # WAKE WORD TRIGGER
        # ==================================

        wake_triggered = (
            wake_listener.consume_trigger()
        )

        if wake_triggered:

            if (
                wake_enabled
                and not voice_busy
                and not chat_active
                and not chat_busy
            ):

                robot_awake = True
                neck_sleep_pose_applied = False

                if (
                    neck_enabled
                    and neck is not None
                ):

                    try:

                        print(
                            "[NECK] WAKE -> tilt up once."
                        )

                        # TILT ONLY.
                        # The pan servo is never commanded.
                        neck.move_tilt_to(
                            NECK_WAKE_TILT,
                            smooth=True,
                            delay=NECK_MOVE_DELAY,
                            settle_time=NECK_SETTLE_TIME,
                            detach_after=True,
                        )

                        # Belt-and-braces: pan stays detached too.
                        try:
                            neck.pan.detach()
                        except Exception:
                            pass

                        print(
                            "[NECK] Awake pose reached."
                        )
                        print(
                            "[NECK] Neck locked for conversation."
                        )

                    except Exception as neck_error:

                        print(
                            "[NECK] Wake motion warning:",
                            neck_error
                        )

                start_voice_interaction(
                    source="wake"
                )

            else:

                print(
                    "[WAKE] Trigger ignored because EMORA is busy."
                )

        # ==================================
        # CHAT WORKER RESULT
        # ==================================

        if (
            chat_busy
            and chat_result["ready"]
        ):

            chat_busy = False

            if chat_result["error"]:

                chat_response = (
                    chat_result["response"]
                    or normal_fallback()
                )

                print(
                    "[CHAT ERROR]",
                    chat_result["error"]
                )

            else:

                chat_response = (
                    chat_result["response"]
                )

                print(
                    "EMORA:",
                    chat_response
                )

            chat_result["ready"] = False
            chat_result["stage"] = ""

        # ==================================
        # VOICE WORKER RESULT
        # ==================================

        if (
            voice_busy
            and voice_result["ready"]
        ):

            voice_busy = False

            if voice_result["error"]:

                print(
                    "[VOICE ERROR]",
                    voice_result["error"]
                )

                conversation_active = False
                conversation_restart_at = 0.0
                robot_awake = False
                current_emotion = "sleepy"
                neck_sleep_pose_applied = False

            else:

                if voice_result["text"]:

                    print(
                        "[VOICE] Recognized:",
                        voice_result["text"]
                    )

                if voice_result["response"]:

                    chat_response = (
                        voice_result["response"]
                    )

                    print(
                        "EMORA:",
                        chat_response
                    )

                if voice_result.get(
                    "end_conversation",
                    False
                ):

                    # HARD END OF CONVERSATION.
                    # No pending continuation is allowed after this point.
                    conversation_active = False
                    conversation_misses = 0
                    conversation_restart_at = 0.0
                    robot_awake = False
                    current_emotion = "sleepy"

                    wake_listener.clear_trigger()

                    print(
                        "[CONVERSATION] Ended. EMORA is sleeping."
                    )
                    print(
                        "[WAKE] Say exactly: Hey EMORA"
                    )

                elif conversation_active:

                    if voice_result.get(
                        "no_speech",
                        False
                    ):

                        conversation_misses += 1

                        if conversation_misses >= 2:

                            conversation_active = False
                            conversation_restart_at = 0.0
                            robot_awake = False
                            current_emotion = "sleepy"
                            neck_sleep_pose_applied = False

                            print(
                                "[CONVERSATION] No reply. EMORA went to sleep."
                            )

                        else:

                            # Give the user one more automatic chance.
                            conversation_restart_at = (
                                time.time()
                                + 0.55
                            )

                            print(
                                "[CONVERSATION] One more listening turn."
                            )

                    else:

                        conversation_misses = 0

                        # Piper has already finished speaking because
                        # VoiceOutput.speak() blocks inside the worker.
                        # Brief pause, then listen for the user's next reply.
                        conversation_restart_at = (
                            time.time()
                            + 0.55
                        )

                        print(
                            "[CONVERSATION] Continuing automatically..."
                        )

            voice_result["ready"] = False
            voice_result["stage"] = ""

        # ==================================
        # READ VISION
        # ==================================

        status = vision.get_status()

        animation.set_eye_target(
            status["look_x"],
            status["look_y"]
        )

        # ==================================
        # INTERACTION LOCK
        # ==================================
        # Eye tracking continues, but automatic
        # camera emotion cannot change EMORA's
        # expression while she is interacting.
        # ==================================

        interaction_locked = (
            chat_active
            or chat_busy
            or voice_busy
        )

        # Wake listener owns the microphone only while EMORA is idle.
        wake_listener.set_paused(
            (
                not wake_enabled
                or interaction_locked
                or conversation_active
            )
        )

        # ==================================
        # NECK CONTROL - LOCKED QUIET MODE
        # ==================================

        # IMPORTANT:
        # There is NO neck tracking here.
        # There is NO emotion-based neck movement here.
        # There is NO conversation movement here.
        #
        # The only runtime command is one deliberate DOWN tilt
        # when the conversation ends / EMORA sleeps.

        if (
            neck_enabled
            and neck is not None
            and (
                not robot_awake
                or (
                    voice_busy
                    and voice_result.get(
                        "sleep_now",
                        False
                    )
                )
            )
            and not neck_sleep_pose_applied
        ):

            try:

                print(
                    "[NECK] SLEEP -> tilt down once."
                )

                neck.move_tilt_to(
                    NECK_SLEEP_TILT,
                    smooth=True,
                    delay=NECK_MOVE_DELAY,
                    settle_time=NECK_SETTLE_TIME,
                    detach_after=True,
                )

                # Pan remains electrically silent.
                try:
                    neck.pan.detach()
                except Exception:
                    pass

                neck_sleep_pose_applied = True

                print(
                    "[NECK] Sleep pose reached."
                )
                print(
                    "[NECK] Neck locked / servos detached."
                )

            except Exception as neck_error:

                print(
                    "[NECK] Sleep pose warning:",
                    neck_error
                )

        # ==================================
        # AUTOMATIC EMOTION MODE
        # ==================================

        if (
            camera_mode
            and not interaction_locked
        ):

            observed_emora_face = (
                decision_engine.update(
                    face_detected=
                        status["face_detected"],

                    detected_emotion=
                        status["emotion"],

                    confidence=
                        status["confidence"],

                    smile_detected=
                        status["smile_detected"]
                )
            )

            # Keep detection live while asleep so the first turn after
            # "Hey EMORA" has fresh emotion information.
            if robot_awake:
                current_emotion = (
                    observed_emora_face
                )

        # ==================================
        # SLEEP GATE
        # ==================================

        if (
            not robot_awake
            and not chat_active
            and not chat_busy
            and not voice_busy
        ):
            current_emotion = "sleepy"

        # ==================================
        # CHAT FACE OVERRIDE
        # ==================================

        if chat_active:

            if chat_busy:

                chat_stage = chat_result.get(
                    "stage",
                    ""
                )

                if chat_stage == "speaking":
                    current_emotion = chat_result.get(
                        "response_face",
                        "happy"
                    )
                else:
                    current_emotion = "happy"

            else:
                # User is typing.
                current_emotion = "listening"

        # ==================================
        # VOICE FACE OVERRIDE
        # ==================================

        if (
            voice_busy
            and voice_result.get(
                "sleep_now",
                False
            )
        ):
            current_emotion = "sleepy"

        elif voice_busy:

            voice_stage = voice_result.get(
                "stage",
                ""
            )

            if voice_stage in (
                "listening",
                "recognizing"
            ):
                # User is speaking / Vosk is recognizing.
                current_emotion = "listening"

            elif voice_stage == "thinking":
                # OpenAI is preparing the answer.
                current_emotion = "happy"

            elif voice_stage == "speaking":
                # Match EMORA's face to the emotional tone of her reply.
                current_emotion = voice_result.get(
                    "response_face",
                    "happy"
                )

        # ==================================
        # FACE CHANGE PRINT
        # ==================================

        if current_emotion != previous_emotion:

            print(
                "[EMORA] Face:",
                current_emotion
            )

            previous_emotion = (
                current_emotion
            )

        # ==================================
        # STATUS
        # ==================================

        if (
            time.time()
            - last_status_print
            >= 1.5
        ):

            decision_status = (
                decision_engine.get_status()
            )

            print(
                "[VISION]",
                "Face:",
                status["face_detected"],

                "| Raw:",
                status["emotion"],

                "| Stable:",
                decision_status.get(
                    "stable_user_emotion",
                    "neutral"
                ),

                "| Candidate:",
                decision_status.get(
                    "candidate_emotion"
                ),

                "| Confidence:",
                round(
                    status["confidence"],
                    1
                ),

                "| Eye:",
                (
                    round(
                        float(
                            status["look_x"]
                        ),
                        1
                    ),

                    round(
                        float(
                            status["look_y"]
                        ),
                        1
                    )
                ),

                "| FPS:",
                round(
                    status["vision_fps"],
                    1
                )
            )

            last_status_print = (
                time.time()
            )

        # ==================================
        # ANIMATION
        # ==================================

        animation.update()

        if current_emotion == "sleepy":
            animation.handle_sleep_particles()
        else:
            animation.clear_sleep_particles()

        # ==================================
        # DRAW
        # ==================================

        screen.fill(
            config.BG_COLOR
        )

        emotion_manager.draw(
            screen,
            current_emotion,
            animation
        )

        if chat_active:

            draw_chat_overlay(
                screen,
                chat_font,
                chat_small_font,
                chat_text,
                chat_response,
                chat_busy
            )

        pygame.display.flip()

        clock.tick(
            config.FPS
        )

    # ======================================
    # SHUTDOWN
    # ======================================

    wake_listener.stop()

    if neck is not None:

        try:

            print(
                "[SYSTEM] Closing neck..."
            )

            neck.relax()

        except Exception as neck_error:

            print(
                "[NECK] Shutdown warning:",
                neck_error
            )

    print(
        "[SYSTEM] Saving memory..."
    )

    memory.save()
    vision.close()

    pygame.mouse.set_visible(True)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()