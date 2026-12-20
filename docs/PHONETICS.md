---
title: Phonetics
description: How the beeps are built, how people say them, and the trade-offs behind both.
weight: 10
---

# Phonetics

beepslang has three ways to be said: **beeps** (the real thing), a **spoken** version for human mouths, and a
**performed** version, made by whistling, humming and hissing. This page explains each one and why it is built
the way it is. Most of the choices are trade-offs, and the costs are listed alongside them.

## The beeps

There are 24 beeps. Each one has three properties:

| Property | Values | What you hear |
|---|---|---|
| Timbre | noisy, buzzy, pure | hiss, buzz, or a clean tone |
| Length | short, long | about 0.1 s against 0.2 to 0.3 s |
| Contour | flat, rise, fall, warble | the pitch holds still, slides up an octave, slides down, or wobbles |

3 timbres x 2 lengths x 4 contours = 24. In digits, each beep is written as two numbers: the first (1 to 6) is
the timbre and length, the second (1 to 4) is the contour. So `52` is a short pure beep that rises.

**Why 24?** Human languages have somewhere between about a dozen and a hundred phonemes, and 20 to 40 is
typical. 24 is enough for short words, and few enough to learn by ear.

**Why no tones?** In a tonal language, *how high* a syllable is changes its meaning. Many people find that hard
to hear, and so does the person who commissioned this language. So pitch height never matters in beepslang. Only
the *movement* matters, and every movement is big: a rise or fall covers a full octave. You can say the whole
language in any voice, high or low, and it means the same thing.

**Trade-off:** without tones, every word needs more beeps than it would in a tonal language. Content words are
four beeps long.

**Why these three timbres?** They are the three sound sources a human voice has as well: noise (air through a
narrow gap), buzz (vibrating vocal cords), and something close to a pure tone (a whistle). That is what makes the
spoken and performed versions below possible.

### Telling them apart

The coiner keeps similar-sounding words apart. It uses a table of how different each pair of beeps sounds, in
`phonology.toml`. The numbers are guesses. `beepslang quiz` (and later the site's sound lab) plays pairs of
beeps and records which pairs people mix up; we lower those distances and recoin. The language is tuned to real
ears, not to the designer's.

## The spoken version

The letters are a spoken version of the beeps. Every beep has a letter, and every letter has exactly one sound,
so any spoken word can be turned back into beeps.

| | flat | rise | fall | warble |
|---|---|---|---|---|
| noisy short | p | t | k | ch |
| noisy long | f | s | h | sh |
| buzzy short | b | d | g | j |
| buzzy long | m | n | l | r |
| pure short | a | i | u | o |
| pure long | ai | ei | au | oi |

`beepslang pronounce` prints how to say each letter, and `beepslang pronounce WORD` gives a respelling and IPA:
`baichi` is **bai-chee**, /baɪ.tʃi/.

### What the letters get right

Two of the three beep properties carry straight over into speech, because they are the same thing in a mouth:

- **Timbre.** Voiceless consonants (p, t, k, f, s, sh) are noise. Voiced consonants (b, d, g, m, n, l) are buzz.
  Vowels are the closest a mouth gets to a clean tone.
- **Length.** Stops (p, b) are a quick burst. Fricatives and nasals (s, m) can be held. Short noisy beeps are
  stops; long ones are hisses you hold.

Some of the contours carry over as well:

- **i and u.** Whistle with your mouth shaped for "ee" and the pitch goes up; shape it for "oo" and it goes
  down. So a rise is `i` and a fall is `u`.
- **r** is the warble of the long buzzes, and a trilled r (Spanish *perro*) really is a warbling buzz. A single
  tap is acceptable.
- **Long vowels are glides:** ai, ei, au, oi. The mouth moves during them, as the pitch moves during a beep.

### What they get wrong

The contour of most consonants is arbitrary. Nothing about p sounds flat, or t sounds rising. Speech marks
consonants by where the tongue and lips are, and beeps have no tongue or lips. We could choose letters that hint
at the contour, but the gain would be small, and it would mean reshuffling the letters again.

### Why long vowels are glides, not long vowels

The beeps separate short from long, so the obvious spelling for a long `a` is `aa`, said twice as long. Most
English speakers can't hear that difference, because English never uses vowel length on its own to tell words
apart. So a long pure beep is said as a glide instead: `ai` (Thai), `ei` (say), `au` (cow), `oi` (boy). English
speakers hear those as completely different vowels.

**Trade-off:** the spelling no longer shows "the same vowel, but longer". You learn `ei` as its own letter.
Changing the spelling also changed which spellings the coiner's list of bad-looking words rejected, so 167
words got new forms. That was free before anything was published. Once the language is published, a change like
that would need a changelog entry.

### Intonation, optionally

The language has no tones, so the pitch of your voice is free. If you like, you can glide your voice up on rising
syllables and down on falling ones. It adds a hint of the beeps, and nobody has to do it.

## The performed version

People can also make the beeps themselves, the way whistled languages such as Silbo Gomero turn speech into
whistles. You don't need a good ear to make a big slide.

| Beep | Make it by |
|---|---|
| pure | whistling |
| buzzy | humming with your lips closed |
| noisy | hissing: shh is low, sss is high |
| short or long | stopping fast, or holding it |
| flat, rise, fall, warble | holding the pitch steady, sliding it up, sliding it down, or wobbling it |

A noisy rise is a hiss going from shh to sss, and a fall goes the other way. `beepslang pronounce --perform`
writes words in this notation, with arrows for contours and capitals for long beeps:

    baichi  hum→ WHISTLE→ hiss∿ whistle↗

**Trade-off:** performing is slower than speaking, and it takes practice, as whistled languages do. In return,
it is the only human version that a beep decoder could understand.

## Choices we considered and turned down

| Idea | Why not |
|---|---|
| Real tones (pitch height carries meaning) | Hard for many people to hear, including the commissioner |
| Vowel length in the spoken version | English speakers can't hear it |
| More timbres, such as chords or clicks | Harder to make with a mouth, and harder to tell apart quickly |
| Letters chosen to hint at every contour | A small gain, at the cost of reshuffling the letters again |
| Absolute pitch | Few people have absolute pitch; relative movement is universal |
