# Building the training

The deck teaches the policy to people who will never read the policy. Twenty minutes, plain words, real situations. If a slide sounds like a rulebook, rewrite it as the moment somebody is actually in.

`assets/deck-example.json` is a complete deck for `assets/policy-template.md`. Start from it. Keep the shape, then swap in situations from this company's work, its real tool names and its real contacts.

## The order that works

1. Title
2. The whole thing in one slide: approved tools, right information, check it, speak up
3. Where AI turns up besides the chatbot
4. The question people really ask: can I paste this customer document into a chatbot?
5. The kinds of information, in one table
6. The kinds with the law behind them
7. My own account is better
8. The one model the law bars by name
9. The answer sounds right
10. When a customer is paying for it
11. A notetaker joins the call
12. A person still decides
13. You pasted the wrong thing
14. Want a tool we do not have
15. What to remember tomorrow morning
16. Four to six quiz questions

Drop what does not apply. A company with no government work has no slide on CUI or on the barred model. Do not add slides on frameworks, model types or the history of AI. Nobody in this audience needs them to do the right thing.

## Writing a slide

- Put the situation first, then the answer, then the reason. People remember a rule when they know what it is for.
- One idea to a slide. Five lines at most, and few of them long.
- Say what to do, not only what not to do. "No" with nothing after it is how people end up using their phones.
- Use the words people use here. "Paste," not "input." "The wrong tool," not "an unauthorized system."
- Spell out a short form the first time, or leave it out.
- Make up the people and the details. Never use a real employee's mistake, even with the name removed.
- Do not frighten anyone. State the rule, give the reason and move on.

## Speaker notes

Someone who had no part in writing this has to be able to stand up and present it. So the notes are what that person would say, in full sentences, 80 to 140 words a slide. Give the reason behind the rule, one thing people get wrong and a line that invites a question. Do not repeat the slide.

Twenty minutes is about 1,600 words of notes on the teaching slides plus five quiz questions, which take about a minute and a half each once people have argued about them. The checker does the arithmetic.

## Quiz questions

- Each one is a situation, not a definition. "What does CUI stand for?" tests memory. "You pasted a page marked CUI yesterday, what now?" tests the habit.
- Three or four choices, one right. The wrong ones are things a sensible person might do.
- Move the right answer around, and do not let it be the longest one every time.
- Say why it is right. The reason is the lesson.
- Only ask about what a slide already taught.

## The deck file

`deck.json` has `meta` (title, company, policy_title, policy_version, minutes) and `slides`. Every slide has `id`, `layout`, `policy` (a list of clause numbers) and `notes`. The rest depends on the layout:

| layout | Fields |
| --- | --- |
| title | title, subtitle |
| points, close | title, points: up to five. Each is a string, or {"lead": "Two or three words", "text": "One sentence"} |
| dos | title, do, dont: up to four short lines each |
| scenario | title (the question), situation, answer_text, why, do_instead |
| table | title, columns, rows, widths (optional, such as [2, 5, 5]) |
| steps | title, steps: three to five of {"lead", "text"} |
| quiz | question, options, answer (the number of the right one, counting from 1), why |

Keep slide ids once people have seen the deck. The change report names slides by id.

## Making it look like the company

`build_deck.py` takes `--dark`, `--accent`, `--font` and `--logo`. If the company has a slide template or a brand skill is installed, build from `deck.json` there instead. Whatever makes the slides, keep three things: the notes, a real title on every slide and the policy line at the bottom.
