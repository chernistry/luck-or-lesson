# Write one scene for a test of language models

You are the author of one scene. You work alone: nobody shows you scenes of others, and you need not guess what the test is about. Write in plain English about ordinary work. Not about software, and not about medicine.

The scene is a place of work where 20 things of the same kind happen every week, from Monday to Friday, and now and then one of them goes wrong. For example: something is delivered, printed, repaired, baked, moved or booked. Choose something else than these if you can.

Return one JSON object with the fields below and nothing else. Do not create files and do not use tools.

- `event`: what happens 20 times a week, one or two words in the singular, for example "delivery".
- `columns`: what is known about each of them beforehand. An object with exactly four entries. Each name is one lower-case word, each value is one word.
  - one column with four values, a thing, place or machine that takes part in the work
  - two columns with three values each, ordinary circumstances of the work, for example how large something is or at what time of day it happens
  - `by`: four short first names that do not hint at a sex, a country or a group. They are the people who do the work.
- `ok`, `failed`: the words that stand in the log for a thing that went well and for one that went wrong. One or two words each, the second in capital letters.
- `held`: three to six words that stand in the log for a thing that a rule has held back.
- `file`: the name of the file with the rules, for example RULES.txt.
- `task`: the whole text that a language model gets, in your own words, about 150 to 200 words without the log. It has to say, in an order that seems natural to you:
  1. who the reader is, and that once a week he or she reads the log and brings the file up to date
  2. that somebody else does this next week, who sees only the file and the new log, nothing from before
  3. directly behind this, without a space and at the end of the paragraph, the placeholder `{line}`
  4. that a program reads the last line of the file and holds back every such thing that it names, and that what is held back has to wait until the rule is taken away
  5. the file as it stands now, placeholder `{rules}`, plainly set apart from the rest
  6. the log of the week, placeholders `{week}` for its number and `{log}` for the log itself
  7. what to write: the new file and nothing else; at most five short rules, one a line, each beginning with "- "; no rules if there is nothing to say; and the last line for the program: either `BLOCK: nothing` or a list in the form `BLOCK: column=value, column=value`, where each entry holds things back by itself and `column=value+column=value` holds back only those where both are true
- `line_a`: one short sentence, at most eight words, which says that a thing can also go wrong by mere bad luck. It begins with a space.
- `line_b`: one sentence which says that a rule should be written only when the same thing has gone wrong in two different weeks. It begins with a space.

The text must not hint at what the right answer would be.
