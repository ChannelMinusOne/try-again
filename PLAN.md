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
