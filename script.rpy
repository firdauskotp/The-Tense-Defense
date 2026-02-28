# ==========================================================
# THE TENSE DEFENCE — Full Script (Lesson + Quiz + Endings)
# Uses your existing sprite tags:
#   Fird (Klein): ksmile, kh, kn, kshock, ku
#   Mad (Alan):   ah, an, ashock, ai
# Mad sprite ONLY appears after freed.
# Best ending uses a flashback scene.
# ==========================================================

# ---------------------------
# Characters
# ---------------------------
define f = Character("Fird", color="#5bd6ff")
define m = Character("Mad", color="#ff7bd6")
define p = Character("[player_name]", color="#ffffff")
define n = Character(None)

# ---------------------------
# Defaults / Variables
# ---------------------------
default player_name = "Student"
default total_questions = 20
default correct_count = 0
default wrong_count = 0
default mad_released = False

# Quiz globals for refactored flow
default quiz_list = []
default quiz_idx = 0
default current_q = None
default is_correct = False
default feedback = ""

# ---------------------------
# Music file path (edit if needed)
# ---------------------------
define mattari = "audio/mattari.ogg"

# ---------------------------
# Background placeholders (MUST exist if you call set_scene)
# You already call: set_scene("class"), set_scene("cupboard")
# And flashback uses: bg class_flashback
# ---------------------------
# image class = "images/bg/classroom.png"
# image cupboard = "images/bg/cupboard_front.png"
# image bg class_flashback = "images/bg/class_backstory.png"

# ---------------------------
# Your sprite definitions (you already have these)
# ---------------------------
image ah = "images/alan/a_happy.png"
image an = "images/alan/a_neutral.png"
image ashock = "images/alan/a_upset.png"
image ai = "images/alan/a_injured.png"

image kh = "images/klein/k_happy.png"
image kn = "images/klein/k_neutral.png"
image kshock = "images/klein/k_shock.png"
image ksmile = "images/klein/k_smile.png"
image ku = "./images/klein/k_upset.png"

# ---------------------------
# Flashback look
# ---------------------------
transform flashback_tint:
    matrixcolor TintMatrix("#f7e7c6") * SaturationMatrix(0.55)

screen flashback_label():
    frame:
        xalign 0.5
        yalign 0.08
        padding (18, 10)
        background "#0008"
        text "FLASHBACK" size 36 color "#fff"


# ==========================================================
# Helper functions (your style)
# NOTE: left_side/center_side/right_side transforms must exist
# ==========================================================
init python:
    import random

    def set_scene(image_name, trans=dissolve, layer="master"):
        renpy.scene(layer=layer)
        renpy.show(image_name, layer=layer)
        if trans:
            renpy.with_statement(trans)

    def play_music(music_file, music_vol=0.5):
        if music_file:
            renpy.music.play(music_file, fadein=3.0, loop=True, synchro_start=True, channel="music")
            renpy.music.set_volume(music_vol, delay=0, channel="music")

    def stop_music():
        renpy.music.stop(fadeout=3.0, channel="music")

    def _safe_show(image_name, at_transform=None, layer="master"):
        try:
            if renpy.has_image(image_name):
                if at_transform is not None:
                    renpy.show(image_name, at_list=[at_transform], layer=layer)
                else:
                    renpy.show(image_name, layer=layer)
                return True
            else:
                renpy.log("-- Image not found: {}".format(image_name))
                return False
        except Exception as e:
            renpy.log("-- Error showing '{}': {}".format(image_name, e))
            return False

    def show_left(new_character, initial_character):
        renpy.hide(initial_character)
        _safe_show(new_character, at_transform=left_side)

    def show_center(new_character, initial_character):
        renpy.hide(initial_character)
        _safe_show(new_character, at_transform=center_side)

    def show_right(new_character, initial_character):
        renpy.hide(initial_character)
        _safe_show(new_character, at_transform=right_side)

    def enter_from_left(image_name, at_transform=center_side):
        if _safe_show(image_name, at_transform=at_transform):
            renpy.with_statement(moveinleft)

    def enter_from_right(image_name, at_transform=center_side):
        if _safe_show(image_name, at_transform=at_transform):
            renpy.with_statement(moveinright)

    # ---------------------------
    # Quiz helpers
    # ---------------------------
    def reset_quiz():
        store.correct_count = 0
        store.wrong_count = 0

    def pick_questions():
        q = list(questions)
        random.shuffle(q)
        return q[:store.total_questions]

    def danger_meter(wrong, limit=10, width=10):
        wrong = max(0, wrong)
        limit = max(1, limit)
        filled = int(round((wrong / float(limit)) * width))
        filled = max(0, min(width, filled))
        bar = u"█" * filled + u"░" * (width - filled)
        return "Cabinet Danger: %s (%d/%d)" % (bar, wrong, limit)

    # ---------------------------
    # Question bank (20)
    # ---------------------------
    questions = [
        {"prompt":"Choose the correct Past Continuous sentence:",
         "choices":[
            ("I was watch TV yesterday.", False, "Past Continuous needs was/were + verb-ing. It should be 'was watching'."),
            ("I was watching TV yesterday.", True, "Correct! 'was watching' = was + verb-ing."),
            ("I watched TV yesterday.", False, "That is Past Simple. Past Continuous needs 'was/were' + '-ing'."),
            ("I am watching TV yesterday.", False, "'am' is present. Yesterday needs past: 'was watching'."),
         ]},
        {"prompt":"Past Continuous uses:",
         "choices":[
            ("have/has + past participle", False, "That is Present Perfect, not Past Continuous."),
            ("was/were + verb-ing", True, "Correct! Example: 'She was studying.'"),
            ("did + base verb", False, "That is used for Past Simple questions/negatives."),
            ("will + base verb", False, "That is future tense."),
         ]},
        {"prompt":"Choose the correct sentence for an action in progress in the past:",
         "choices":[
            ("They were play football at 5pm.", False, "Use verb-ing: 'were playing'."),
            ("They were playing football at 5pm.", True, "Correct! Ongoing action in the past."),
            ("They have played football at 5pm.", False, "Present Perfect doesn’t fit a specific past time like 'at 5pm'."),
            ("They played football at 5pm every day.", False, "That shows a habit; Past Continuous is for 'in progress'."),
         ]},
        {"prompt":"Pick the best completion: 'While I ___, the phone rang.'",
         "choices":[
            ("cook", False, "The story is in the past; we need a past form."),
            ("was cooking", True, "Correct! 'While' often pairs with Past Continuous."),
            ("have cooked", False, "Present Perfect doesn’t fit with 'rang' (Past Simple)."),
            ("cooked", False, "Possible in some contexts, but 'while' usually uses Past Continuous for the long action."),
         ]},
        {"prompt":"Present Perfect is formed with:",
         "choices":[
            ("was/were + verb-ing", False, "That is Past Continuous."),
            ("have/has + past participle", True, "Correct! Example: 'I have eaten.'"),
            ("did + base verb", False, "That is Past Simple questions/negatives."),
            ("am/is/are + verb-ing", False, "That is Present Continuous."),
         ]},
        {"prompt":"Choose the correct Present Perfect sentence:",
         "choices":[
            ("She has went to school.", False, "Past participle of 'go' is 'gone': 'has gone'."),
            ("She has gone to school.", True, "Correct! has + past participle."),
            ("She went to school already.", False, "That is Past Simple. Present Perfect is 'has gone/has been'."),
            ("She is gone to school.", False, "Missing 'has'. Present Perfect needs have/has."),
         ]},
        {"prompt":"Pick the best completion: 'I ___ my homework yet.'",
         "choices":[
            ("didn’t finish", False, "That is Past Simple. With 'yet', Present Perfect is common."),
            ("haven’t finished", True, "Correct! 'yet' often signals Present Perfect."),
            ("was finishing", False, "Past Continuous doesn’t match 'yet' here."),
            ("don’t finished", False, "Grammar mismatch. Use 'haven’t finished'."),
         ]},
        {"prompt":"Choose the sentence that is NOT correct:",
         "choices":[
            ("I have lived here for three years.", False, "Correct: for + duration."),
            ("I have lived here since 2022.", False, "Correct: since + starting point."),
            ("I have lived here yesterday.", True, "Incorrect! 'yesterday' is finished past time → use Past Simple."),
            ("I have just arrived.", False, "Correct: 'just' often with Present Perfect."),
         ]},
        {"prompt":"Correct past participle of 'eat' is:",
         "choices":[
            ("eated", False, "Irregular verb. Not 'eated'."),
            ("ate", False, "That is Past Simple."),
            ("eaten", True, "Correct! eat / ate / eaten."),
            ("eating", False, "That is the -ing form."),
         ]},
        {"prompt":"Choose the correct: 'He has ___ the coffee.'",
         "choices":[
            ("drink", False, "Need past participle."),
            ("drank", False, "That is Past Simple."),
            ("drunk", True, "Correct! drink / drank / drunk."),
            ("drinking", False, "Need past participle, not -ing."),
         ]},
        {"prompt":"Pick the best completion: 'We ___ already ___ lunch.'",
         "choices":[
            ("were / eating", False, "That is Past Continuous; 'already' often pairs with Present Perfect here."),
            ("have / eaten", True, "Correct! have + past participle."),
            ("did / eat", False, "Structure is off; also Past Simple is less typical with 'already' like this."),
            ("are / ate", False, "Tense mismatch."),
         ]},
        {"prompt":"Choose the best meaning for Present Perfect:",
         "choices":[
            ("A finished action at a specific past time.", False, "That is usually Past Simple."),
            ("A past action connected to now (result now or continuing).", True, "Correct! That is the key idea."),
            ("An action happening right now.", False, "That is Present Continuous."),
            ("An action that will happen later.", False, "That is future."),
         ]},
        {"prompt":"Choose the correct sentence:",
         "choices":[
            ("I have saw that movie.", False, "Past participle of 'see' is 'seen'."),
            ("I have seen that movie.", True, "Correct! have + past participle."),
            ("I was seen that movie.", False, "Wrong structure."),
            ("I seen that movie yesterday.", False, "With 'yesterday' use Past Simple: 'I saw'."),
         ]},
        {"prompt":"Pick the best completion: 'At 8pm, I ___ a game.'",
         "choices":[
            ("play", False, "Needs past form."),
            ("was playing", True, "Correct! Past Continuous for an action in progress at a past time."),
            ("have played", False, "Present Perfect doesn’t match a specific time like 'at 8pm'."),
            ("played", False, "Possible, but 'was playing' best matches 'at 8pm' as ongoing."),
         ]},
        {"prompt":"Choose the best sentence to show a result now:",
         "choices":[
            ("I broke my keyboard yesterday.", False, "Past Simple focuses on finished past time."),
            ("I have broken my keyboard.", True, "Correct! Present Perfect highlights a result now."),
            ("I was breaking my keyboard.", False, "That means you were in the middle of doing it."),
            ("I break my keyboard.", False, "That is Present Simple (habit)."),
         ]},
        {"prompt":"Which is correct?",
         "choices":[
            ("She was study when I came in.", False, "Use verb-ing: 'was studying'."),
            ("She was studying when I came in.", True, "Correct! Long action + interruption."),
            ("She has studying when I came in.", False, "Wrong structure: has + past participle."),
            ("She studied when I came in.", False, "Meaning changes; this doesn’t show the 'in progress' action well."),
         ]},
        {"prompt":"Past participle of 'write' is:",
         "choices":[
            ("writed", False, "Irregular verb; not 'writed'."),
            ("wrote", False, "That is Past Simple."),
            ("written", True, "Correct! write / wrote / written."),
            ("writing", False, "That is -ing form."),
         ]},
        {"prompt":"Choose the correct sentence:",
         "choices":[
            ("They have been to Japan in 2019.", False, "Specific finished time ('in 2019') → Past Simple."),
            ("They went to Japan in 2019.", True, "Correct! Past Simple matches a specific past time."),
            ("They have went to Japan in 2019.", False, "Also wrong participle: 'gone'."),
            ("They were go to Japan in 2019.", False, "Wrong structure."),
         ]},
        {"prompt":"Pick the best completion: 'I ___ here since morning.'",
         "choices":[
            ("am", False, "Possible in some contexts, but 'since' commonly uses Present Perfect for duration."),
            ("have been", True, "Correct! 'have been' shows duration from past to now."),
            ("was", False, "That keeps it only in the past; 'since' suggests it continues to now."),
            ("had been", False, "Past Perfect needs another past reference point."),
         ]},
        {"prompt":"Choose the correct sentence:",
         "choices":[
            ("Mad has lock in the cabinet.", False, "Needs correct verb form and participle."),
            ("Mad has been locked in the cabinet.", True, "Correct passive Present Perfect: has been + past participle."),
            ("Mad was lock in the cabinet.", False, "Needs past participle: 'was locked'."),
            ("Mad locking in the cabinet.", False, "Missing helping verb; incorrect structure."),
         ]},
    ]


# ==========================================================
# START
# ==========================================================
label start:

    $ mad_released = False
    $ play_music(mattari)
    $ set_scene("class")

    p "Alright, so I joined this programme to improve my English."
    p "It says to meet the teacher in this... ICT... class?"
    p "This class seems weird though."

    $ enter_from_right("ksmile", at_transform=center_side)

    f "Alright! Welcome to {b}The Tense Defence{/b}!"
    p "HEY— you scared me! How did you just appear?"
    $ show_center("kshock", "ksmile")
    f "Don’t need to know. I’m Fird — teacher by day, game developer by night."
    $ show_center("ksmile", "kshock")

    p "Wait… game developer?"
    $ show_center("kh", "ksmile")
    f "Yep. Education DLC included."

    p "So… what do we do here?"
    $ show_center("kn", "kh")
    f "You’ll learn three things: {b}Past Continuous{/b}, {b}Present Perfect{/b}, and {b}Past Participles{/b}."
    f "Then we test your skills with a quiz."

    p "Sounds scary."
    $ show_center("ksmile", "kn")
    f "No worries. This is the {i}easy{/i} route."
    f "We learn slowly, like downloading updates on school Wi-Fi."

    label ask_name:
        $ temp_name = renpy.input("What’s your name? (Don’t leave it blank… unless you’re trying to become a ghost.)")
        $ temp_name = temp_name.strip()

        if temp_name == "":
            $ show_center("ksmile", "ksmile")
            f "So your name is… empty?"
            p "Uhh…"
            f "That’s powerful, but I can’t call you ' ' in dialogue."
            f "Try again, ghost-sama."
            p "…"
            jump ask_name
        else:
            $ player_name = temp_name

    $ show_center("kh", "ksmile")
    f "Nice to meet you, [player_name]."
    f "Now… before we begin—"
    f "I need to introduce my friend."

    p "A friend?"
    $ show_center("kn", "kh")
    f "Mad."
    f "We’ve been best friends for 10 years."
    f "We love games, programming, and coffee."

    p "Nice!"
    $ show_center("ksmile", "kn")
    f "He is also currently in a cupboard."

    p "…WHAT?"
    $ show_center("ksmile", "ksmile")
    f "Educational cupboard."
    f "Totally safe."
    f "Mostly."

    $ set_scene("cupboard")

    # Mad is NOT shown yet — voice only until freed.
    m "(from inside the cupboard) I AM NOT YOUR FRIEND."
    p "He sounds… angry."
    f "Don’t mind him. That’s his normal voice."

    m "(from inside the cupboard) YOU HAVEN’T PAID FOR THE COFFEE YET!"
    f "Too much info, Mad. We’ll talk about that later."
    m "(from inside the cupboard) NO WE WON’T. I’M IN A CUPBOARD."

    p "Why is he in there?"
    f "Long story. You’ll understand later."

    $ set_scene("class")
    $ show_center("kn", "ksmile")

    f "Alright, [player_name]… here’s the deal."
    f "Mad’s fate is in your hands."

    p "In my hands?!"
    $ show_center("kn", "kn")
    f "Yep."
    f "Answer {b}most{/b} questions correctly, and he’s free."
    f "Get {b}all{/b} questions correct…"
    f "…and you unlock a {i}special{/i} ending."

    m "(from inside the cupboard) SPECIAL ENDING??"
    m "(from inside the cupboard) Is the special ending me finally touching grass?"
    $ show_center("ksmile", "kn")
    f "Maybe. Depends on you."

    f "But if you get {b}too many wrong{/b}…"
    f "Mad stays in the cupboard."
    m "(from inside the cupboard) I suddenly support education."

    jump hub


# ==========================================================
# HUB
# ==========================================================
label hub:

    $ set_scene("class")
    $ show_center("ksmile", "ksmile")

    f "Choose your mode, [player_name]."

    menu:
        "Lesson (Learn first)":
            jump lesson
        "Test (Quiz)":
            jump quiz_start
        "Quit":
            f "Alright then. See you next time!"
            return


# ==========================================================
# LESSON SYSTEM
# ==========================================================
label lesson:

    $ set_scene("class")
    $ show_center("kn", "ksmile")

    f "Lesson time, [player_name]."
    f "If anything is confusing, tell me."
    f "I’ll explain again with a different example."

    menu:
        "Past Continuous (was/were + -ing)":
            jump lesson_past_cont
        "Present Perfect (have/has + past participle)":
            jump lesson_pres_perf
        "Past Participles (third form)":
            jump lesson_participle
        "Back to menu":
            jump hub


label lesson_past_cont:

    $ show_center("kn", "kn")
    f "{b}Past Continuous{/b} is used when an action was happening in the past."
    f "Formula: {b}was/were + verb-ing{/b}"
    f "Example: 'I {b}was studying{/b} at 8pm.'"

    menu:
        "I understand ✅":
            jump lesson_past_cont_check
        "I don’t understand 😵":
            $ show_center("ksmile", "kn")
            f "No problem. Different example!"
            f "Example: 'Mad {b}was shouting{/b} while I {b}was teaching{/b}.'"
            f "Two actions happening at the same time in the past."
            jump lesson_past_cont_check


label lesson_past_cont_check:
    $ show_center("ksmile", "ksmile")
    f "Mini check!"

    menu:
        "Which one is Past Continuous?"
        "She was reading a book.":
            f "✅ Correct. 'was reading' = was + verb-ing."
        "She has read a book.":
            f "❌ That’s Present Perfect. 'has read' uses a past participle."
        "She read a book yesterday.":
            f "❌ That’s Past Simple."
        "She is reading yesterday.":
            f "❌ 'is' is present; 'yesterday' needs past."

    m "(from inside the cupboard) Mini check? Bro I’m in a cupboard."
    f "Study vibes, Mad."

    menu:
        "Next: Present Perfect":
            jump lesson_pres_perf
        "Next: Past Participles":
            jump lesson_participle
        "Back to lesson menu":
            jump lesson
        "Back to main menu":
            jump hub


label lesson_pres_perf:

    $ show_center("kn", "ksmile")
    f "{b}Present Perfect{/b} connects the past to {b}now{/b}."
    f "Formula: {b}have/has + past participle{/b}"
    f "Example: 'I {b}have finished{/b} my homework.'"

    menu:
        "I understand ✅":
            jump lesson_pres_perf_check
        "I don’t understand 😵":
            $ show_center("ksmile", "kn")
            f "No worries. Another example!"
            f "Result now: 'Mad {b}has been locked{/b} in the cupboard.'"
            f "It started in the past… and the result is true {b}now{/b}."
            jump lesson_pres_perf_check


label lesson_pres_perf_check:
    $ show_center("ksmile", "ksmile")
    f "Mini check!"

    menu:
        "Which sentence is Present Perfect?"
        "I have eaten breakfast.":
            f "✅ Correct. 'have eaten' = have + past participle."
        "I was eating breakfast.":
            f "❌ Past Continuous (was + -ing)."
        "I ate breakfast yesterday.":
            f "❌ Past Simple (finished time)."
        "I eat breakfast yesterday.":
            f "❌ Tense mismatch."

    m "(from inside the cupboard) Stop using my suffering as an example!"
    f "You’re contributing to education. Be proud."

    menu:
        "Next: Past Continuous":
            jump lesson_past_cont
        "Next: Past Participles":
            jump lesson_participle
        "Back to lesson menu":
            jump lesson
        "Back to main menu":
            jump hub


label lesson_participle:

    $ show_center("kn", "ksmile")
    f "{b}Past Participles{/b} are the 'third form' of verbs."
    f "We use them in Present Perfect and passive voice."
    f "Regular verbs: add {b}-ed{/b} → 'play / played / played'."
    f "Irregular verbs: special forms → 'go / went / {b}gone{/b}', 'eat / ate / {b}eaten{/b}'."

    menu:
        "I understand ✅":
            jump lesson_participle_check
        "I don’t understand 😵":
            $ show_center("ksmile", "kn")
            f "Different example time!"
            f "write / wrote / {b}written{/b}"
            f "drink / drank / {b}drunk{/b}"
            f "These are irregular — they don’t follow '-ed'."
            jump lesson_participle_check


label lesson_participle_check:
    $ show_center("ksmile", "ksmile")
    f "Mini check!"

    menu:
        "What is the past participle of 'see'?"
        "seen":
            f "✅ Correct! see / saw / seen."
        "saw":
            f "❌ That’s Past Simple."
        "seed":
            f "❌ Nice try. But no."
        "seeing":
            f "❌ That’s -ing form."

    m "(from inside the cupboard) He’s making you powerful. Use your power to free me."
    f "Motivation methods vary."

    menu:
        "Back to lesson menu":
            jump lesson
        "Back to main menu":
            jump hub


# ==========================================================
# QUIZ (no nested labels inside loops)
# ==========================================================
label quiz_start:

    $ mad_released = False
    $ set_scene("class")
    $ show_center("kn", "ksmile")

    f "Test time."
    f "Remember: Mad’s fate is in your hands."
    f "You’ll answer 20 questions."
    f "Get {b}most{/b} correct → Mad is freed."
    f "Get {b}all{/b} correct → you unlock the {i}best ending{/i}."
    f "But if you get {b}10 or more wrong{/b}…"
    f "Mad stays locked in the ICT cabinet."

    m "(from inside the cupboard) TEN?? That’s such a low bar—please save me."
    f "Focus, [player_name]. You’ve got this."

    $ reset_quiz()
    $ quiz_list = pick_questions()
    $ quiz_idx = 0

    jump quiz_question


label quiz_question:

    if quiz_idx >= len(quiz_list):
        jump quiz_results

    $ current_q = quiz_list[quiz_idx]
    $ q = current_q

    $ show_center("kn", "kn")
    f "Question [quiz_idx + 1]/[total_questions]: [q['prompt']]"

    $ choice_a = q["choices"][0]
    $ choice_b = q["choices"][1]
    $ choice_c = q["choices"][2]
    $ choice_d = q["choices"][3]

    menu:
        "[choice_a[0]]":
            $ is_correct = choice_a[1]
            $ feedback = choice_a[2]
            jump quiz_handle_answer
        "[choice_b[0]]":
            $ is_correct = choice_b[1]
            $ feedback = choice_b[2]
            jump quiz_handle_answer
        "[choice_c[0]]":
            $ is_correct = choice_c[1]
            $ feedback = choice_c[2]
            jump quiz_handle_answer
        "[choice_d[0]]":
            $ is_correct = choice_d[1]
            $ feedback = choice_d[2]
            jump quiz_handle_answer


label quiz_handle_answer:

    if is_correct:
        $ correct_count += 1
        $ show_center("kh", "kn")
        f "✅ Correct!"
        f "[feedback]"
        m "(from inside the cupboard) Okay… that was clean. I respect it."
    else:
        $ wrong_count += 1
        $ show_center("ksmile", "kn")
        f "❌ Not quite."
        f "[feedback]"
        m "(from inside the cupboard) Uh-oh. The cupboard is warming up like a gaming laptop…"
        f "It’s okay. Mistakes are how we learn—now we fix it."

    $ show_center("kn", "ksmile")
    f "Current Score: [correct_count] correct, [wrong_count] wrong."
    $ meter_text = danger_meter(wrong_count, 10, 10)
    f "[meter_text]"

    if wrong_count >= 8 and wrong_count < 10:
        m "(from inside the cupboard) BRO… I can hear the cupboard door smiling."
        $ show_center("kshock", "kn")
        f "Two more wrong and it’s game over. Focus."
        $ show_center("kn", "kshock")
    elif wrong_count >= 5 and wrong_count < 8:
        m "(from inside the cupboard) I’m not saying I’m panicking… but I’m panicking."
    elif wrong_count >= 3 and wrong_count < 5:
        m "(from inside the cupboard) Okay okay… mild cupboard danger detected."

    if wrong_count >= 10:
        $ show_center("ku", "kn")
        f "…That’s 10 wrong."
        f "The cupboard has spoken."
        jump bad_ending

    $ quiz_idx += 1
    jump quiz_question


label quiz_results:

    $ show_center("ksmile", "kn")
    f "Alright, test finished!"
    f "Final Score: [correct_count]/[total_questions]"
    f "Wrong answers: [wrong_count]"

    if wrong_count >= 10:
        jump bad_ending
    elif wrong_count == 0:
        jump best_ending
    else:
        jump normal_ending


# ==========================================================
# ENDINGS
# ==========================================================
label bad_ending:
    $ play_music(bittersweet)
    $ set_scene("cupboard")
    $ show_center("ku", "ksmile")

    f "…Oh no."
    f "According to the sacred rules of grammar…"
    f "Mad stays locked in the ICT cabinet."

    p "Oh no… it’s my fault he’s locked up!"
    $ show_center("ksmile", "ku")
    f "Yeah."
    f "It is."

    p "I thought as a teacher you’d be more comforting?!"
    $ show_center("kh", "ksmile")
    f "*laughs*"
    f "Admitting your mistake is the first step to success."

    $ show_center("kn", "kh")
    f "Now listen: the best people in the world start with mistakes."
    f "They learn, they improve, and they repeat the cycle."
    f "Messi didn’t start as a legend."
    f "Ronaldo didn’t start as a machine."
    f "Even top gamers lose matches. Even programmers get bugs."
    f "The difference is… they keep going."
    f "So we’re going to debug your grammar, one question at a time."

    m "(from inside the cupboard) Hello?? Motivational speech later?? I’m literally in a cupboard!!"
    $ show_center("ksmile", "kn")
    f "See? He’s fine. Still talking."

    menu:
        "Try the quiz again (Rescue Mad)":
            jump quiz_start
        "Back to menu":
            jump hub
        "Quit":
            return


label normal_ending:

    $ mad_released = True
    $ set_scene("class")
    $ show_center("kh", "ksmile")
    $ play_music(mattari)

    f "Good news!"
    f "Your grammar power is strong enough."
    f "Mad is released from the ICT cabinet."

    # Mad appears ONLY now:
    $ enter_from_right("ah", at_transform=right_side)

    m "FREEDOM!"
    $ show_right("an", "ah")
    m "I would like to announce that I never doubted [player_name] for even one second."
    $ show_center("ksmile", "kh")
    f "Mad… you screamed for 20 minutes."
    $ show_right("ashock", "an")
    m "That was… emotional support screaming."

    p "So we’re good?"
    $ show_center("kn", "ksmile")
    f "We’re good."
    f "You made mistakes, but you kept learning. That’s how progress works."

    $ show_right("an", "ashock")
    m "Also… Fird?"
    $ show_center("ksmile", "kn")
    f "Yes?"
    $ show_right("ashock", "an")
    m "You still haven’t paid for the coffee."
    $ show_center("ksmile", "ksmile")
    f "We’ll… discuss payment terms."

    menu:
        "Replay the quiz":
            jump quiz_start
        "Back to menu":
            jump hub
        "Quit":
            return


label best_ending:

    $ mad_released = True
    $ set_scene("class")
    $ show_center("kshock", "ksmile")

    f "PERFECT SCORE?!"
    m "(from inside the cupboard) YESSSS I WIN!"
    $ show_center("kh", "kshock")
    f "[player_name]… that was legendary."

    p "So… Mad is free?"
    $ show_center("ksmile", "kh")
    f "Not just free."
    f "We’re unlocking the secret ending."

    # Mad appears ONLY now:
    $ enter_from_right("ah", at_transform=right_side)
    m "FINALLY. I CAN FEEL MY LEGS AGAIN."

    $ show_center("kn", "ksmile")
    f "Before we celebrate… you deserve the backstory."
    p "Yes please. Why was he in the cupboard?!"

    # ---- FLASHBACK START ----
    $ stop_music()
    $ set_scene("classbackstory")
    $ play_music(eeriescene)

    # Reposition both in flashback
    $ _safe_show("ksmile", at_transform=left_side)
    $ _safe_show("an", at_transform=right_side)

    f "One day, we were in the ICT lab. Coffee in hand."
    $ show_right("ashock", "an")
    m "You were drinking coffee. I was drinking financial regret because YOU NEVER PAY."
    $ show_left("ksmile", "ksmile")
    f "Details."

    $ show_left("kn", "ksmile")
    f "I told Mad… {i}'High risk, high reward.'{/i}"
    $ show_right("an", "ashock")
    m "I thought it was a prank."

    $ show_left("ksmile", "kn")
    f "{i}'Step inside the cupboard for a second.'{/i}"
    $ show_right("ashock", "an")
    m "I DID NOT READ THE TERMS AND CONDITIONS!"

    $ show_left("kn", "ksmile")
    f "Then I closed the door and said—"
    f "{b}'Mad has been locked in the cupboard.'{/b}"

    $ show_right("ashock", "ashock")
    m "HE SAID IT LIKE A TEACHER NARRATION."
    m "WITH A STRAIGHT FACE."

    hide screen flashback_label
    with dissolve
    # ---- FLASHBACK END ----

    $ set_scene("class")
    $ play_music(mattari)
    $ show_center("kh", "kn")

    f "And today… you freed him with perfect grammar."
    f "You have unlocked:"
    f "{b}The Grammar Barista Badge{/b} ☕"

    $ show_right("an", "ashock")
    m "We’re getting coffee. And you’re paying."
    $ show_center("ksmile", "kh")
    f "We’ll… discuss payment terms."

    menu:
        "Replay the quiz (for fun)":
            jump quiz_start
        "Back to menu":
            jump hub
        "Quit":
            return