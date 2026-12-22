# Premise

### Similar to AliensRock game
- you had to learn what the symbols meant to translate
- put in a notebook and use it to complete the quizzes
- also use to solve puzzles
- didn't watch any more cuz i didnt want spoilers

I wanted that game but with more flexibility, interactions, and a different experience every time you reset

### Core Ideas
- 2D PLEASE NO 3D DONT KILL YOURSELF
- Every game, symbols are different for replayability
- Open world
- There will be different types of interactions
  - The wording will be different
    - I can't think of a very natural way to do this
    - May just play around with SVO/SOV or make word order random but uniform each game
  - Allows for more replayability, not just same dialogue with diff symbols
- no tests (See [Backstory](#backstory))
- A bit part of learning vocab will probably be eavesdropping on people (in supermarket, etc.)

### Backstory:
- You have been transported to a foreign land.
- Somehow you get word that there will be a census check in 15 days
  - Idea: You find somebody else who was transported and they saw other foreigners killed because they didn't fulfill the requirements
- You need housing, a job, and knowledge of the language (reading test)

### Random Ideas:
- If you fail, you restart with knowledge (RE:Zero style)
  - On this note, locals can kill you if you provoke them or something dumb
    - Maybe just if you spout nonsense
- Have different difficulties, ranging from basic caveman language to pretty realistic
  - Maybe give more time, idk
  - Can also nerf translation and make it harder to translate
  - Can use SVO/SOV (or unknown to MC)
- Hints? idk, seems meh
- Second ending: MC overthrows government somehow, could make it more fulfilling than just surviving
- I want to utilize radicals into helping understand meaning
  - So, use random radicals but combine them in a predictable way

<br>

# Implementation

### Translation Table
- Stores MC's translations in one dict, actual translations in other
- Exact word check for correctness (only way without AI)
  - Maybe could use some dictionary with congujations

### Marking Down Translations
- You have a notebook, any symbol seen in dialogue will show up there
- Note is on right, click to make translation show on left
- Translation is entry, so user can edit

### Dialogue
- Have translation show above native text (see AliensRock)
  - If difficulty modes, make some not have
- When MC talks, slow down time
  - Although the game is "real-time", accounting for finding symbols when speaking is crazy work
- Allow for MC to use actions
  - Global actions like waving, bowing (Japan), please, thumbs-up/down, etc.
  - Allows for some basic communication before learning words
  - Also prevents you from getting killed (See [Random Ideas](#random-ideas))

### Barebones Demo
- Have headers representing hypothetical situations, then dialogue on screen, recode from that
- Just to test difficulty and core mechanics

# Phases

### Get dialogue working
- Translation table
  - User Dictionary: `Character`, `Decoded` updated while playing
  - System Dictionary: `Character`, `Decoded` initialized at beginning
- Dialogue bubble
  - Have native text and (toggleable) translation
  - First develop nine-slicing for pgm (InboundShovel)
- Notebook