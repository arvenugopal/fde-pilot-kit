# How language models work

After this chapter you can explain a language model from the input text to the last output token. You can draw a transformer, calculate attention by hand, and describe the training stages. You can also explain why a model is slow, why it invents facts, and why the same question can give two answers.

::: {.added title="Start here"}
**In plain words:** This chapter shows how a language model turns your text into an answer, one token (a small piece of a word) at a time. You need no maths background. Many technical questions start here.

**Time:** about 30 minutes to read and 20 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch05
python3 next_token.py
python3 -m pytest -q test_ch05.py
```

**You should see:**

```text
after 'the': {'pump': 0.75, 'filter': 0.25}
after 'is':  {'broken': 0.75, 'loud': 0.25}
generate:    the filter is broken
right token had probability 0.9: loss 0.11
right token had probability 0.5: loss 0.69
right token had probability 0.01: loss 4.61
```

The full expected output is in `out_next_token.txt`. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. An `s` is a skipped test: it needs the optional `tiktoken` library. That is fine.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. For "No module named numpy", run `pip install -r handbook/requirements.txt` from the `fde-pilot-kit` folder.

**Go further:** read "Quantization: run big models on small machines" and "Fine-tuning with LoRA" in this edition.
:::

You need no machine learning background. Some companies test this in depth. Candidates for the forward deployed role at Databricks report questions on the transformer architecture and on training [S1]. A candidate at Mistral reports questions on KV caching and embeddings [S2].

## The one-minute picture

A large language model (LLM) is a function. The input is a list of tokens. A **token** is a short piece of text, often a word or a part of a word. The output is one probability for every possible next token.

To write an answer, a program runs a loop:

1. Give the model all tokens so far.
2. Get the probabilities for the next token.
3. Pick one token and add it to the list.
4. Repeat until the model picks a special "end" token or reaches a limit.

```mermaid {caption="One step of a language model. The loop runs once for each output token"}
flowchart LR
  A["Text so far"] --> B["Tokens<br/>(numbers)"]
  B --> C["Model<br/>(many layers)"]
  C --> D["Probability<br/>of each<br/>next token"]
  D --> E["Pick one<br/>and add it"]
  E --> A
```

Here is the smallest possible language model. It counts which word follows which word.

```{.python include="code/ch05/next_token.py" region="train"}
```

We train it on four short sentences about pumps and filters. This is the real output:

```{.text include="code/ch05/out_next_token.txt"}
```

Look at the third line. The training text says that the filter is broken. But the answer does not come from that sentence. This model only knows that "broken" is the most common word after "is".

A real LLM differs in two ways. It looks at all earlier tokens, not only at the last one. And it does not store counts. It stores billions of learned numbers. These numbers are called **parameters** or weights. But the task is the same: predict the next token.

**Loss** is the number that training tries to make small. For one token it is minus the logarithm of the probability that the model gave to the right token. A probability of 0.9 gives a loss of 0.11. A probability of 0.01 gives 4.61. So the model is punished hard when it was sure and wrong. The full name is cross-entropy loss. Some people report **perplexity** instead: e to the power of the average loss. A loss of 0.69 is a perplexity of 2. The model is then as unsure as with two equally likely tokens.

## Tokens

A **tokenizer** cuts text into tokens and gives each token a number. Most tokenizers learn their pieces from a large text collection. Common words become one token. Rare words are cut into parts.

We ran five texts through a real tokenizer. It is `o200k_base` from tiktoken, the open tokenizer library of OpenAI [S3]. The library uses it for GPT-4o and GPT-5. The bars show the cuts.

```{.text include="code/ch05/out_tokens_demo.txt"}
```

The table under the cuts compares one customer message in three languages. `cl100k_base` is the older tokenizer of GPT-4. With it, the Arabic message needs 2.78 times as many tokens as the English one. With the newer tokenizer it is only 1.19 times. German is 1.38 times with the old one and 1.11 times with the new one. This is one short text, so do not use these factors for a budget. Measure your own data.

Why this matters in a project:

- **Cost and speed.** You pay per token, and the model writes token by token. A German or Arabic customer can pay more for the same content.
- **Limits.** The maximum input is counted in tokens. For the current Claude models, 1 million tokens is about 555,000 English words. Before a tokenizer change it was about 750,000 [S4]. So a new model can need more tokens for the same text.
- **Letters and digits.** The model does not see letters. In our output, "strawberry" with the space before it is one token, so its letters are not visible. Without the space, the same word becomes three tokens: st, raw, berry. The number 12345678 is cut into 123, 456 and 78. This is one reason for mistakes in counting letters and in long arithmetic.

::: mistake
Do not count tokens for one vendor with the tokenizer of another vendor. Use the token counter of the model that you will really use, on real customer text, in the customer's language.
:::

## Inside the transformer

The **transformer** is the network design behind almost all current LLMs. It comes from the 2017 paper "Attention Is All You Need" [S5]. The paper was about translation. It had two halves: an encoder that reads and a decoder that writes. In each layer, the decoder also looked at the output of the encoder. This step is **cross-attention**: the queries come from the decoder, the keys and values from the encoder [S5].

Most chat models today use only the decoder half, so they have no cross-attention. Many embedding models for search use only an encoder.

### From token to vector

A **vector** is a list of numbers. The model has a big table with one vector for each token in its vocabulary. This vector is called an **embedding**. In Llama 3.1 70B, an older open model with a simple design, each vector has 8,192 numbers [S6].

At the start, the token "bank" always gets the same vector. It does not matter whether the text is about money or about a river. The layers of the network then change the vector, so that it fits the context. This is the main job of attention.

### Attention: tokens look at each other

**Attention** lets each token collect information from other tokens. Each token gets three new vectors. The model makes them by multiplying the token's vector with three learned tables of numbers (weight matrices).

- **Query:** what am I looking for?
- **Key:** what do I offer?
- **Value:** what information do I give if you choose me?

Think of the sentence "The server crashed because it was too hot". The word "it" must find out what it stands for. We keep only three tokens: server, crashed, it. Each token has only two numbers, and we chose the three tables by hand. The steps are the same as in a real model.

1. Compare the query of "it" with the key of every token. The comparison is a dot product: multiply number by number, then add.
2. Divide by the square root of the key size, here the square root of 2. This keeps the scores in a good range.
3. Turn the scores into weights with **softmax**. It makes all numbers positive, and they sum to 1.
4. Add up the values, each multiplied by its weight. The result is the new vector for "it".

```{.python include="code/ch05/attention.py" region="attention"}
```

This is the printed result for our three tokens:

```{.text include="code/ch05/out_attention.txt"}
```

Check the row "it" by hand. Its query is (2, 0). The key of "server" is (2, 0). The dot product is 4. Divided by 1.41 it is 2.83, the highest score. After softmax, "it" takes 80% from "server", 1% from "crashed" and 19% from itself. Before attention, "it" was the vector (1, 1). Now it is (0.99, 0.20), very near to "server", which is (1, 0). The word has found its meaning. In a real layer, this result is added to the old vector. So a token also keeps its own information.

### The causal mask

A model that predicts the next token must not see it during training. So each token may look only at itself and at earlier tokens. This rule is the **causal mask**. The code sets the scores of later tokens to minus infinity, and softmax turns them into 0. You see the zeros in the top right corner of the weights.

The mask has a useful effect. Later tokens never change the result for earlier tokens. So the work for earlier tokens can be kept and used again. This is the idea behind the KV cache, which comes below.

### Many heads

One attention pass can follow only one kind of link. So the model runs several smaller ones side by side, with different learned tables. Each one is a **head**. One head may link pronouns to nouns. Another may link a bracket to its partner. Nobody assigns these jobs. They appear in training, and many are hard to explain.

```{.python include="code/ch05/attention.py" region="multihead"}
```

The last multiplication, with `w_o`, mixes the results of all heads.

### Position

The attention score of two tokens does not depend on where they stand. Without a mask, "dog bites man" and "man bites dog" would give the same result. The causal mask gives a model some information about the order [S27]. But models normally get a clear position signal too. The 2017 paper added a fixed pattern of sine and cosine numbers to each input vector [S5]. A common method today is **RoPE** (rotary position embedding). It rotates queries and keys by an angle that depends on the position. The score then also depends on the distance between two tokens [S7].

### Layers and parameters

After attention comes a **feed-forward network**. It works on each token alone: multiply, apply a simple non-linear function, multiply again. A short way to remember it: attention moves information between tokens, and the feed-forward part works on it inside each token.

Attention plus feed-forward is one **layer**. The result of each part is added to the vector instead of replacing it. This is a **residual connection**. A **normalisation** step keeps the numbers in a stable range. The 2017 paper used layer normalisation after each part [S5]. Many newer models normalise before each part. They often use RMSNorm, a simpler version [S28]. Llama 3.1 70B has 80 such layers [S6].

At the end, the vector of the last token is compared with an output table. This gives one score for each token in the vocabulary. These scores are called **logits**. Softmax turns them into probabilities.

Where do the 70 billion parameters sit? We calculated it from the public configuration file [S6]:

| Part | Parameters | Share |
|---|---|---|
| Attention tables, 80 layers | 12.1 billion | 17% |
| Feed-forward tables, 80 layers | 56.4 billion | 80% |
| Input and output tables | 2.1 billion | 3% |
| Total | 70.6 billion | 100% |

So most of the weights are not in attention.

### Mixture of experts

In a **mixture of experts** (MoE) model, a layer has many feed-forward networks, called experts. A small router picks a few of them for each token. The open model gpt-oss-120b has 117 billion parameters, but only 5.1 billion are active for one token [S8]. That is about 4%.

So an MoE model needs memory for all its parameters, but the compute of a much smaller model. The total decides which GPU you need. The active number has a big effect on speed.

::: say
"A transformer turns tokens into vectors and sends them through many layers. The layers have the same structure, but each has its own weights. In each layer, attention lets every token collect information from earlier tokens. Then a feed-forward network works on each token alone. At the end we get a probability for every possible next token. We pick one, add it and repeat."
:::

## How a model is trained

### One training step

Training changes the parameters in small steps so that the loss goes down. One step has four parts:

1. **Forward pass.** Predict on a group of examples and measure the loss.
2. **Backpropagation.** Go back from the loss to the input, layer by layer. This gives one number for each parameter, the **gradient**. It says how the loss changes if this parameter grows a little.
3. **Update.** Move each parameter a little against its gradient. This is **gradient descent**. The size of the move is set by the **learning rate**.
4. Repeat with the next group.

Here is one step for a tiny model with one weight: prediction = weight × input.

```{.python include="code/ch05/gradient.py" region="step"}
```

The input is 2 and the right answer is 6, so the best weight is 3. We start with weight 0:

```{.text include="code/ch05/out_gradient.txt"}
```

Check the first line by hand. The prediction is 0, the error is −6 and the loss is 36. Now go back. The squared error gives 2 × −6 = −12. Multiply by the input 2, and the gradient is −24. It is negative, so the weight must grow: 0 + 0.1 × 24 = 2.4. With rate 0.1 we are almost at 3 after four steps. With rate 0.3 each step jumps too far, and the loss explodes.

An LLM does the same with billions of weights. For the final scores, the gradient is simple: probability minus target. The target is 1 for the right token and 0 for all others. Say our pump model gives "broken" 0.75 and "loud" 0.25, and "loud" is right. The gradients are 0.75 and −0.75. So the score of "broken" goes down and the score of "loud" goes up.

Two more facts for a theory round. The program that makes the update is the **optimizer**. A common one is AdamW. It adapts the step size for each parameter and pulls the weights slightly towards zero [S29]. And one pass trains on all positions of a text at once. The causal mask makes this possible, because no position can see its own answer.

### The training stages

A modern assistant goes through several stages.

```mermaid {caption="From random numbers to an assistant"}
flowchart LR
  A["Pre-training:<br/>predict the<br/>next token"]
  B["Instruction<br/>tuning: copy<br/>good answers"]
  C["Preference<br/>tuning: prefer<br/>better answers"]
  D["Reinforcement<br/>learning: solve<br/>tasks for reward"]
  A --> B --> C --> D
```

**1. Pre-training.** The model reads a huge amount of text and code and predicts each next token. Nobody needs to label the data, because the next token is the label. Here the model learns language, facts and patterns. Traditionally, this stage costs the most compute. The result is a **base model**. It continues text, but it does not behave like an assistant. If you ask it a question, it may answer with more questions.

**2. Instruction tuning**, also called supervised fine-tuning (SFT). The model trains on examples of a request with a good answer. The task is still next-token prediction. But now it learns the form of a helpful answer.

**3. Preference tuning.** People or another model compare two answers and mark the better one. In classic **RLHF** (reinforcement learning from human feedback), these choices train a second model that gives scores. This is the reward model. Reinforcement learning then pushes the LLM to answers with high scores. **DPO** (direct preference optimization) skips the reward model and learns directly from the pairs [S9].

In the InstructGPT paper of 2022, people preferred the answers of a tuned model with 1.3 billion parameters. The other model was GPT-3, with 175 billion [S10].

**4. Reinforcement learning on tasks.** The model tries to solve a task, for example a math problem or a code change. A program checks the result and gives a reward. Good attempts become more likely. The DeepSeek-R1 paper reports that reasoning can grow this way, without examples of reasoning written by people [S11]. Such training is a main ingredient of today's **reasoning models**, but many vendors do not publish the full recipe. These models write a long chain of thinking tokens before the answer.

**Distillation** means that a small model (the student) learns from the outputs of a larger model (the teacher). The name comes from a paper of 2015 [S12]. It is a common way to get a small and cheap model with good quality on known tasks. Read the terms of the teacher model first. Some vendors forbid training a competing model on their outputs.

### Training on many GPUs

An interviewer who asks about "training strategies" may also mean this. A **GPU** is a chip that does many calculations at the same time.

| Method | What is split | When you need it |
|---|---|---|
| Data parallel | Each GPU has a full copy of the model and other examples. They share the changes after each step | The model fits on one GPU |
| Tensor parallel | One layer is cut across GPUs | One layer is too big or too slow |
| Pipeline parallel | GPU 1 has the first layers, GPU 2 the next layers | The model does not fit |
| Mixed precision | Nothing. Most calculations use 16-bit numbers. A master copy of the weights stays at 32 bits [S30] | Almost always |

Large training runs combine the three ways to split and add mixed precision. You will rarely do this as a forward deployed engineer.

## How an answer is produced

Using a trained model is called **inference**.

### Sampling: temperature and top-p

The model gives probabilities. Then a program must pick one token. **Temperature** changes the probabilities before the pick. A low value makes the best token stronger. A high value makes the choice more even. **Top-p** keeps only the most likely tokens until their probabilities reach p, and drops the rest. **Top-k** is simpler: it keeps the k most likely tokens.

```{.python include="code/ch05/sampling.py" region="sampling"}
```

The candidates for "The pump is ..." with our example scores:

```{.text include="code/ch05/out_sampling.txt"}
```

Temperature 0 always takes the best token. This makes the output more stable. It does not make it more true. If the best token is wrong, you now get the wrong answer every time.

::: warn
Many books still say "set temperature to 0". Claude Opus 5.6 can refuse a request with `temperature`, `top_p` or `top_k` (error 400) [S13]. The same can happen with Sonnet 5.6 [S4]. OpenAI warns of the same error for gpt-5.4 [S19]. For GPT-6 we found no clear statement, so test it. Google's Interactions SDK marks `temperature` and `top_p` as deprecated [S31]. With an open model on your own server you can still set them.
:::

### Prefill and decode

A request has two phases, and they behave differently.

- **Prefill:** the model reads the whole input. It can work on all input tokens at the same time. The limit is mostly the raw compute of the GPU.
- **Decode:** the model writes the output, one token after the other. Each step needs all active weights from GPU memory. The limit is mostly how fast the memory can deliver them.

This gives two measures. **TTFT** (time to first token) is the wait before anything appears. It contains the network, the queue, the prefill and any thinking. **Time per output token** is the speed after that.

::: example
Our numbers are invented. TTFT is 0.6 seconds, and each further token takes 20 milliseconds. An answer with 400 tokens takes 0.6 + 399 × 0.02 = 8.58 seconds. Cut the answer to 100 tokens and it takes 2.58 seconds. Halve the input and you save only a part of the 0.6 seconds. So for speed, first look at the output length.
:::

Why is decode slow? A model with 70 billion parameters, stored with 8 bits each, is 70 GB. An NVIDIA H100 SXM reads its memory at 3.35 TB per second [S14]. Reading all the weights once takes about 21 milliseconds. So one single request gets at most about 48 tokens per second, before any special trick.

One such trick is **speculative decoding**. A small model guesses several tokens ahead. The large model checks them all in one step and keeps the correct ones.

### The KV cache

In each decode step, the new token looks at all earlier tokens. It needs their keys and values. Without a cache, the model would calculate them again for every new token. The **KV cache** keeps them in GPU memory. The causal mask makes this possible, because the old keys and values never change. The tests for this chapter check that our small example gives the same numbers with and without the cache.

The price is memory. For each token, the cache stores one key and one value, in every layer and for every key-value head.

```{.python include="code/ch05/kv_cache.py" region="kv"}
```

For Llama 3.1 70B with 80 layers, 8 key-value heads of size 128, and 16-bit numbers [S6]:

```{.text include="code/ch05/out_kv_cache.txt"}
```

So 32 users with 8,000 tokens each need 84 GB only for the cache. That is more than the weights in 8 bits. This is why long contexts and many users cost money, and why a server can run out of memory although the model fits.

The last line shows a design trick. The model has 64 query heads, but groups of them share only 8 key-value heads. This is **grouped-query attention** [S15]. Without it, the cache would be eight times larger.

**Prompt caching** at the vendors builds on the same idea. If many requests start with exactly the same tokens, the stored result can be used again. Only the identical beginning counts. One changed token near the top makes everything after it new. Chapter 10 shows the prices and the rules.

### Batching

Loading the weights for one request wastes the GPU. A server therefore handles many requests in one step. This is **batching**. All requests in the group share one read of the weights.

Simple batching has a problem. If one answer has 20 tokens and another has 2,000, the short one waits for the long one. **Continuous batching** decides again after every single token. Finished requests leave at once, and new ones take the free places. The Orca paper of 2022 introduced this idea as iteration-level scheduling. It reports about 37 times more throughput than an older system at the same latency, for a model with 175 billion parameters [S16].

The KV cache also grows and shrinks all the time. The vLLM server stores it in small blocks, like an operating system stores memory pages. The method is called **PagedAttention** [S17].

Larger batches give more tokens per second for all users together. But each user can get a slower stream.

### Quantisation

**Quantisation** stores the weights with fewer bits. For 70 billion weights:

| Bits per weight | Size of the weights | Typical effect |
|---|---|---|
| 16 | 140 GB | The normal starting point |
| 8 | 70 GB | Usually a very small quality loss |
| 4 | 35 GB | More risk. Test it on your task |

A quantised model needs less memory, and it is often faster, because each step reads fewer bytes. Always run your own evaluation again after quantisation. A small average loss can hide a large loss in one language or in one task.

### Reasoning models and effort

A reasoning model first writes thinking tokens and then the answer. This helps with math, code, planning and other tasks with many steps. The thinking tokens are billed as output tokens at Claude, OpenAI and Gemini [S13, S19, S25]. They also add waiting time before the first visible word.

You control this with an **effort** setting such as `low`, `medium` or `high` [S18, S19]. It is a signal, not an exact budget. Start with the default. Then compare a lower and a higher setting on your own test set. For simple extraction, low effort is often enough. For a hard analysis, high effort can be cheaper than a wrong result.

## Limits you must know

### A long context is not free

The **context window** is the maximum number of tokens that a model can handle in one request, usually input, thinking and output together. Current large models from Anthropic, OpenAI and Google offer about 1 million tokens [S4, S26, S32]. But "it fits" does not mean "it works well".

- **Attention work grows fast.** With 1,000 tokens there are about 500,000 pairs of tokens. With 10,000 tokens there are 50 million. Ten times the text means a hundred times the pairs. Real systems use many tricks, but long inputs still cost time and memory.
- **You pay for every token** in every call, or at least the cache price.
- **Quality can drop.** A 2023 paper, "Lost in the Middle", moved one fact to different places in the input. Models used it best at the start or the end, and worst in the middle [S20]. A 2025 report by Chroma tested 18 models. They became less reliable as the input grew. One similar but wrong text in the input already hurt the result [S21]. This is often called **context rot**. Note that Chroma sells a search database, and that both tests used older models.

So the skill is to send the right tokens, not many tokens. Chapter 6 and Chapter 7 show how.

### Hallucination

A **hallucination** is a statement that sounds right but is false or has no support. It is not a broken part. It follows from how models are made. A 2025 paper names two reasons [S22]. First, in training the model cannot always separate true from false statements, above all for rare facts. Second, most tests reward a guess more than an honest "I don't know".

You can calculate the second reason. A test gives 1 point for a right answer and 0 for a wrong or empty one. A guess with a 10% chance gives 0.1 points on average, so guessing always wins. Now a wrong answer costs 1 point. The same guess gives 0.1 − 0.9 = −0.8 points, and "I don't know" wins.

What you can do in a project:

- Give the model the source text, and ask for an answer only from it.
- Allow "not found in the documents" as a correct answer. Put such cases in your test set.
- Ask for the exact passage behind each claim, and check with code that it exists.
- In your own evaluation, punish a confident wrong answer more than a missing one.

These steps reduce the problem. They do not remove it. Never promise a customer zero hallucinations.

### Knowledge cutoff

The model knows only what was in its training data. The last date is the **knowledge cutoff**. For Claude Opus 5.6 and Sonnet 5.6 it is October 2026, for Haiku 5.5 June 2026 [S4]. The model does not know today's date or your customer's prices unless you tell it. Put them in the prompt, or give the model a tool to look them up.

### The same question, different answers

With normal sampling, different answers are expected. But small differences can appear even at temperature 0. In one experiment, researchers at Thinking Machines Lab sent the same prompt 1,000 times to an open model at temperature 0. They got 80 different answers. The first 102 tokens were always the same [S23].

Computers round decimal numbers, and the order of additions changes the last digits. On a shared server, your request runs in batches of changing size. The size changes the order of calculations. When two tokens have almost the same score, a tiny difference changes the pick. After that, the text goes a different way. The authors fixed it with special calculation code, but it was slower.

For your project this means: do not promise identical outputs. Fix the model version. Write tests that check facts and structure, not exact text. Store the output if you must show later what the system said.

### What models are bad at

| Weak point | Why | What to do |
|---|---|---|
| Exact arithmetic, sums over many rows | Numbers are cut into tokens. The model predicts, it does not calculate | Let it write SQL or call a calculator |
| Counting letters or items | It does not see letters | Use code |
| Knowing what it does not know | Trained to give an answer | Allow "I don't know" and check sources |
| Fresh or private facts | Knowledge cutoff | Retrieval or tools |
| Copying a long text without any change | Each token is a new prediction | Copy with code, by position |
| Separating instructions from data | Both are only tokens in one list | Security design, see Chapter 13 |

### Images, audio and documents

A **multimodal** model accepts more than text. An image is cut into small squares, and each square becomes a vector. From there the same transformer works on image and text together.

Images cost tokens. Current Claude models use squares of 28 × 28 pixels. An image of 1,000 × 1,000 pixels needs 36 × 36 = 1,296 tokens, and larger images are first made smaller [S24]. At 2 dollars per million input tokens, 1,000 such images cost 2.59 dollars. Other vendors count differently.

Anthropic's own guide warns about small, rotated or unclear images, about exact positions, and about counting many small objects [S24]. For scanned forms, test with the worst scans, not with the best ones.

## Twelve interview questions

Questions 1 to 3 are reported by candidates. The others are practice questions for this book. Reported questions on cost, speed and fine-tuning are in Chapter 10. Say the short answer first.

**1. Explain the architecture of a transformer, part by part.** (Reported for Databricks [S1])

Tokens become vectors from a table, with position information. Many layers follow, with the same structure but their own weights. Each layer has masked multi-head attention and a feed-forward network, both with residual connections and normalisation. The last vector is compared with an output table, and softmax gives the next-token probabilities.

Offer to write the formula: softmax(QKᵀ / √d) V. Q, K and V are the queries, keys and values of all tokens. The d is the size of one key in one head, 128 in Llama 3.1 70B. If they mean the paper of 2017, add the encoder, cross-attention and the sine and cosine positions.

**2. Explain LLM training strategies.** (Reported for Databricks [S1])

Every stage uses the same step: forward pass, loss, backpropagation, and an optimizer that moves the weights. Pre-training learns language and facts from next-token prediction. Instruction tuning teaches the form of good answers. Preference tuning uses pairs, with RLHF or DPO. Reinforcement learning uses tasks that a program can check. Then ask: "Do you also mean distributed training?" If yes, explain data, tensor and pipeline parallelism.

**3. What is KV caching?** (Reported for Mistral [S2])

In decode, each new token needs the keys and values of all earlier tokens. The server stores them instead of calculating them again. This works because of the causal mask. The price is memory. It grows with layers, key-value heads, head size, tokens and users. For Llama 3.1 70B with 16-bit numbers it is about 0.33 MB per token. Grouped-query attention already makes it eight times smaller there.

**4. Why divide by the square root of the key size in attention?**

A dot product adds d numbers, so its typical size grows with the square root of d. With large scores, softmax gives almost all weight to one token. The gradients then become very small, and learning is slow. The division keeps the scores in the same range for every head size.

**5. Why are output tokens slower than input tokens?**

The input is processed in parallel. The output is written one token at a time, and each step reads all active weights from memory. Most vendors also charge more for output.

**6. What is the difference between time to first token and time per output token?**

The first is the wait before anything appears. A long queue, a long input or much thinking makes it worse. The second is the writing speed after that. Total time is about the first plus the number of output tokens times the second. For a chat, users feel the first one. For a long report, the second one counts.

**7. Why do models hallucinate, and can you stop it?**

They predict likely text, and training often rewards a guess. I cannot stop it completely. I reduce it with sources, a permitted "I don't know", checks of quotes by code, and a test set that punishes confident errors.

**8. Does temperature 0 make the system deterministic?**

Not fully. Batch size and rounding on the server can still change a token. And several current models no longer accept the parameter. I test for correct facts, not for equal text.

**9. The model has a 1 million token window. Do we still need retrieval?**

Often yes. Long inputs cost money and time in every call, and quality can drop. Retrieval also gives access control and sources. For a small and stable set of documents, one cached long prompt can be simpler. I would test both.

**10. What is a mixture-of-experts model? What does it mean for hosting?**

Only a few experts work on each token. So compute follows the active parameters, but memory follows all parameters. gpt-oss-120b has 117 billion in total and 5.1 billion active [S8].

**11. What do you lose with a 4-bit model?**

You save about three quarters of the memory compared with 16 bits. The KV cache does not shrink with it. You can lose quality, and not equally on all tasks. I run the customer's evaluation set on both versions, for each language.

**12. Encoder or decoder: what is the difference?**

An encoder lets every token see the whole text. It is good for classification and for search embeddings. A decoder sees only earlier tokens, so it can write text. Chat models are normally decoders. The original transformer had both, and the decoder read the encoder output through cross-attention.

## Check yourself

1. A token gets a probability of 0.5 from the model, and it is the right one. What is the loss?
   *Minus the logarithm of 0.5, which is 0.69.*
2. In our example, why does "it" get a vector near to "server"?
   *The query of "it" fits best to the key of "server". So 80% of the new vector comes from the value of "server".*
3. A model has 40 layers, 8 key-value heads of size 128, and 16-bit numbers. How big is the KV cache for 10,000 tokens?
   *2 × 40 × 8 × 128 × 10,000 × 2 bytes is about 1.6 GB.*
4. TTFT is 1 second and each further token takes 10 milliseconds. How long does an answer of 301 tokens take?
   *1 + 300 × 0.01 = 4 seconds.*
5. A weight has the gradient −4 and the learning rate is 0.1. How does the weight change?
   *It grows by 0.4. We move against the gradient.*
6. Why must the start of the prompt stay identical for prompt caching?
   *The stored result for a token depends on all tokens before it.*
7. Which model size decides the GPU memory of an MoE model, total or active?
   *Total. All experts must be in memory.*

## Remember

- A language model predicts the next token, again and again.
- Attention moves information between tokens. Feed-forward networks work inside each token and hold most of the weights.
- Training: pre-training for knowledge, then tuning for behaviour, then reinforcement learning for tasks.
- Reading is parallel, writing is one token at a time. For speed, first cut the output.
- The KV cache saves work but costs memory for each token and each user.
- A long context costs money, time and sometimes quality.
- Hallucination can be reduced and measured, not removed.
- Do not promise identical outputs, and do not rely on temperature.

## Sources

S1. Databricks Forward Deployed Engineer interview questions, Glassdoor (candidate reports). https://www.glassdoor.ca/Interview/Databricks-Forward-Deployed-Engineer-Interview-Questions-EI_IE954734.0,10_KO11,36.htm (read 23 Dec 2026)

S2. Mistral AI, Applied AI interview in London, October 2025, Taro (candidate report). https://www.jointaro.com/interviews/companies/mistral-ai/experiences/applied-ai-london-england-october-1-2025-no-offer-neutral-f3af955e (read 23 Dec 2026)

S3. tiktoken, OpenAI on GitHub. Version 0.14.0 was used for the counts. https://github.com/openai/tiktoken (read 23 Dec 2026)

S4. Claude Sonnet 5.6 overview with model comparison, Anthropic. https://platform.claude.com/docs/en/models/sonnet-5-6/overview.md (read 23 Dec 2026)

S5. Attention Is All You Need, Vaswani and others, 2017. https://arxiv.org/pdf/1706.03762 (read 23 Dec 2026)

S6. Configuration file of Llama 3.1 70B Instruct (copy by Unsloth), Hugging Face. https://huggingface.co/unsloth/Meta-Llama-3.1-70B-Instruct/raw/main/config.json (read 23 Dec 2026)

S7. RoFormer: Enhanced Transformer with Rotary Position Embedding, Su and others, 2021. https://arxiv.org/abs/2104.09864 (read 23 Dec 2026)

S8. gpt-oss-120b model card, OpenAI on Hugging Face. https://huggingface.co/openai/gpt-oss-120b (read 23 Dec 2026)

S9. Direct Preference Optimization, Rafailov and others, 2023. https://arxiv.org/abs/2305.18290 (read 23 Dec 2026)

S10. Training language models to follow instructions with human feedback, Ouyang and others, 2022. https://arxiv.org/abs/2203.02155 (read 23 Dec 2026)

S11. DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning, 2025. https://arxiv.org/abs/2501.12948 (read 23 Dec 2026)

S12. Distilling the Knowledge in a Neural Network, Hinton and others, 2015. https://arxiv.org/abs/1503.02531 (read 23 Dec 2026)

S13. Claude Opus 5.6 migration guide, Anthropic. https://platform.claude.com/docs/en/models/opus-5-6/migration-guide.md (read 23 Dec 2026)

S14. NVIDIA H100 product page, NVIDIA. https://www.nvidia.com/en-us/data-center/h100/ (read 23 Dec 2026)

S15. GQA: Training Generalized Multi-Query Transformer Models, Ainslie and others, 2023. https://arxiv.org/abs/2305.13245 (read 23 Dec 2026)

S16. Orca: A Distributed Serving System for Transformer-Based Generative Models, OSDI 2022. https://www.usenix.org/conference/osdi22/presentation/yu (read 23 Dec 2026)

S17. Efficient Memory Management for Large Language Model Serving with PagedAttention, 2023. https://arxiv.org/abs/2309.06180 (read 23 Dec 2026)

S18. Effort, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/effort.md (read 23 Dec 2026)

S19. Reasoning guide, OpenAI. https://developers.openai.com/api/docs/guides/reasoning (read 23 Dec 2026)

S20. Lost in the Middle: How Language Models Use Long Contexts, Liu and others, 2023. https://arxiv.org/abs/2307.03172 (read 23 Dec 2026)

S21. Context Rot, technical report, Chroma, July 2025. https://www.trychroma.com/research/context-rot (read 23 Dec 2026)

S22. Why Language Models Hallucinate, Kalai and others, 2025. https://arxiv.org/abs/2509.04664 (read 23 Dec 2026)

S23. Defeating Nondeterminism in LLM Inference, Thinking Machines Lab, September 2025. https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/ (read 23 Dec 2026)

S24. Vision guide, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/vision.md (read 23 Dec 2026)

S25. Gemini API pricing, Google AI Studio. https://aistudio.google.com/docs/pricing (read 23 Dec 2026)

S26. Models, OpenAI. https://developers.openai.com/api/docs/models (read 23 Dec 2026)

S27. Transformer Language Models without Positional Encodings Still Learn Positional Information, Haviv and others, 2022. https://arxiv.org/abs/2203.16634 (read 23 Dec 2026)

S28. Root Mean Square Layer Normalization, Zhang and Sennrich, 2019. https://arxiv.org/abs/1910.07467 (read 23 Dec 2026)

S29. Decoupled Weight Decay Regularization, Loshchilov and Hutter, 2017. https://arxiv.org/abs/1711.05101 (read 23 Dec 2026)

S30. Mixed Precision Training, Micikevicius and others, 2017. https://arxiv.org/abs/1710.03740 (read 23 Dec 2026)

S31. Installed Python package google-genai, version 3.12.0, checked 23 Dec 2026.

S32. Introducing Gemini Helium, Google. https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/ (read 23 Dec 2026)
