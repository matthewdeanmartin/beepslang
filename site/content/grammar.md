---
title: Grammar
description: The whole grammar in one page. Verb last, modifiers first, and a case word after every noun.
---

# Grammar

beepslang is **analytic**: words never change their shape. Grammar comes from word order and from small grammar
words. The verb comes last, and anything that describes a word comes before it.

## A sentence

Each noun phrase is followed by a **case word** that says what it is doing, and the verb comes at the end:

| Pattern | Example | Meaning |
|---|---|---|
| doer AGT, thing UND, verb | `robot AGT file UND delete DONE` | The robot deleted the file |
| no doer: it just happens | `port UND open DONE` | The door opened |
| add a doer to any state: cause it | `robot AGT port UND open DONE` | The robot opened the door |
| topic TOP, then a comment | `I TOP robot COP` | I am a robot |

The examples are written as **gloss keys**, one per word. The [examples](../examples/) page shows the actual
words and plays them.

**AGT and UND** mark the one who acts and the one it happens to. There are no adjectives: "be red" and "be open"
are verbs, and adding an AGT to one of them means *causing* the state. That is how one word covers "open",
"opens" and "makes open".

Other case words include TO, FROM, LOC (at), VIA (using), WITH, ABOUT, FOR, AS, THAN and WITHOUT.

## Describing things

A description comes before the noun, followed by REL:

| Example | Meaning |
|---|---|
| `red REL light` | a red light |
| `THEY AGT write REL code` | the code they wrote |
| `robot ABOUT REL file` | a book about robots |
| `YOU GEN battery` | your battery |

## Numbers and math

Digits are words, so 12 is said "one two". Math is verb-final too: both numbers come first, then the operation.
`2 SEP 3 PLUS` is 2 + 3, and `2 SEP 3 PLUS SEP 4 TIMES` is (2 + 3) x 4. Mathematicians call this reverse Polish
notation; it needs no brackets.

## Linking clauses

A condition or reason comes first, followed by its linking word, then a comma:
`N UND prime IF, N UND 1 THAN greater` is "if n is prime, n is greater than 1".

## How do you know?

A sentence can end with a word saying where the information came from: MEASURED, COMPUTED, TOLD, TRAINED
("I remember it but can't cite a source") or GUESS. `computer UND dead TOLD` is "the server is down, I'm told".

## Ambiguity

Like any human language, beepslang can be ambiguous: `robot AGT delete REL human UND see` could have the robot
doing the deleting or the seeing. A comma settles it: commas end any description before them. The grammar
checker counts the readings of every sentence.

The full grammar is a single file, [grammar.lark](https://github.com/matthewdeanmartin/beepslang/blob/main/src/beepslang/data/grammar.lark).
