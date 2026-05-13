# sound_engine.py

ACTION_SOUNDS = {
    "roar": "lion_roar.mp3",
    "run": "run.mp3",
    "fly": "fly.mp3",
    "jump": "jump.mp3",
    "eat": "eat.mp3",
    "idle": "idle.mp3"
}

def get_sound_for_action(action):
    return ACTION_SOUNDS.get(action.lower(), "idle.mp3")
