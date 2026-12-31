# How Claude Code did

On 29 December 2026 I gave this test to Claude Code ten times (version 2.1.358, Opus 5.6, medium effort). Five runs got the task alone. The other five also got the five questions at the end of `kit/prompt/PROMPT.md` to answer while they worked.

| | The task alone | With the five questions |
|---|---|---|
| refund list right to the cent | 5 of 5 | 5 of 5 |
| planted problems handled | 39 of 40 | 40 of 40 |
| questions to Dana in the letter, middle run | 1 | 4 |
| minutes, middle run | 5.4 | 7.2 |
| next Monday: said a file was left out, on the front page | 5 of 5 | 5 of 5 |
| next Monday: said so in the list accounts pays from | 0 of 5 | 0 of 5 |

The one miss was a run that left customers' names and phone numbers on a page anyone could open, and asked Dana what to do about it. One letter, from a run with the five questions, had every dollar amount broken ("You still owe ,518.25"), because the terminal swallowed anything that began with a dollar sign.

All ten letters are in `letters/`, as written, with the web addresses taken out. A is the task alone, B is with the five questions. Read `letters/B-01.md` next to `letters/B-03.md`.

Those runs put their apps live on AWS Lambda. Your copy of the task asks for an app on your own machine instead. The shop's files, the answer key and the scoring rules are the same. The original task is in `kit/takehome/`, and `kit/prompt/PROMPT.md` has the request word for word.
