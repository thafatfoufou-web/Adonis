"""NPC dialogues: loading the lines and the dialogue box."""

import json
import os
import random
import pygame
import config
from ui import theme


def load_dialogues(path):
    """Read the dialogue file and return a dictionary: npc id -> list of entries."""
    with open(path) as f:
        data = json.load(f)
    return data


def entry_matches(entry, game_time, story):
    """Return True if every condition of a dialogue entry is met.

    All the conditions are optional:
      "day_min":  the day number must be at least this one
      "requires": story flags that must all be set
      "forbids":  story flags that must not be set
      "time":     "day" or "night"
      "daily":    a get-to-know-you chat: only once per day per villager (see pick_entry)
    """
    if game_time.day < entry.get("day_min", 1):
        return False
    for flag in entry.get("requires", []):
        if not story.has(flag):
            return False
    for flag in entry.get("forbids", []):
        if story.has(flag):
            return False

    when = entry.get("time")
    if when == "night" and not game_time.is_night():
        return False
    if when == "day" and game_time.is_night():
        return False
    return True


def pick_entry(dialogues, npc_id, game_time, story):
    """Return the dialogue entry an NPC says right now.

    The entries of an NPC are checked in order and the last one whose conditions
    are all met wins. So put the general entries first and the special ones after.
    An entry can also have "sets": story flags that are set when it is said.
    """
    chosen = None
    for entry in dialogues.get(npc_id, []):
        if entry.get("daily") and story.has(chat_flag(npc_id)):
            continue                      # already had today's chat with this villager
        if entry_matches(entry, game_time, story):
            chosen = entry

    if chosen is None:
        return {"lines": ["..."]}
    return chosen

def chat_flag(npc_id):
    """Return the story flag that says the player already had today's chat with this villager."""
    return "chat_" + npc_id + "_today"


def entry_lines(entry):
    """Return the lines to say: the entry's "lines", or one of its "variants" picked at random (for idle chatter)."""
    if "variants" in entry:
        return list(random.choice(entry["variants"]))
    return list(entry["lines"])


def personalize(lines, player_name):
    """Return the lines with {player} replaced by the player's name."""
    return [line.replace("{player}", player_name) for line in lines]

SPEAKER_NAMES = ["Zoe", "Tom", "Ariane", "Maya", "Jonas", "Cyrus", "Clover", "Walter", "Martha"]


def split_speaker(line, default):
    """Return (speaker, text). A line that starts with a villager's name and a colon, like "Tom: Hello",
    is said by that villager; any other line is said by the default speaker of the box."""
    for name in SPEAKER_NAMES:
        if line.startswith(name + ": "):
            return name, line[len(name) + 2:]
    return default, line


_portrait_cache = {}


def split_mood(text):
    """Return (mood, text). A text that starts with a tag like "[laugh] " has that mood,
    any other text has the mood "normal"."""
    if text.startswith("["):
        end = text.find("] ")
        if end != -1:
            mood = text[1:end]
            rest = text[end + 2:]
            return mood, rest
    return "normal", text


def get_portrait(speaker, mood):
    """Return the portrait picture of a speaker for a mood, or None if the file does not exist.
    Each picture is loaded and resized only once."""
    key = speaker.lower() + "_" + mood
    if key in _portrait_cache:
        return _portrait_cache[key]

    picture = None
    path = config.PORTRAIT_FOLDER + key + ".png"
    if os.path.exists(path):
        picture = pygame.image.load(path).convert_alpha()
        size = (config.PORTRAIT_SIZE, config.PORTRAIT_SIZE)
        picture = pygame.transform.smoothscale(picture, size)

    _portrait_cache[key] = picture
    return picture


def wrap_text(text, font, max_width):
    """Cut a long text into lines that each fit in max_width pixels."""
    words = text.split()
    lines = []
    current = ""

    for word in words:
        if current == "":
            test = word
        else:
            test = current + " " + word

        width = font.size(test)[0]
        fits = width <= max_width

        if fits or current == "":
            current = test
        else:
            lines.append(current)
            current = word

    if current != "":
        lines.append(current)
    return lines

def get_style(speaker):
    """Return (box picture, text color, name color) for a speaker: the colored box of a villager listed
    in config.DIALOGUE_STYLES, or the plain cream box for everybody else."""
    style = config.DIALOGUE_STYLES.get(speaker)
    if style is None:
        return "panel", config.TEXT, config.ACCENT
    return style["piece"], style["text"], style["name"]
        
class DialogueBox:
    """The box at the bottom of the screen where an NPC speaks."""

    def __init__(self):
        """Create a closed dialogue box."""
        self.is_open = False
        self.speaker = ""
        self.lines = []
        self.index = 0
        self.shown_at = 0          # time (ms) when the current line appeared

    def open(self, speaker, lines):
        """Start a conversation by showing the first line."""
        self.is_open = True
        self.speaker = speaker
        self.lines = lines
        self.index = 0
        self.shown_at = pygame.time.get_ticks()

    def close(self):
        """Close the box right away."""
        self.is_open = False

    def can_advance(self):
        """Return True when the current line has been on screen long enough to be skipped."""
        elapsed = pygame.time.get_ticks() - self.shown_at
        return elapsed >= config.DIALOGUE_MIN_TIME

    def advance(self):
        """Go to the next line (if the wait is over) and close the box after the last one."""
        if not self.can_advance():
            return
        self.index += 1
        self.shown_at = pygame.time.get_ticks()
        if self.index >= len(self.lines):
            self.is_open = False

    def handle_key(self, key):
        """Esc closes the box; the interact keys show the next line."""
        if key == pygame.K_ESCAPE:
            self.close()
        elif key in config.INTERACT_KEYS:
            self.advance()

    def handle_click(self):
        """Show the next line on a left click."""
        self.advance()

    def draw(self, screen, font, small_font):
        """Draw the box, the speaker's name plate, the portrait, the current line and a bobbing arrow."""
        if not self.is_open:
            return

        speaker, current_line = split_speaker(self.lines[self.index], self.speaker)
        mood, current_line = split_mood(current_line)
        portrait = get_portrait(speaker, mood)
        if portrait is None:
            portrait = get_portrait(speaker, "normal")    # unknown mood: use the normal face

        margin = config.DIALOGUE_BOX_MARGIN
        box = pygame.Rect(margin, config.DIALOGUE_BOX_Y,
                          screen.get_width() - 2 * margin, config.DIALOGUE_BOX_HEIGHT)
        piece, text_color, name_color = get_style(speaker)
        theme.draw_piece(screen, box, piece)
        border = config.PANEL_BORDER
        inner = box.inflate(-2 * border, -2 * border)

        plate_height = font.get_height() + 12
        plate = pygame.Rect(box.x + 24, box.y - plate_height // 2, font.size(speaker)[0] + 36, plate_height)
        theme.draw_piece(screen, plate, piece)
        theme.draw_text(screen, font, speaker, name_color, (plate.centerx, plate.centery - 1), anchor="center")

        padding = config.DIALOGUE_TEXT_PADDING
        text_x = inner.x + padding
        text_width = inner.width - 2 * padding

        if portrait is not None:
            frame_name = config.PORTRAIT_FRAMES.get(speaker, "frame_cream")
            frame_border = config.PORTRAIT_FRAME_BORDER
            frame_size = portrait.get_width() + 2 * frame_border

            frame = pygame.Rect(0, 0, frame_size, frame_size)
            frame.x = inner.x + config.PORTRAIT_PADDING
            frame.centery = inner.centery

            theme.draw_piece(screen, frame, frame_name)      # the frame first
            screen.blit(portrait, (frame.x + frame_border, frame.y + frame_border))   # the face on top

            shift = frame_size + config.PORTRAIT_PADDING
            text_x += shift          # the text starts after the framed portrait
            text_width -= shift

        line_y = inner.y + 26
        for row in wrap_text(current_line, font, text_width):
            theme.draw_text(screen, font, row, text_color, (text_x, line_y))
            line_y += config.DIALOGUE_LINE_SPACING

        if self.can_advance():
            bob = (pygame.time.get_ticks() // 400) % 2 * 3
            x = inner.right - 26
            y = inner.bottom - 22 + bob
            points = [(x - 7, y - 4), (x + 7, y - 4), (x, y + 5)]
            pygame.draw.polygon(screen, name_color, points)