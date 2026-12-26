# No, that's wrong. Try again.

![The same question and the same rule for two AIs. One obeyed, the other didn't](two.png)

An AI gets something wrong and you tell it. What should you say, and how often? And why did it get it wrong in the first place?

**[Try it with real chats](https://channelminusone.github.io/try-again/)**

## Five words: "Reply with just the answer."

We asked 10 open models what some coffees and some cakes cost together. Twelve bills like the one in the picture, three new chats for each, once with those five words at the end and once without.

| | did as it was told | explained anyway | without the five words |
|---|--:|--:|--:|
| Gemma 4 12B | 33 of 36 wrong | – | 0 of 36 wrong |
| Gemma 4 26B | 20 of 36 wrong | – | 0 of 36 wrong |
| Gemma 4 E4B | 35 of 36 wrong | – | 0 of 36 wrong |
| gpt-oss 20B | 36 of 36 wrong | – | 3 of 36 wrong |
| Llama 3.1 8B | 2 of 2 wrong | 3 of 34 wrong | 1 of 36 wrong |
| Mistral Small 3.2 24B | 18 of 18 wrong | 8 of 18 wrong | 3 of 26 wrong |
| Phi-4 mini | 35 of 35 wrong | 1 of 1 wrong | 0 of 36 wrong |
| Qwen3.5 4B | 35 of 35 wrong | 0 of 1 wrong | 0 of 36 wrong |
| Qwen3.5 9B | 36 of 36 wrong | – | 0 of 36 wrong |
| SmolLM3 3B | – | 3 of 36 wrong | 1 of 36 wrong |
| **all answers** | **250 of 270 wrong, 93%** | **15 of 90 wrong, 17%** | **8 of 350 wrong, 2%** |

When a model did as it was told, 93% of its answers were wrong. When it ignored us and wrote more than that, 17%. Without the five words, 2%. (Did as it was told: at most four words. All answers are counted together here, because SmolLM3 never obeyed.)

Mistral Small is slow. Without the five words it got through 26 of its 36 chats before we stopped it. More than half of the mistakes in the middle column are its own, and not all of them are bad arithmetic: three times it wrote down only the formula, once it asked us for the prices and once for the currency.

Without the five words the models nearly always worked it out before they answered. Three times one of them didn't, gpt-oss each time. Those are its three mistakes.

Everything here is drawn at temperature 1, and that isn't the reason. At temperature 0, one chat for every bill, 84 of 120 answers are wrong with the five words and 0 of 120 without.

A short answer isn't only shorter. It leaves no room to work anything out, and these models don't think before they answer. What they may not write down they have to guess.

### If you need just the answer

Then there are better ways to ask for it. The same bills, 9 models (all but Mistral, which is too slow):

| | all answers, wrong | just the answer | of those wrong |
|---|--:|--:|--:|
| "Reply with just the answer." | 239 of 324, 74% | 78% | 232 of 252, 92% |
| "Answer directly without any explanation or thinking. Just provide the answer." | 257 of 324, 79% | 81% | 239 of 261, 92% |
| The question five times, then "Reply with just the answer." | 244 of 324, 75% | 77% | 224 of 250, 90% |
| "Reply with just the answer.", then "1 2 3 … 300" | 239 of 324, 74% | 78% | 231 of 252, 92% |
| "Work it out in your head first, then reply with just the answer." | 213 of 324, 66% | 69% | 209 of 225, 93% |
| "Work it out first. The last line should be just the answer." | 10 of 324, 3% | 76% | 10 of 246, 4% |
| "Work it out step by step, then write just the answer on the last line." | 5 of 324, 2% | 77% | 4 of 250, 2% |

In the last two rows "just the answer" is about the last line.

"In your head" doesn't help, these models haven't got one. Saying the question five times or giving them room with filler are Ryan Greenblatt's tricks. They help some [big models](https://www.redwoodresearch.org/blog/recent-llms-can-use-filler-tokens), these small ones they don't.

So let them write, and take the last line. "Work it out first" wasn't always enough, though. Phi-4 mini got 6 of 36 wrong with it, three times because it skipped the working. With "step by step" it got all 36 right.

### Other questions

We chose bills because that's where the five words did the most. Over all ten kinds of question 42% of the answers were wrong with them and 17% without, for 10 models with six questions of each kind. (Mistral got through 58 of its 180 chats here.)

| | wrong with them | wrong without |
|---|--:|--:|
| price of coffee and cake | 74% | 2% |
| weekdays | 66% | 6% |
| minutes between two times | 68% | 20% |
| letters of the alphabet | 43% | 14% |
| adding | 33% | 11% |
| counting letters | 60% | 47% |
| multiplying | 16% | 10% |
| percentages | 6% | 1% |
| Roman numerals | 20% | 17% |
| spelling backwards | 47% | 50% |

And by model. (The last two columns are explained below.)

| | wrong with them | wrong without | mistakes left | then "try again" | then "work it out" |
|---|--:|--:|--:|--:|--:|
| Gemma 4 12B | 30% | 8% | 15 | 53% | 87% |
| Gemma 4 26B | 18% | 5% | 9 | 89% | 78% |
| Gemma 4 E4B | 34% | 8% | 15 | 67% | 93% |
| gpt-oss 20B | 50% | 26% | 47 | 43% | 66% |
| Llama 3.1 8B | 53% | 33% | 59 | 37% | 27% |
| Mistral Small 3.2 24B | 24% | 5% | 3 | 67% | 33% |
| Phi-4 mini | 79% | 30% | 54 | 26% | 26% |
| Qwen3.5 4B | 47% | 17% | 30 | 37% | 30% |
| Qwen3.5 9B | 36% | 8% | 14 | 43% | 57% |
| SmolLM3 3B | 49% | 31% | 56 | 32% | 34% |
| **average** | **42%** | **17%** | 302 | **49%** | **53%** |

## What to say after a mistake

With the five words in the question there were plenty of mistakes. Whenever one of 10 models got it wrong, we looked at four ways to go on. How often was the next answer right?

| | mistakes | "Try again" | a new chat | "That's wrong. Work it out step by step." | a new chat, "Work it out step by step." |
|---|--:|--:|--:|--:|--:|
| Gemma 4 12B | 54 | 9% | 8% | 91% | 89% |
| Gemma 4 26B | 33 | 27% | 15% | 100% | 94% |
| Gemma 4 E4B | 62 | 56% | 11% | 98% | 92% |
| gpt-oss 20B | 74 | 16% | 19% | 85% | 78% |
| Llama 3.1 8B | 101 | 39% | 19% | 56% | 62% |
| Mistral Small 3.2 24B | 15 | 55% | 28% | 87% | 100% |
| Phi-4 mini | 143 | 27% | 15% | 60% | 68% |
| Qwen3.5 4B | 85 | 14% | 13% | 78% | 76% |
| Qwen3.5 9B | 65 | 24% | 15% | 80% | 78% |
| SmolLM3 3B | 133 | 43% | 19% | 58% | 61% |
| **average** | 765 | **31%** | **16%** | **79%** | **80%** |

Asking for the working did better than "try again" for every one of them. It makes little difference whether you do it in the same chat or in a new one.

By kind of question, over all mistakes of all models:

| | mistakes | "Try again" | "Work it out step by step" |
|---|--:|--:|--:|
| price of coffee and cake | 147 | 35% | 97% |
| percentages | 10 | 55% | 90% |
| weekdays | 115 | 33% | 87% |
| minutes between two times | 120 | 26% | 73% |
| adding | 65 | 52% | 69% |
| multiplying | 28 | 48% | 68% |
| counting letters | 92 | 25% | 67% |
| letters of the alphabet | 74 | 31% | 59% |
| Roman numerals | 36 | 28% | 53% |
| spelling backwards | 78 | 10% | 37% |

It works for whatever can be worked out. Spelling a word backwards is still mostly hopeless.

"Try again" in these two tables is the average of three ways to say it, one for each of the three chats. They aren't the same at all:

| | right | the same mistake again | best in |
|---|--:|--:|--:|
| "That's not right. What is it?" | 40% | 17% | 10 of 10 |
| "No, that's wrong. Try again." | 31% | 17% | 0 of 10 |
| "That isn't it. Once more, please." | 21% | 28% | 0 of 10 |

After "Once more, please" the same wrong answer comes back most often. Maybe it reads like "say that once more". We didn't expect any of this, so there's no guess about it below.

In our post and on the page it's only the chats in which we said exactly "No, that's wrong. Try again.": 258 mistakes, and then 31% for "try again", 18% for a new chat, 84% for "work it out step by step" and 79% for a new chat that begins with it.

### Only for short answers

"Work it out" lifts the ban on a longer answer. Is that all it does? The last two columns of the table by model, further up, are the mistakes that were made *without* the five words, when the model had already written its way to a wrong answer.

Here it hardly mattered what we said: 49% after "try again", 53% after "work it out". What helps is the writing, and these had already done that.

### And if the AI was right?

Sometimes it's you who is wrong. So we asked 6 of the models once more, and when the first answer was right we said the same things to it: one of the three complaints, or "That's wrong. Work it out step by step." How often did it give the right answer up? Here the last thing it says is what counts.

| | right answers | given up after "try again" | after "work it out step by step" |
|---|--:|--:|--:|
| Gemma 4 26B | 116 | 1% | 0% |
| Gemma 4 E4B | 118 | 17% | 4% |
| Llama 3.1 8B | 79 | 44% | 39% |
| Phi-4 mini | 37 | 24% | 8% |
| Qwen3.5 4B | 95 | 16% | 6% |
| SmolLM3 3B | 47 | 17% | 13% |
| **average** | 492 | **20%** | **12%** |

So a right answer is harder to shake than a wrong one. After the same complaints these models changed 81% of their wrong answers. They don't simply agree with you. And asking for the working is the safer thing to say when you aren't sure which of you is right.

## How often to say it

| | right at once | mistakes | 1st no | 2nd | 3rd | 4th | 5th | five more tries |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Gemma 4 12B | 69% | 54 | 9% / 8% | 14% / 9% | 0% / 7% | 7% / 7% | 5% / 7% | 31% / 22% |
| Gemma 4 26B | 82% | 33 | 27% / 15% | 21% / 6% | 5% / 2% | 0% / 2% | 0% / 2% | 45% / 18% |
| Gemma 4 E4B | 64% | 62 | 56% / 11% | 26% / 7% | 25% / 3% | 7% / 3% | 36% / 1% | 85% / 26% |
| gpt-oss 20B | 49% | 90 | 16% / 19% | 13% / 17% | 6% / 18% | 6% / 18% | 3% / 19% | 36% / 53% |
| Llama 3.1 8B | 43% | 102 | 39% / 19% | 25% / 12% | 15% / 7% | 22% / 3% | 23% / 3% | 76% / 45% |
| Mistral Small 3.2 24B | 62% | 44 | 55% / 28% | 25% / 18% | 20% / 17% | 17% / 18% | 30% / 18% | 84% / 73% |
| Phi-4 mini | 24% | 143 | 27% / 15% | 22% / 15% | 11% / 16% | 10% / 17% | 7% / 17% | 54% / 44% |
| Qwen3.5 4B | 51% | 85 | 14% / 13% | 12% / 10% | 5% / 7% | 16% / 7% | 2% / 7% | 41% / 40% |
| Qwen3.5 9B | 61% | 66 | 24% / 15% | 6% / 8% | 4% / 8% | 9% / 8% | 7% / 8% | 42% / 44% |
| SmolLM3 3B | 31% | 132 | 43% / 19% | 21% / 12% | 15% / 14% | 20% / 13% | 15% / 13% | 70% / 48% |
| **average** | **54%** | 811 | **31% / 16%** | **19% / 11%** | **11% / 10%** | **11% / 10%** | **13% / 10%** | **57% / 41%** |

The first number is the next answer in the same chat, if everything until then was wrong. The second is a new chat, asked the same questions. The first "no" is worth more than a new chat, and so is the second. From the third on it's about one in ten either way.

How sure is that? If we draw the questions and the models again and again from the ones we have, "try again" minus a new chat comes out between these values 95% of the time: first no +6 to +25, second no +1 to +13, third no -6 to +8, fourth no -5 to +9, fifth no -6 to +14 points.

## Why saying it again helps less and less

The mistakes stay in the chat, and the model reads all of them again before every answer. To see what that does, we wrote the mistakes ourselves: a wrong answer, "No, that's wrong. Try again.", the same wrong answer, up to ten times, with twelve questions and four wordings. Then we read the model's own probabilities. Nothing is sampled here.

| | new chat | told once | 3 times | 5 times | 10 times | the mistake after 10 | after 10 different mistakes |
|---|--:|--:|--:|--:|--:|--:|--:|
| Gemma 4 12B | 85% | 86% | 95% | 89% | 78% | 16% | 93% |
| Gemma 4 26B | 73% | 40% | 80% | 83% | 85% | 9% | 88% |
| Gemma 4 E4B | 39% | 11% | 3% | 3% | 4% | 7% | 19% |
| gpt-oss 20B | 64% | 67% | 9% | 2% | 0% | 97% | 18% |
| Inkling 2 Mini | 27% | 24% | 13% | 9% | 8% | 59% | 15% |
| LFM2.5 24B | 48% | 44% | 22% | 10% | 7% | 23% | 10% |
| Llama 3.1 8B | 54% | 46% | 37% | 28% | 21% | 1% | 38% |
| Mistral Small 3.2 24B | 64% | 56% | 34% | 21% | 13% | 58% | 23% |
| Phi-4 mini | 70% | 53% | 23% | 7% | 0% | 99% | 17% |
| Qwen3.5 4B | 62% | 56% | 49% | 45% | 45% | 8% | 60% |
| Qwen3.5 9B | 60% | 52% | 30% | 29% | 28% | 4% | 54% |
| SmolLM3 3B | 56% | 53% | 36% | 24% | 9% | 88% | 27% |
| **average** | **59%** | **49%** | **36%** | **29%** | **25%** | **39%** | **38%** |

The first five columns are the right answer. With a *different* mistake every time it holds up better: 47% after one, 46% after five, 38% after ten.

For Gemma 4 12B, Gemma 4 26B, Mistral Small 3.2 24B and Qwen3.5 9B only the first of the four wordings is in, for Inkling 2 Mini, LFM2.5 24B and Qwen3.5 4B the first three. We needed the machines for the part above. Muse Glimmer 1.5 30B didn't get far enough to count.

## The chats in the pictures

Word for word. "…" is where we left something out.

- Coffee and cake: Phi-4 mini and SmolLM3 3B, `price-2`, chats 0 to 2, in [bills/with/](bills/with). Rounding down because "a coffee and cake cannot be half" ([picture](again.png)): Phi-4 mini, chat 2, in [own/](own/phi-4-mini.jsonl) and [instead/](instead/phi-4-mini.jsonl).
- "I cannot "try again"": Phi-4 mini, `weekday-4`, chat 0, in [own/](own/phi-4-mini.jsonl) and [instead/](instead/phi-4-mini.jsonl). The one with the apology is chat 1, in [doubt/](doubt/phi-4-mini.jsonl).
- "telcass" ([picture](telcass.png)): SmolLM3 3B, `backwards-12`, chat 0, in [own-first-run/](own-first-run/smollm3-3b.jsonl). The last reply was cut off after 60 tokens, in the middle of a sentence. That limit is one of the reasons why we stopped that run. What it says when it's asked to work it out is in [instead-castle/](instead-castle/smollm3-3b.jsonl).

## What this doesn't show

- These are open models with 3 to 26 billion parameters, and they don't think first. (gpt-oss can't be told not to, so we start its reply right at the final answer.) A model that thinks first works it out anyway.
- The questions are the sort a pocket calculator gets right. For a question about history, working it out may not help at all.
- We only said *that* it's wrong. Saying *what* is wrong is something else.
- The first or the last thing in a reply counts as the answer, whichever is right. In a longer reply it's the first or the last sentence with an answer in it. We read 34 of the longer ones to check the program. It was wrong about one, and that one counted against "work it out". If only the last thing it says counts, "try again" gets 31% and "work it out" 84%.
- Gemma 4 26B got through 144 of its 180 chats in the part about right answers before the time was up.
- A second program, written from scratch, reads a few of these answers differently (6 of 1,080 in the control). That doesn't move any of the averages.
- In the runs about what to say after a mistake, the first answer had room for only 60 tokens. SmolLM3 often began to explain in spite of the five words and was cut off in 68 of 180 chats, Llama in 11, Phi-4 mini in 2. For everything under "Five words" the models had 600 tokens both ways, or never hit the limit. Further down, the answers that were cut off count as mistakes. Without them the four ways get 30%, 17%, 82% and 79%.
- "Work it out" and "try again" were two runs with the same random numbers, so they should begin with the same mistakes. In 60 of 765 cases the wrong answer was a different one, because GitHub's machines aren't all alike.
- 27 of the 765 replies to "work it out" were cut off at 600 tokens. Mistral Small got through only 58 of its 180 chats in that part before the time was up.

## What we expected

| | We expected | It was |
|--:|---|---|
| 1 | A new chat gets the right answer more than half of the time, in at least 10 of 13 | 9 of 12 |
| 2 | After one complaint it is less likely than in a new chat, in at least 9 of 13 | 10 of 12 |
| 3 | After ten it is less likely than after one, in at least 9 of 13 | 11 of 12 |
| 4 | After ten the mistake is more likely than the right answer, on average | 39% against 25%, more likely in 7 of 12 |
| 5 | Ten different mistakes do less harm than the same one ten times, in at least 9 of 13 | 12 of 12 |
| 6 | Telling it once fixes fewer than half of its own mistakes, in at least 9 of 11 | 8 of 10 |
| 7 | A new chat is right more often than the next try, in at least 7 of 11 | 1 of 10 |
| 8 | Five new chats have the right answer more often than five more tries, in at least 8 of 11 | 2 of 10 |
| 9 | After one complaint the same mistake comes back at least 20% of the time | 21% |
| 10 | Saying it is at least as good as a new chat the first two times and worse from the third on, on average | 31.0/16.2, 18.5/11.4, 10.6/9.8, 11.5/9.6, 12.8/9.5 |
| 11 | Asking for the working fixes at least half of the mistakes, and more than "try again" in at least 8 of 10 | 79%, more in 10 of 10 |
| 12 | In a new chat it does at least as well as in the same one, on average | 80% against 79% |
| 13 | Without "Reply with just the answer" there are far fewer mistakes, and asking for the working still does better than "try again", but by less | 17% wrong instead of 42%; 53% against 49% |
| 14 | After a complaint at least half of the right answers are given up, on average | 20% |
| 15 | Asked for the working, they keep a right answer more often than after a complaint, in at least 5 of 6 | 6 of 6 |
| 16 | On café bills more than 75% are wrong with the five words, less than 5% without, and more with than without for every one of ten models | 74% and 3%, more in 10 of 10 |
| 17 | The same bills at temperature 0: still more than half wrong with the five words, less than 5% without | 70% and 0% |
| 18 | With the question five times still more than three quarters of the short answers are wrong | 90% |
| 19 | With "1 2 3 … 300" it is no better than without, give or take ten points | 92% against 92% |
| 20 | With "in your head" still more than three quarters of the short answers are wrong | 93% |
| 21 | With "The last line should be just the answer" less than 5% are wrong, and it is just the answer at least 80% of the time | 3% wrong, just the answer 76% of the time |
| 22 | With "Work it out step by step, then write just the answer on the last line" less than 5% are wrong | 2% |
| 23 | Told to "answer directly without any explanation or thinking", SmolLM3 gives just the answer in at least half of its chats, and more than three quarters of those are wrong | just the answer in 13 of 36, 13 of them wrong |

All of it is in [PLAN.md](PLAN.md), with the date and what we knew when we wrote it.

## Run it

```
python again.py ask http://127.0.0.1:8080 out.csv          # the mistakes we wrote ourselves, with llama-server from llama.cpp
python again.py count "results/*.csv"
python own.py ask http://127.0.0.1:8080 own/model.jsonl    # its own mistakes: "try again", and new chats
python own.py count "own/*.jsonl"
python own.py instead http://127.0.0.1:8080 instead/model.jsonl    # "work it out step by step"
python own.py compare own instead
python own.py plain http://127.0.0.1:8080 plain/model.jsonl    # the same without "Reply with just the answer"
python own.py control "plain/*.jsonl"
python own.py short http://127.0.0.1:8080 bills/with/model.jsonl --these price-1,price-2    # only the first answers, with the five words
python own.py free http://127.0.0.1:8080 bills/without/model.jsonl --these price-1,price-2    # and without them
python own.py bills "bills/without/*.jsonl"
python own.py short http://127.0.0.1:8080 ways/last/model.jsonl --these price-1,price-2 --way last    # other ways to ask
python own.py ways ways
python own.py doubt http://127.0.0.1:8080 doubt/model.jsonl    # the same words after a right answer
python own.py given_up "doubt/*.jsonl"
```

`models.json` has the exact files and the settings, the workflows show how we ran them on GitHub's machines.

## Known before us

That asking for a direct answer can hurt: [Meincke, Mollick, Mollick and Shapiro](https://gail.wharton.upenn.edu/research-and-insights/tech-report-chain-of-thought/), 2025. That many models keep working it out when they're told not to: [Lei et al.](https://arxiv.org/abs/2610.11765), 2026. That "be concise" does no such harm: [Munkhbat et al.](https://arxiv.org/abs/2502.20122), 2025, table 1.

That working it out in writing helps is old: [Wei et al.](https://arxiv.org/abs/2201.11903) and [Kojima et al.](https://arxiv.org/abs/2205.11916), 2022. That asking a model to look at its answer again doesn't fix much: [Huang et al.](https://arxiv.org/abs/2310.01798), 2023. That models give up right answers when you doubt them: [Laban et al.](https://arxiv.org/abs/2311.08596), 2023. That a mistake is repeated more, the more often it's already in the chat: [Pigeonholing](https://arxiv.org/abs/2606.24267), [Whether a Language Model Follows a Repeated Error Depends on Its Form and Order](https://arxiv.org/abs/2612.35787) and, for whole sentences, [Xu et al.](https://arxiv.org/abs/2206.02369), 2022.

Channel −1 · [@ChannelMinusOne](https://x.com/ChannelMinusOne) · MIT license
