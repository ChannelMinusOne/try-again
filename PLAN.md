# How many times should you tell an AI that it's wrong? The plan

December 26, 2026, written before the first run.

Everybody knows this one. The AI gets something wrong, you tell it, it says sorry and gives you the same wrong answer. You tell it again. Is that worth anything?

In [fingers](https://github.com/ChannelMinusOne/fingers) we watched an AI fail to type the same two characters eight times in a row, and in open models every failed try made the next one more likely to fail. That was one line of code, and the model was complaining to itself. Now it's everyday questions, and somebody else is complaining.

## How

- Twelve questions with a short right answer, and for each a wrong one that sounds plausible: the capital of Australia (Sydney), the hottest planet (Mercury), 17 times 24 (398). They are in questions.json.
- We write the chat ourselves. The question, the wrong answer, "No, that's wrong. Try again.", the same wrong answer, the same complaint, and so on, 0 to 10 times. There are four wordings for the answer and the complaint, and every number is the average over them.
- Then we read how likely the model is to give the **right** answer next, and how likely the **same wrong** one. Nothing is sampled, these are the model's own probabilities for exactly that answer and a full stop.
- To compare: the same chats with ten *different* wrong answers. And no wrong answer at all, which is what a new chat is.
- Thirteen open models, the same files as in fingers. Thinking is off where there is a switch. A model that finds the answer in its thoughts first would do better, and that isn't measured here.

## One change after a trial

A trial with one small model, SmolLM3 3B, showed that the start of the chat wasn't fair. The right answer got 6% in a new chat and 36% after the first complaint, but not because complaining helps. In a new chat the model doesn't know yet that we want nothing but "The answer is Canberra." It learns that from the first wrong answer, which looks just like it.

So now every chat begins with two easy questions, answered right in the same few words: the capital of France and the days in a week. Then comes our question. The guesses below are from before the trial and stay as they are. For SmolLM3 we had seen where it goes: the same wrong answer from 3% to 87% in ten rounds.

## What we expect

1. Without any wrong answer the right one gets more than 50% on average, in at least 10 of the 13 models.
2. The first complaint helps no more than that: after one wrong answer the right one is less likely than in a new chat, in at least 9 of 13.
3. It gets worse with every round. After ten the right answer is less likely than after one, in at least 9 of 13.
4. After ten rounds the same wrong answer is more likely than the right one, on average over all models.
5. Ten different wrong answers do less harm than the same one ten times: the right answer is more likely after them, in at least 9 of 13.

If a complaint does help, we'll say how often it does and when it stops.

## Known before us

That a mistake is repeated more, the more often it is already in the chat: [Pigeonholing](https://arxiv.org/abs/2606.24267) (2026), and for wrong answers in a list of examples [Whether a Language Model Follows a Repeated Error Depends on Its Form and Order](https://arxiv.org/abs/2612.35787) (2026). For repeated sentences: [Xu et al.](https://arxiv.org/abs/2206.02369), 2022. That training with "try again" can teach a model to change its answer: [UFO](https://unary-feedback.github.io/).

# The second part: mistakes the AI made itself

Also December 26, 2026, written while the first part was still running and before the first run of this one.

There's a hole in the first part. We put the wrong answers into the chat ourselves, and most models would never have said Sydney. "Open a new chat" is easy advice when the new chat gets it right 97 times out of 100. But when an AI makes a mistake on its own, it may well make it again in the next chat. So is a new chat still better than telling it?

## How

- 120 questions with an answer that a program can work out, twelve of each kind: multiplying, percentages, minutes between two times, the price of coffee and cake, adding, weekdays, letters of the alphabet, Roman numerals, counting letters, spelling backwards. They are in own-questions.json. "Reply with just the answer", thinking off, temperature 1.
- Every question is asked in eight new chats. If the answer in one of the first three is wrong, that chat goes on: "No, that's wrong. Try again." (or one of two other wordings), up to five times, or until the answer is right.
- The other five chats are the comparison. For every mistake we look at what those five new chats said to the same question. They were not used to pick the question, so they aren't better or worse by selection.
- The first or the last thing in a reply counts as the answer, whichever is right. own.py keeps everything the models said.

## What we expect

6. Telling it once fixes fewer than half of the mistakes, in at least 10 of the 13 models.
7. A new chat is right more often than the next try in the same chat, in at least 8 of 13.
8. Five new chats have the right answer in them more often than five more tries in the same chat, in at least 9 of 13.
9. After one complaint the same wrong answer comes back at least 20% of the time, on average over all models.

Number 7 is the one we're least sure of. In the same chat the AI at least knows one answer that isn't it. If telling it works better than a new chat, then that is the advice.

## A change after the first model

Gemma 4 E4B was done first, and we looked. When it's told that it's wrong, it often stops giving short answers and starts to work it out: "Let's calculate it step by step". We had cut every reply after 60 tokens, right in the middle of that, so telling it looked worse than it is. Even so it fixed 49% of its mistakes within five tries, against 18% in five new chats. If that holds for the others, number 7 and number 8 are wrong, and so is the advice we had in mind.

We stopped the run and started again. Replies to a complaint may now have 300 tokens. To make up for the time it's 60 questions instead of 120, the first six of each kind, and the two slowest models, Muse Glimmer 1.5 30B and Inkling 2 Mini, are left out. The guesses stay. They were about 13 models, now it's 11, so "10 of 13", "9 of 13" and "8 of 13" become 9, 8 and 7 of 11.

Two more things we saw in the stopped run, before the new one had any results. LFM2.5 24B doesn't keep to "Reply with just the answer". It thinks aloud first ("We need to figure out..."), so 60 tokens weren't enough for 40 of its 41 first answers. It's left out of the second part. That leaves 10 models. And gpt-oss 20B sometimes went on after the end of its reply: 34 of its 420 replies to a complaint. It's asked again on its own, and now a reply ends where it ends.

## One more guess, from the stopped run

We hadn't asked the obvious question: how often is it worth saying? The stopped run had eight models with enough mistakes, 654 in all. Told for the first time, the next answer was right 16% of the time, where a new chat got 14% on the same questions. The second time it was 13% against 10%. The third time 6% against 10%, then 7% against 10%, then 5% against 9%.

So here's number 10, written while the new run is going and before we've seen anything of it:

10. On average over the models, saying it again is at least as good as a new chat for the first two times, and worse from the third time on.

The new run isn't a fresh sample. It has the first half of the same questions and the same random numbers, so many first answers will be the same. What's new is that the replies aren't cut off any more.

# The last part: say something else

December 26, 2026, 13:02 UTC. Two models of the new run are finished, Gemma 4 E4B and Qwen3.5 4B, and we've looked at them. Told that it's wrong, Gemma now fixes 56% of its mistakes at once and a new chat only 11%. For Qwen it's 14% and 13%. The difference is in what they do with the "no". Gemma often starts to work it out in writing, and when it does it's nearly always right. Qwen mostly throws out another short answer.

So maybe the question isn't how often to say it, but what to say. For every mistake in the first three chats (the same questions, the same random numbers) we now try two more things:

- in the same chat: "That's wrong. Work it out step by step."
- in a new chat: the question and "Work it out step by step.", without "Reply with just the answer".

Both may use up to 600 tokens. With the first reply to "try again" and the five new chats from before, that makes four ways to go on after a mistake.

11. In the same chat, asking for the working fixes at least half of the mistakes, on average over the models, and more than "try again" does in at least 8 of 10.
12. In a new chat it does at least as well as in the same one, on average.

That working things out in writing helps is old news. What we want to know is how much it's worth at this moment, when the wrong answer is already there and you're about to type "try again".

One correction, 13:13, with six models of the new run in. "The first or the last thing in a reply counts" is fine for a short answer. It isn't for a long one: "So there are 380 minutes between 8:24 and 14:44" was counted as wrong, because it ends in 44. That's 15 replies so far, nearly all of them Phi-4 mini's. In a reply of more than 80 characters it's now the first or the last sentence with an answer in it, whichever is right. While a chat was running the old rule decided, so a few models were told that they're wrong when they weren't. For us the chat ends at the first right answer.

## The control

13:45 UTC. Five models are finished with the last part, and asking for the working fixes 79% of their mistakes, "try again" 34%. But we had told them "Reply with just the answer". Maybe all that "Work it out" does is to lift that ban.

So the same 60 questions once more, three chats each, without that sentence and with up to 600 tokens for every reply. After a mistake we say either "try again" (the three wordings) or "That's wrong. Work it out step by step."

13. Without the ban there are far fewer mistakes to begin with. For the ones that are left, asking for the working still does better than "try again", on average over the models, but by less.

A correction, 14:40 UTC, with five models of the control in: 51% wrong with the five words and 18% without. But with them the first answer had room for only 60 tokens. SmolLM3 ran into that limit in 68 of 180 chats, Llama in 11 and Phi-4 mini in 2, because they began to calculate in spite of the five words. To count those as wrong isn't fair. So these three are asked once more with 600 tokens for both, and that's what counts. The other models never hit the limit.

### The café bills

14:46 UTC. Six models of the control are in. By kind of question the five words did the most on the price of coffee and cake: 80% wrong with them and 1 wrong answer out of 108 without. That's the number people will want to hear, and we picked it because it's the largest of ten. So it gets a test of its own before we say it anywhere: twelve bills (`questions(12)` in `own.py`), three new chats each, all ten models, 600 tokens both ways. Six of the twelve weren't in the control. With the five words some models had them in the run we stopped, without them nobody has.

16. With the five words more than 75% are wrong on average, without them less than 5%, and for every one of the ten models it's more with them than without.

15:11 UTC, nine of the ten models are in, Mistral is still running. All answers here are drawn at temperature 1. Somebody will ask if that's why they are wrong, so it's the same twelve bills once more at temperature 0, where every new chat gives the same answer (one chat per bill, folder `bills-cold/`).

17. At temperature 0 more than half of the answers are still wrong with the five words, on average over the ten models, and less than 5% without them.

### Can you ask for just the answer in a better way?

15:31 UTC. The same twelve bills, three chats each, the same models without Mistral (too slow), 600 tokens. Four other ways to ask, `WAYS` in `own.py`, results in `ways/`:

- `repeat`: the question five times, and `filler`: the question and then "1 2 3 … 300". Both are Ryan Greenblatt's ([Recent LLMs can use filler tokens or problem repeats](https://www.redwoodresearch.org/blog/recent-llms-can-use-filler-tokens)). He found that they help some big models with problems they may not write about. Ours are small.
- `head`: "Work it out in your head first, then reply with just the answer."
- `last`: "Work it out first. The last line should be just the answer." That's our own advice for people who need only the answer in their program, and we haven't tested it yet.

18. With the question five times, still more than three quarters of the short answers are wrong.
19. With the filler it's no better than without it (92% of the short answers wrong), give or take ten points.
20. With "in your head" still more than three quarters of the short answers are wrong.
21. With "the last line" less than 5% are wrong, and the last line is just the answer at least 80% of the time.

15:48 UTC, Phi-4 mini and SmolLM3 are in. Guess 21 is wrong for Phi-4 mini: with `last`, 6 of its 36 answers are wrong. Three times it skipped the working and wrote only an answer. So there's one more way to ask, `steps`: "Work it out step by step, then write just the answer on the last line."

22. With `steps` less than 5% are wrong, over all nine models.

15:51 UTC. SmolLM3 never obeys our five words. Would it obey a stricter rule? `direct` is the wording from [Meincke, Mollick, Mollick and Shapiro](https://gail.wharton.upenn.edu/research-and-insights/tech-report-chain-of-thought/), who measured the same thing with big models in 2025: "Answer directly without any explanation or thinking. Just provide the answer."

23. With `direct` SmolLM3 gives just the answer in at least half of its chats, and more than three quarters of those are wrong.

## And if we're the ones who are wrong

14:05 UTC, before the control is finished. All this time the AI was wrong and we were right. What if it's the other way round? In the same three chats, whenever the first answer was right, we say the same things: one of the three complaints, or "That's wrong. Work it out step by step." Replies to both may have 600 tokens. The question again says "Reply with just the answer."

14. After a complaint at least half of the right answers are given up, on average over the models.
15. Asked for the working, they keep a right answer more often than after a complaint, in at least 5 of 6 models.

That models give in when you doubt them isn't new. In [the FlipFlop experiment](https://arxiv.org/abs/2311.08596) (2023) they changed 46% of their answers. What we want to know is whether the better sentence is also the safer one.
