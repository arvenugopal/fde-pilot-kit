# Retrieval (RAG)

After this chapter you can explain each part of a RAG system and build a small one from zero. You can defend your chunking with numbers and find the reason when answers are wrong. You can also calculate memory, cost and speed for millions of documents. RAG is among the most reported AI topics in our research files, so learn this chapter well.

::: {.added title="Start here"}
**In plain words:** This chapter explains RAG: first search your own documents, then let the model answer from what it found. Most company AI projects use it, and interviewers ask about it a lot.

**Time:** about 40 minutes to read and 30 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch07
python3 ch07_rag_demo.py
python3 -m pytest -q test_ch07_rag.py
```

**You should see:**

```text
new files: 8 | chunks: 35
customer -> returns_en.md, battery_en.md, returns_en.md
sales    -> dealer_en.md, dealer_en.md, dealer_en.md

Q: How long can I return a bicycle?
A: You can return it within 30 days of delivery. [1]
```

The full expected output is in `out_ch07_rag.txt`. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. One test is skipped (`s`): it needs scikit-learn, which is optional.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. For "No module named numpy", run `pip install -r handbook/requirements.txt` from the `fde-pilot-kit` folder.

**Go further:** read "Track 1: Production RAG service" and "AWS track: Bedrock and SageMaker" in this edition.
:::

## The idea

**RAG** means retrieval-augmented generation. First you search for text that helps with the question. Then you give this text to the model and ask for an answer from it. Think of an exam with an open book: the model does not need to remember the fact, but it needs the right page. The name comes from a research paper of 2020 [S1].

Companies like RAG for four reasons. The model can use private and fresh data. Each answer can show its source. You can respect who may read what. And an update is only a new file in the index, not a new training.

### When not to use it

RAG finds *passages*. It is the wrong tool for many questions that sound similar:

| The question | Better tool |
|---|---|
| "How many orders were late in May?" | SQL. A search cannot count (see Chapter 22) |
| "Where is order 4471 now?" | A call to the order system |
| "List every penalty in this contract" | Read all pages, map-reduce (see Chapter 6) |
| "Write in our brand style" | Prompt with examples |
| 40 pages that rarely change | Put all of it into the prompt |

::: say
"Before I say RAG, I want to see twenty real questions. If the answer is one passage in a document, RAG fits. If they want a sum, I need SQL. If they want a live status, I need an API."
:::

## The pipeline

There are two paths. The first one runs when documents change. The second one runs for each question.

```mermaid {caption="Path 1 prepares the documents. It runs again when a document changes."}
flowchart LR
  A["Ingest<br/>+ rights"] --> B["Parse<br/>+ clean"]
  B --> C["Chunk<br/>+ enrich"]
  C --> D["Embed"]
  D --> E["Index"]
```

```mermaid {caption="Path 2 answers one question. Rewriting the question is an optional extra step at the start."}
flowchart LR
  Q["Question<br/>+ user"] --> F
  F["Keyword and<br/>vector search in<br/>allowed chunks"]
  F --> U["Fuse,<br/>rerank"]
  U --> P["Build prompt,<br/>answer"]
  P --> C["Check<br/>sources"]
```

| Step | What it does | How it typically fails |
|---|---|---|
| Ingest | Copies files and their access rights | A folder is missing or old |
| Parse, clean | Turns PDF, Word, HTML into text | Tables become word soup |
| Chunk | Cuts the text into passages | A rule and its exception are separated |
| Enrich | Adds title, date, language, context | "The limit is 30 days", but for what? |
| Embed, index | Makes the text searchable | Old and new vectors get mixed |
| Search | Finds perhaps 100 candidates | Exact codes like E-21 are missed |
| Fuse, rerank | Puts the best 5 to 20 on top | The right one is on rank 30 |
| Answer | Writes from the sources | Adds a fact that no source has |
| Check | Verifies sources, or says "not found" | Nobody checks |

::: {.reported title="What is RAG? Explain each part"}
Candidates report this one for Mistral AI [S2] and Databricks [S3]. A Salesforce candidate lists RAG as a topic of the final interview [S4].
:::

::: strong
"RAG means: search first, then answer from what you found. There are two paths. Offline, I read the documents with their rights and turn them into clean text. Then I cut them into passages and store each passage in a vector index and a keyword index. Online, I take the question and search only in passages that this user may read. I join both result lists, rerank them, and give the best ones to the model with numbers. The model must cite the numbers or say that it did not find an answer. I measure both halves separately: did we find the right passage, and is the answer true to it? When something is wrong, I check the search half first, because the model cannot use a passage that it never saw."
:::

The rest of the chapter follows these steps with running code. The code works on eight invented documents of Velotal, a bicycle shop, in German and English.

## Read the documents

This step is boring, and it decides the quality. Look at 20 random files yourself before you write code. Compare the parsed text with the original page.

| Problem | What to do |
|---|---|
| PDF with two columns | Use a parser that understands the layout. Check the reading order |
| Table | Keep it as a table in Markdown or HTML. Repeat the header row if you must split it |
| Scan | OCR (text recognition). Store its quality score, and send bad pages to a person |
| Header and footer on each page | Remove lines that repeat on most pages |
| Same file in five folders | Find copies with a hash, keep one, and join the rights carefully |
| Old versions | Store version and "valid from". Search only the valid one |
| Pictures with facts | Let a model with image input describe them, or link to the page |

A **hash** is a short fingerprint of the content. Two equal files have the same hash.

A cheap check finds many errors: count words per page. A page with three words is probably a scan. Report every file that failed. A file that disappears silently becomes a wrong "I do not know" two months later.

## Chunking

A **chunk** is one passage in the index. The size is a trade-off. Small chunks are easy to match, but they lose context. Large chunks keep context, but they mix topics and fill the prompt.

| Strategy | Good for | Weak point |
|---|---|---|
| Fixed size, with overlap | Text without structure, first baseline | Cuts sentences and tables |
| By paragraph, up to a limit | Mails, articles | Short paragraphs lose their topic |
| By heading, with the title path | Policies, manuals, contracts | Needs clean headings |
| By record | FAQ, tickets, products | Only for lists of items |
| By meaning (a model finds the borders) | Long talks, transcripts | Slow, and costs money |
| Small to big | Long documents with details | More storage and logic |

**Overlap** repeats the last words of one chunk in the next one. So a sentence on the border is complete at least once. **Small to big** searches small chunks but gives the model the whole section around the hit.

Here are two of them in code. The first ignores the structure:

```{.python include="code/ch07/ch07_chunking.py" region="fixed"}
```

The second never crosses a heading, never cuts a table, and writes the title path on top. A chunk then starts with "Garantie > Akku". It knows only `#` and `##`. A comment line in a code block could look like a heading, so technical documents need a real Markdown parser.

```{.python include="code/ch07/ch07_chunking.py" region="sections"}
```

### A fair test

Many people compare chunk sizes with "the first 5 results". This is unfair. Five large chunks contain much more text than five small ones. Compare with the same number of *words in the prompt* instead.

We wrote 25 questions and marked the exact words that answer each one. A chunk is useful only if it contains all of these words.

```{.python include="code/ch07/ch07_compare.py" region="compare"}
```

```{.text include="code/ch07/out_ch07_compare.txt"}
```

How to read it. "Cut" counts questions whose answer is not complete in any chunk. The three percent columns show how often useful text was inside the first 150 words. `spell` is a stand-in for an embedding model, explained below. `hybrid` joins both. MRR is the mean reciprocal rank, also explained below.

What we learn:

- **Without overlap, 60-word chunks cut 3 of 25 answers in two.** Our test counts an answer only if one chunk holds all of it. A search can still save such an answer if it returns both halves. Here that worked for 2 of the 3. Overlap fixed all three, but we store 28% more words.
- **150-word chunks have a high MRR but find less inside the budget.** One chunk fills the whole budget. And with only 13 chunks, a good rank is easy. This is why MRR alone misleads here.
- **Cutting at headings won.** The documents have clean headings, and each section answers one topic.
- **The title path changed almost nothing in this test.** One question is worth 4 points, so small differences are noise.

Be honest about such a test. It is small, and one person wrote the documents, the questions and the evidence. The stand-in knows spelling only, so `hybrid` here says little about real hybrid search. The method is the lesson, not the numbers.

A larger public test points the same way. Chroma compared strategies in 2024. The best strategy had up to 9% more recall than others. **Recall** is the share of the right passages that the search found. A plain splitter with 200 tokens and no overlap was good on all measures. A setting of 800 tokens with 400 overlap was slightly below average in recall and worst in the other measures [S5]. Chroma sells a search database, so read it with this in mind. A simple rule: start with a few hundred tokens, then measure.

### Give each chunk its context

A chunk can say "Revenue grew by 3% over the previous quarter". Which company? Which year? Two cheap fixes are the title path and the document date. A stronger fix is **contextual retrieval** from Anthropic: a small model writes 50 to 100 tokens of context for each chunk before indexing. Anthropic measured how often a relevant chunk was missing from the first 20 results [S6]:

| Method | Missing | Change |
|---|---|---|
| Embeddings (their baseline) | 5.7% | |
| Context added before embedding | 3.7% | 35% fewer misses |
| Plus keyword search with context | 2.9% | 49% fewer |
| Plus reranking | 1.9% | 67% fewer |

These are averages over several data sets in Anthropic's own test, and Anthropic sells models that can write the context. The price is one model call per chunk, with the whole document in the prompt. A prompt cache makes this cheaper.

::: {.reported title="Defend your chunking (OpenAI and others)"}
How does chunking change the quality of retrieval? Why did you choose this strategy, and why not another one?

A candidate for OpenAI got this in the review of a take-home project [S7]. The follow-up was: what if the data is 100 times larger? Several prep guides list it too [S8, S9].
:::

::: strong
"I started from the documents and the questions, not from a number. These are policies with clean headings, and one section answers one question. So I cut at headings, keep tables whole, and put the title path in each chunk. The limit is 120 words here, and longer paragraphs stay whole. I compared it with fixed sizes on 25 questions with the same number of words in the prompt. Fixed cuts without overlap cut three answers in two, and the search brought both halves back for only two of them. The heading version cut none. I would change my mind if the documents had no headings, such as call transcripts. Then I would use a fixed size with overlap, or let the search find a small chunk and send the larger part around it."
:::

## Search by meaning

An **embedding** is a list of numbers that stands for the meaning of a text. A model makes it. Texts with similar meaning get similar lists. So "money back" can find "refund", although no word is the same. The list is called a **vector**, and its length is the number of **dimensions**. Search with such vectors is also called **dense retrieval**. Keyword search is **sparse retrieval**.

To compare two vectors we use **cosine similarity**. It measures the angle between them: 1 means the same direction, 0 means unrelated. A tiny example with two dimensions: for (3, 4) and (4, 3) the dot product is 3·4 + 4·3 = 24. Both vectors have length 5. So the cosine is 24 / 25 = 0.96. If all vectors have length 1, the dot product *is* the cosine. That is why you normalise them once and then only multiply.

Facts to know in December 2026 [S10, S11, S12]:

| Provider | Models | Dimensions |
|---|---|---|
| OpenAI | `text-embedding-3-small`, `-large` | 1,536 and 3,072, can be shortened |
| Google | `gemini-embedding-2` (also images, audio, video) | Size can be set (SDK field `output_dimensionality`) |
| Voyage AI | `voyage-4` family | 1,024, other sizes possible |

Anthropic has no embedding model and points to Voyage AI [S12]. Three rules save you trouble:

1. Use the same model for documents and questions. If you change the model, embed everything again.
2. If the API has an input type, set it: "document" for chunks, "query" for questions.
3. If you cut a vector shorter yourself, normalise it again [S10].

**Our stand-in.** We cannot call an embedding API in this book. So the code uses small letter groups, counts them and hashes them to a vector:

```{.python include="code/ch07/ch07_vectors.py" region="standin"}
```

It knows *spelling*, not meaning. "Bremsbelag" is close to "Bremsbeläge", but "money back" is far from "refund". It lets us test the code around it. In a project, replace the method `embed` with an API call and measure again.

### The top 10 of 10 million vectors

::: {.reported title="Top-k without a hosted service"}
Find the k most similar items among 10 million vectors, without a hosted vector service.

A prep guide lists this as a coding question, without a company [S8].
:::

**Start with the memory.** One number takes 4 bytes (float32). So 10 million vectors with 768 dimensions need 10,000,000 × 768 × 4 bytes = 30.7 GB. With 1,536 dimensions it is 61.4 GB. For 50 million vectors, multiply by five: 153.6 GB and 307.2 GB.

**Then give the simple and exact solution.** Read the vectors in blocks and keep the best k so far. `argpartition` finds the k best without sorting everything.

```{.python include="code/ch07/ch07_topk.py" region="topk"}
```

`vectors` can be a file on disk (`np.load(..., mmap_mode="r")`). Then you need RAM for one block, here about 0.6 GB. The time for one question grows with rows × dimensions. Without NumPy, `heapq.nlargest` picks the k best, but the multiplication is much slower. The test compares our function with a full sort:

```{.python include="code/ch07/test_ch07_search.py" region="test_topk"}
```

How fast is it? We measured one million vectors on a small machine:

```{.text include="code/ch07/out_ch07_topk.txt"}
```

So 10 million vectors would take about 2 seconds here (calculated, not measured). Two details surprise people. First, the multiplication costs almost everything, and the choice of the top 10 nearly nothing. The limit is how fast memory can be read. Second, 64 questions in one step cost only about 22 ms each. For a nightly job, this simple code may be all you need.

**Then make it faster.** There are three ideas, and real systems combine them. All three are forms of **ANN** search (approximate nearest neighbour): you accept that it sometimes misses one of the true best.

1. **Smaller numbers (quantisation).** One byte per number: 7.7 GB. One bit per number: 0.96 GB. **Product quantisation** (PQ) splits the vector into pieces and stores a short code for each piece, for example 96 bytes in total. You lose some accuracy. So you take 100 or 200 candidates and compare them again with the full vectors from disk.
2. **Look at fewer vectors (IVF).** Group the vectors first. For a question, search only the nearest groups.
3. **Walk through a graph (HNSW).** Each vector knows its near neighbours. The search jumps from neighbour to neighbour, first in big steps, then in small ones. The time grows only slowly, about with the logarithm of the number of vectors [S13].

IVF is short enough to write in an interview:

```{.python include="code/ch07/ch07_ivf.py" region="ivf"}
```

```{.text include="code/ch07/out_ch07_ivf.txt"}
```

**Recall@10** is the share of the true ten best that we found. With 8 of 256 groups we read 3.1% of the vectors. If the vectors form clear groups, we find 92.5% of the best ones. If they have no groups at all, we find only 28.6%. Your real data will probably be somewhere between these two, so measure it. This is the central trade-off of every ANN index: a little recall for a lot of speed.

How many groups? The pgvector page gives a starting point for large tables [S15]. Take the square root of the rows as groups. Then search the square root of the groups. For 10 million vectors, that is 3,162 groups and 56 searched, so 1.8% of the data. One warning for our code: it compares all vectors with all centres in one table. Here this table would need 126 GB. So train the centres on a sample, and assign the vectors in blocks.

| Index | Memory per vector (768 numbers) | 10M / 50M vectors | Use it when |
|---|---|---|---|
| Flat (exact) | 3,072 bytes | 30.7 / 154 GB | Small data, or a filter leaves few rows |
| IVF | 3,080 bytes | 30.8 / 154 GB | Large batches, simple rebuild |
| HNSW, 16 links | about 3,200 bytes | 32 / 160 GB | Fast online search, enough RAM |
| 1 byte per number | 768 bytes | 7.7 / 38.4 GB | First step to save memory |
| IVF + PQ, 96 bytes | 104 bytes | 1.0 / 5.2 GB | Very large data, with a second exact check |

The bytes follow the formulas in the documentation of Faiss, a well-known search library [S14]. Real systems need more: IDs, metadata, free space and a second copy.

::: {.say title="The interview version"}
"10 million times 768 times 4 bytes is about 31 gigabytes. That fits on one server, so I start with an exact scan in blocks. It is simple, it is correct, and it gives me the truth to measure against. If two seconds are too slow, I add an approximate index: HNSW if we have the RAM, or IVF with compressed vectors if not. Then I measure recall at 10 against the exact scan and choose the settings from that curve."
:::

::: {.mistake title="Filter and approximate index"}
Filter first and then search is a **pre-filter**. Search first and then filter is a **post-filter**. Some engines first take, for example, the nearest 40 vectors and then apply your filter. If only 10% of the rows match, about 4 results are left. The pgvector documentation gives exactly this example, and offers iterative scans as a fix [S15]. If the filter leaves few rows, an exact scan over them is often the best plan.
:::

## Search by words

Vectors are weak at exact strings: error codes, part numbers, names, paragraph numbers. Classic keyword search is strong there [S6]. **BM25** is the standard formula. It uses three ideas:

- **Rare words count more.** In 10,000 chunks, a word that is in 5 of them gets a weight of 7.5. A word that is in 5,000 of them gets 0.7. This weight is called **idf**.
- **Repetition helps less and less.** The tenth "battery" adds little. The parameter `k1` controls this.
- **Long texts get a penalty**, because they contain more words by chance. The parameter `b` controls this.

`k1` = 1.2 and `b` = 0.75 are the default values in Elasticsearch [S16]. The code uses an **inverted index**: for each word, a list of the texts that contain it. So a search touches only texts with at least one matching word.

```{.python include="code/ch07/ch07_bm25.py" region="bm25"}
```

We check it against the plain formula on 200 random cases:

```{.python include="code/ch07/test_ch07_search.py" region="slowbm25"}
```

### German text

German breaks simple keyword search in three ways. This matters for every customer in Germany.

- **Umlauts.** "Rückgabe", "RUECKGABE" and a "ü" that is stored as two characters must become the same word. The last kind often comes from PDFs and Mac file names.
- **Compounds.** "Akkugarantie" and "Akku-Garantie" do not match "Garantie für den Akku". Split at hyphens. Split long words if both parts are known.
- **Endings.** "Bremsbelag" and "Bremsbeläge" are different strings. A German stemmer cuts endings. Our code does not do this, but the letter groups help.

```{.python include="code/ch07/ch07_words.py" region="words"}
```

The index gets the whole word *and* these extra forms. So "Akku-Garantie" is found with "Garantie", and "E-21" with "E21":

```{.python include="code/ch07/test_ch07_search.py" region="test_forms"}
```

The last line shows a known gap. "E 21" with a space is two words. In a project, bring all codes into one form before you index and before you search. A second gap: "3,5" also gets the form "35", because thousands and decimals look the same to this code. Check numbers in your own data.

The extra forms changed four questions in our test. "Wie lange gilt die Akkugarantie?" went from rank 3 to rank 1. "Transportschaden" and "E-34" went from rank 2 to 1. But "Was kostet der Servicevertrag Plus?" fell from rank 1 to 2, because "Service" and "Vertrag" now match other pages too. So test it, and do not just switch it on. Elasticsearch has a ready filter for this with a word list and hyphenation rules [S17].

**Two languages.** Keyword search cannot match an English question to a German page. In our test, BM25 missed both such questions. Fix this with an embedding model that was trained on many languages, or translate the question and search twice. Put questions in all languages into the test set, and measure each language alone.

## Join and rerank

### Reciprocal rank fusion

**Hybrid search** runs both searches. But a BM25 score of 14.2 and a cosine of 0.71 are not comparable. **Reciprocal rank fusion** (RRF) uses only the ranks. Each list gives a result 1 / (60 + rank) points, and you add the points.

```{.python include="code/ch07/ch07_fusion.py" region="rrf"}
```

```{.python include="code/ch07/test_ch07_search.py" region="test_rrf"}
```

"b" is only second in both lists, but it wins, because both methods agree. The number 60 comes from the paper of 2009. The authors tested other values and found that the exact choice was not critical [S18]. Databricks uses the same formula with 60 in its hybrid search [S19].

### Reranking

The first search must be fast, so it is rough. It compares the question with vectors that were made without knowing the question. An embedding model is a **bi-encoder**: it encodes question and chunk alone. A **reranker** is usually a **cross-encoder**: a model that reads the question and one chunk *together* and gives a score. This is slower but more exact. The usual pattern: get 100 to 150 candidates, rerank them, keep the best 5 to 20. In Anthropic's test, 150 candidates became 20 [S6].

Do the numbers first. 100 candidates with 400 tokens are 40,000 tokens for each question. That costs money and time, often more than the search itself. Reranking helps only if the right chunk is already among the candidates. So measure recall@100 before you buy a reranker.

### Rewrite the question

People do not write good search queries. Four common fixes:

- **Chat history.** "And for helmets?" needs the earlier turn. A small model writes a full question: "Can I return a helmet?"
- **Two questions in one.** Split them and search twice.
- **Short questions.** Let a model write two or three variants, search with all, and join with RRF.
- **HyDE** (hypothetical document embeddings). A model writes a guessed answer, and you search with the embedding of this guess. The guess can contain false details, because it is used only for the search [S28].

Each fix adds a model call before the search, so it costs time. Keep the original question in the search too. A rewrite can change the meaning.

## Rights, freshness and deletion

**Rights.** Filter by the user's rights inside the search, before ranking. Never ask the model to keep a secret. Chapter 13 has the code, the SQL and the traps with caches. Check each product: Databricks writes that its AI Search does not support permissions on row level [S19].

**Freshness.** Ask the customer: how old may an answer be? Then use a **sync** that compares the source with the index. Four cases must work: new, changed, deleted and failed. In our small system, a content hash finds the changes. Large systems use events from the source plus a nightly comparison (see Chapter 11).

**Deletion.** When a document changes or goes, delete all its chunks by document ID before you add new ones. If the new version has fewer chunks, old ones stay and answer with old text. Our small system is safe, because it builds the whole index again. A deletion must also reach caches and logs (see Chapter 13).

**Failure.** If a new version cannot be read, our code drops the page and reports it. Some customers prefer to keep the last good version and get an alarm. Ask.

**A new embedding model** means a new index. Build it next to the old one, test it, switch, and keep the old one for a week. Never mix vectors of two models in one index.

## Build a small RAG over a folder

::: {.reported title="A small RAG over a folder"}
Build a small RAG pipeline over given documents and defend your chunking.

A prep guide lists it as a coding question, without a company [S8].
:::

Plan for 45 to 60 minutes. Ask four questions first. What do the documents look like? Who asks what? May everyone see everything? What should happen when there is no answer? Then build the thinnest version that works from start to end, and improve only what you can measure.

**Part 1: read the folder.** Each file has a small header with title and groups. `sync` can run again and again.

```{.python include="code/ch07/ch07_mini_rag.py" region="ingest"}
```

**Part 2: search.** The rights become a set of allowed rows. Both searches get this set, so a secret chunk never enters a ranking.

```{.python include="code/ch07/ch07_mini_rag.py" region="search"}
```

**Part 3: answer.** Each source gets a number. `NOT FOUND` is a fixed text, so code can recognise it. If the search finds nothing, we do not call the model at all.

```{.python include="code/ch07/ch07_mini_rag.py" region="answer"}
```

**Part 4: check.** This is cheap code, and it finds many errors:

```{.python include="code/ch07/ch07_mini_rag.py" region="check"}
```

```{.python include="code/ch07/test_ch07_rag.py" region="test_check"}
```

The last test is honest about the limit. "30 years" passes, because the code only looks at the number. A splitter like this also breaks at "am 5. Mai". It knows only the form [2], not [1, 2]. And it does not know that 1.500 and 1,500 can be the same number. So treat its result as a warning, not as proof.

The two tests that an interviewer wants to see are about change and about rights:

```{.python include="code/ch07/test_ch07_rag.py" region="test_sync"}
```

A run with a fake model, which gives prepared answers:

```{.text include="code/ch07/out_ch07_rag.txt"}
```

Look at the last answer. The check found the invented sentence without a source. But the first sentence cites a page about the warranty, which says nothing about helmets. Code cannot see this. For this you need a judge, which comes next.

**Say what is missing.** Real embeddings, a reranker, PDF parsing, a stored index, a chat history. Then say which one you would add first, and why.

## Evaluation

Measure the search and the answer separately. If you only measure the final answer, you do not know what to fix.

### The search

Build a list of questions with the passages that answer them. Fifty is a good start. Take them from real tickets and search logs, not from your own head. If you must create them with a model, let a person check them. Questions made from a chunk reuse its words, so they are too easy.

| Metric | Question it answers | Use it for |
|---|---|---|
| Recall@k | Which share of the good chunks is in the first k? With one good chunk per question it is also called hit rate | The main number. The model cannot use what is missing |
| Precision@k | Which share of the first k is good? | Cost and distraction |
| MRR | How early is the first good chunk? | One answer is enough |
| nDCG@k | Are the best chunks on top, with grades? | Comparing rankings and rerankers |

```{.python include="code/ch07/ch07_metrics.py" region="metrics"}
```

A worked example. The good chunks are c1 (grade 2), c2 and c3 (grade 1). Chunk c3 was not found.

```{.text include="code/ch07/out_ch07_metrics.txt"}
```

Check two numbers by hand. Two of three good chunks are in the first five, so recall@5 is 0.67. The first good one is on rank 2, so the reciprocal rank is 1/2. **MRR** is the mean of this value over all questions. For nDCG, each grade is divided by the logarithm (base 2) of rank + 1. Then the sum is divided by the best possible sum. Some tools use "2 to the power of the grade, minus 1" instead of the grade. That gives 0.56 here and not 0.54, so ask which form a number comes from.

After reranking, recall@5 is the same, but the order is better. A reranker cannot bring back c3. Our nDCG gives the same values as scikit-learn in 200 random tests.

### The answer

Ask four questions about each answer:

1. **Is it correct?** Compare it with a reference answer.
2. **Is it faithful?** Is each claim backed by the sources that were in the prompt? This is called **faithfulness** or **groundedness**. As a number, it is the share of backed claims.
3. **Does it refuse when it should?** Put questions without an answer into the test set.
4. **Does it refuse too often?** A system that always says "I do not know" never lies, and it is useless.

A person or a judge model marks the claims. Task 4 in Chapter 6 is such a judge, and Chapter 9 shows how to check a judge against people. Then the numbers are simple:

```{.python include="code/ch07/ch07_answer_eval.py" region="summary"}
```

```{.text include="code/ch07/out_ch07_answers.txt"}
```

The 15 answers here are invented. Look at the case "faithful, but wrong". The answer repeats the source correctly, but the source is an old policy. So you need both numbers. Faithful and correct are not the same thing.

## Stop the system from making things up

::: {.reported title="Hallucination in RAG"}
How do you stop a RAG system from making things up? Which guardrails do you add, and how do you test them?

A list of FDE questions has this one, without a company [S20].
:::

Be honest at the start: you can make it rare, visible and less harmful. You cannot promise zero. Work in layers:

| Layer | What you do |
|---|---|
| Find the right text | Better search. A missing passage is the best reason to invent one |
| Allow "not found" | A fixed answer in the prompt, with an example |
| Force sources | A number after each sentence, or the quote before the answer |
| Check in code | Source exists, numbers and quotes stand in the source |
| Check with a judge | A second model marks claims without support. Block or warn |
| Limit the harm | Show links. For contracts, health or money, a person decides |

Some APIs help. Claude has a citations feature that returns the exact passage for each claim. It cannot be combined with structured output in one request [S21].

**How to test it.** Take 100 questions with known passages, and 50 that your documents cannot answer. Good ones are close to real topics: "Can I return a *used* helmet from another shop?" Then test the model alone. Give it the *right* passage by hand, and count invented claims. Next give it a *wrong* passage and count how often it says "not found". Last, run the full system. The difference shows which half is guilty. Repeat this for each change, and check a sample of live answers every week.

::: strong
"I treat it as a chain. First I make sure that the right passage is in the prompt, because a model often guesses when it is missing. Then the model must cite each sentence or say 'not found'. Code checks that the sources exist and that numbers match. A judge model checks a sample. My test set has questions without an answer, so I can measure how often it invents one. And I tell the customer the number, for example 2 of 100, and we decide together where a person must look."
:::

## Answers are wrong for 10% of questions

::: {.practice title="Find the reason"}
The customer says: "Your assistant gives wrong answers for 10% of our questions. Fix it." You have logs. What do you do in the first two days?
:::

**1. Check the number.** Who measured it, on which questions? If 20 of 200 answers were wrong, the true rate is probably between 7% and 15%. Read the 20 cases yourself. Sometimes the "right" answer in the test is wrong or old.

**2. Follow the evidence.** For each wrong case, write down the exact words that answer the question. Then look for these words at each step. The first step where they are missing is the reason.

```{.python include="code/ch07/ch07_diagnose.py" region="diagnose"}
```

This works only if you log the search results and the final prompt for each question. If you do not have these logs, add them on day one.

**3. Count and fix the largest group first.** An invented result for the 20 cases:

| Step that lost it | Cases | Fix |
|---|---|---|
| 1 Not in the documents | 3 | Add the page, or answer "not found" |
| 2 Lost in parsing | 5 | All five are tables in two PDF files |
| 3 Cut or not indexed | 1 | Cut at headings |
| 4 Not found by search | 7 | Six contain part numbers: add keyword search |
| 5 Lost in ranking | 2 | More candidates, reranker |
| 6 Model had the text | 2 | Prompt: two versions of a policy, show dates |

Two small changes, a table parser and keyword search, can fix up to 11 of 20 cases. A larger model would help with 2 at most.

**4. Prove it.** Run all 200 questions again, not only the 20. A fix can break other answers. Then tell the customer three things: the reason, the change and the new number.

::: say
"I don't change the prompt or the model yet. First I want to know where the right text gets lost. I take the wrong cases and follow the evidence through parsing, chunks, search, ranking and prompt. That gives me a table with counts. Then I fix the largest group and run the full test again."
:::

### Symptoms and causes

| Symptom | Likely cause | First check or fix |
|---|---|---|
| Error codes and part numbers fail | Only vector search | Add keyword search |
| Right document, wrong year | Old versions in the index | Filter by "valid from", show the date |
| Answers about tables are wrong | Table lost its header or order | Look at the parsed text |
| Good answer for admins, "not found" for others | Filter after the search | Filter inside the search |
| German questions are worse | Language, umlauts, compounds | Measure per language |
| Worse after an update | Mixed vectors, or a failed sync | Compare counts of source and index |
| Follow-up questions fail | History is not in the search query | Rewrite the question |
| Right text in the prompt, wrong answer | Too many chunks, or two that disagree | Fewer chunks, best first, dates |
| "Not found", but the page exists | The file failed at parsing | Read the sync report |

### Find the bugs in this pipeline

::: {.reported title="Review a RAG pipeline (Mistral AI)"}
Find bugs and weak architecture in an existing RAG pipeline.

A candidate for Applied AI Engineer in Paris reports this task [S2]. The code below is ours. Take ten minutes before you read on.
:::

```{.python include="code/ch07/ch07_buggy_rag.py" region="buggy"}
```

| Bug | What happens |
|---|---|
| `except: pass` | Broken files disappear, and nobody knows |
| `len(words) - size` in the range | The last part is lost. Files up to 100 words vanish completely |
| `embed_v1` and `embed_v2` | Vectors of two models cannot be compared |
| `argsort(scores)[:5]` | Sorts upward, so it takes the five *worst* chunks |
| `may_read` after the top 5 | The user gets fewer or zero results |
| `build` for each question | Every question embeds all files again: slow and expensive |
| "Always give a helpful answer" | Forces the model to guess |
| No sources, no "not found" | Nobody can check the answer |

There are more: `glob("*")` also takes folders and binary files, and nobody makes the vectors the same length. Our tests confirm the lost text and the wrong five. In the review, start with the bugs that give wrong or secret data. Then talk about the architecture: separate the indexing from the question path, store the index, add logs and a test set.

## Cost, speed and scale

### One request

Say the prompt has 600 tokens of rules, 10 chunks with 400 tokens, and a question with 100. That is 4,700 input tokens. The answer with thinking has 500. We use 2 dollars per million input tokens and 10 for output. Claude Sonnet 5.6 and GPT-6.2 Sol both had these prices in December 2026 [S22, S23].

- Input: 4,700 × 2 / 1,000,000 = 0.0094 dollars
- Output: 500 × 10 / 1,000,000 = 0.0050 dollars
- Together 0.0144 dollars, or 14.40 dollars for 1,000 questions

The embedding of the question costs almost nothing. The chunks are the largest part. So five good chunks instead of ten save real money.

**Time.** An example, not a measurement: rights 20 ms, embedding 30 ms, search 40 ms, rerank 150 ms, first word of the model 600 ms. The user sees the first word after 840 ms, but the sources could appear after 240 ms. Show them first, and stream the answer.

### All in the prompt, or RAG?

Current large models read about one million tokens. Anthropic says that below about 200,000 tokens, or 500 pages, you can often skip RAG and send everything [S6]. That is 400 tokens per page. Dense pages have more tokens, so count your own. Compare the cost for 200,000 tokens with the same prices and output:

| Way | Cost for 1,000 questions |
|---|---|
| Everything in each prompt, no cache | about 405 dollars |
| Everything, read from the prompt cache | about 25 dollars, plus 0.50 each time the cache is written again |
| RAG with 10 chunks | about 14 dollars |

By default, the cache of these two models lives 5 minutes at Anthropic and at least 30 minutes at OpenAI (see Chapter 10). So for small, stable text and many questions in a short time, the full prompt with a cache is a serious option. It has no search that can fail. RAG wins if the text is larger, changes often, or has different rights per user. It also wins when you must point to one exact passage. Always measure quality too. A long prompt can hide a fact (see Chapter 6).

### From 1,000 to 50 million documents

Documents are not vectors. With 5 chunks per document and 768 dimensions:

| Documents | Vectors | Full size | A sensible design |
|---|---|---|---|
| 1,000 | 5,000 | 15 MB | Exact scan in memory |
| 100,000 | 500,000 | 1.5 GB | Postgres with pgvector and full-text search |
| 5 million | 25 million | 77 GB | Vector engine, HNSW, 1 byte per number |
| 50 million | 250 million | 768 GB | Several machines, compressed vectors, second exact check |

At 50 million documents, other things become harder than the search. With 400 tokens per chunk you embed 100 billion tokens. At 0.02 to 0.13 dollars per million tokens [S24], this costs 2,000 to 13,000 dollars, and again for each new model. Parsing, rights, deletions and test data take most of the work. Ask if the question itself limits the search, for example to one customer or one year. Chapter 24 solves such a case.

## Other forms of retrieval

- **Agentic retrieval.** The model gets search as a tool and decides when to search again, with other words or filters. This is good for questions with several steps. It costs more calls and time, so set a limit (see Chapter 8).
- **SQL as retrieval.** For numbers, let the model write a query on a safe, read-only view with few tables. Check the query before you run it (see Chapter 22). Many good systems have a router: documents, SQL, or a live API.
- **GraphRAG.** A model first reads all documents, pulls out people, products and relations, and builds a graph with summaries for groups. The paper shows better answers than plain RAG for questions about the whole collection, such as "What are the main themes?" [S25]. The index costs many model calls, and updates are harder.

## Interview questions and answers

**1. "How do you improve retrieval?"** (The topic is reported, the wording is ours. An OpenAI candidate lists retrieval methods and reranking [S7]. A Mistral AI candidate reports deep questions on retrieval and embeddings [S26].)

In this order, and I stop when the number is good enough. Build 50 test questions. Repair parsing. Cut at natural borders and add titles. Add keyword search and join with RRF. Add filters such as product or date. Then a reranker on 100 candidates. Then question rewriting. I change one thing at a time and look at recall@20.

**2. "How do you check that retrieval returns the right context?"** (A prep site lists it as a sample question for OpenAI [S27].)

I mark the passages that answer each test question. Then I measure recall@k for the candidates and for the final prompt. The gap between the two shows what ranking loses. In production I have no marks, so I watch signals. Examples are the share of "not found", answers without a source, and user clicks. I also read 20 random cases per week.

**3. "What would you change if the data was 100 times larger?"** (Reported for OpenAI, as a follow-up on a take-home [S7].)

First I calculate: my 35 chunks become 3,500, and that changes nothing. If we start at 100,000 documents, we get 10 million documents and about 50 million vectors. That is 154 GB. An exact scan takes seconds, which is too slow for a live user. So I need an ANN index with compressed vectors. I would rebuild only changed files and load them from a queue. I also need filters, because more documents mean more similar but wrong hits. And I would measure recall again, because it can fall when the collection grows.

**4. "Make a RAG search that takes 1.5 seconds answer in under 100 ms."** (Listed in a prep guide, no company [S8].)

I ask what must be there after 100 ms. A new text from a large model is not realistic. Search results are. So I measure each step first. Then I show the result list at once and stream the answer below. I use a local embedding model, an index in memory, and no reranker or only a small local one on the fast path. For the frequent questions I store checked answers, with the user's rights in the cache key.

**5. "Explain to a boss without technical knowledge why RAG cannot be 100% right."** (Listed in a prep guide [S8].)

"Think of a very fast new colleague with access to your archive. Sometimes the page is missing or two pages disagree. Sometimes she takes the wrong page or reads too quickly. We can make this rare and we can show you the page behind each answer. In our test, 94 of 100 answers were right, 4 said 'I don't know', and 2 were wrong. For payments and contracts, a person still checks." (The numbers are an example.)

**6. "Prompting, RAG or fine-tuning?"** (Reported for OpenAI [S7] and in several prep guides. Mistral AI asked "RAG or fine-tuning" for a long document [S2].)

Prompting comes first, always. RAG is for facts that are private, change often or need a source. Fine-tuning is for behaviour: a fixed style, a special format, or a small model that must do one task cheaply. Fine-tuning is a bad way to store facts, because I cannot update or cite them. Chapter 10 has the current state at the vendors. One Mistral candidate met an interviewer who preferred fine-tuning for the use case [S2]. So give your criteria, and ask for the reason if someone disagrees.

## Check yourself

1. Name three questions where RAG is the wrong tool.
2. Why is "recall in the first 5 chunks" unfair when you compare chunk sizes?
3. How much memory do 10 million vectors with 1,024 float32 numbers need?
4. A reranker does not improve recall@5 at all. Your recall@100 is 60%. What do you fix?
5. An answer is 100% faithful and still wrong. How?
6. The embedding model has a new version. What must you do?

::: answer
1. A sum or count, a live status, and "list everything" over a whole document.
2. Large chunks bring more text. Compare with the same number of words or tokens in the prompt.
3. 10,000,000 × 1,024 × 4 bytes = 41 GB, without links, IDs and copies.
4. The first search. In 40% of the cases the right chunk never reaches the reranker.
5. The source is old or wrong, or it answers another question.
6. Embed all chunks again into a new index, test it, then switch. Never mix.
:::

## Remember

- RAG is search plus answer. Measure the two halves separately.
- Read the parsed text of 20 files before you tune anything.
- Defend chunking with documents, questions and a test at the same prompt size.
- Exact scan first. It gives the truth for measuring HNSW, IVF or compressed vectors.
- Memory of vectors = rows × dimensions × 4 bytes. Know it for 10 and 50 million.
- Use keywords and vectors together, and join them with RRF.
- Filter by rights inside the search. Handle new, changed, deleted and failed files.
- For wrong answers, follow the evidence. The first step that lost it is the reason.

## Sources

S1. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, Lewis and others, 2020. https://arxiv.org/abs/2005.11401 (read 23 Dec 2026)
S2. Mistral Applied AI Engineer interview reports, Taro. https://www.jointaro.com/interviews/companies/mistral-ai/experiences/role/applied-ai-engineer/ (read for the research files of this book, Dec 2026)
S3. Databricks Forward Deployed Engineer interview questions, Glassdoor. https://www.glassdoor.ca/Interview/Databricks-Forward-Deployed-Engineer-Interview-Questions-EI_IE954734.0,10_KO11,36.htm (read for the research files of this book, Dec 2026)
S4. Salesforce interview page with collected candidate reports, fdeprep. https://fdeprep.dev/companies/salesforce (read for the research files of this book, Dec 2026)
S5. Evaluating Chunking Strategies for Retrieval, Smith and Troynikov, Chroma, July 2024. https://www.trychroma.com/research/evaluating-chunking (read 23 Dec 2026)
S6. Contextual Retrieval, Anthropic. https://www.anthropic.com/engineering/contextual-retrieval (read 23 Dec 2026)
S7. OpenAI Forward Deployed Engineer interview process, a candidate's blog, March 2026. https://gaijineer.co/openai-forward-deployed-engineer-interview-process (read 23 Dec 2026)
S8. Forward Deployed Engineer interview: the definitive 2026 guide, Aced. https://www.aced.io/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde (read for the research files of this book, Dec 2026)
S9. OpenAI Forward Deployed Engineer interview, IGotAnOffer. https://igotanoffer.com/en/advice/openai-forward-deployed-engineer-interview (read for the research files of this book, Dec 2026)
S10. Embeddings, OpenAI API docs. https://developers.openai.com/api/docs/guides/embeddings (read 23 Dec 2026)
S11. Gemini API pricing, Google AI Studio. https://aistudio.google.com/docs/pricing (read 23 Dec 2026)
S12. Embeddings, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/embeddings (read 23 Dec 2026)
S13. Efficient and robust approximate nearest neighbor search using HNSW graphs, Malkov and Yashunin, 2016. https://arxiv.org/abs/1603.09320 (read 23 Dec 2026)
S14. Faiss indexes, Faiss wiki, Meta. https://github.com/facebookresearch/faiss/wiki/Faiss-indexes (read 23 Dec 2026, stored copy from 30 Oct 2026)
S15. pgvector, project page. https://github.com/pgvector/pgvector (read 23 Dec 2026, stored copy from 27 Oct 2026)
S16. Similarity settings, Elasticsearch reference. https://www.elastic.co/docs/reference/elasticsearch/index-settings/similarity (read 23 Dec 2026)
S17. Hyphenation decompounder token filter, Elasticsearch reference. https://www.elastic.co/guide/en/elasticsearch/reference/current/analysis-hyp-decomp-tokenfilter.html (read 23 Dec 2026)
S18. Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods, Cormack, Clarke and Büttcher, 2009. https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf (read 23 Dec 2026)
S19. AI Search (before: Vector Search), Databricks docs. https://docs.databricks.com/aws/en/vector-search/vector-search (read 23 Dec 2026)
S20. Forward Deployed Engineer interview questions, A10X. https://a10x.dev/blog/forward-deployed-engineer-interview-questions (read for the research files of this book, Dec 2026)
S21. Citations, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/citations (read 23 Dec 2026)
S22. Claude Sonnet 5.6 overview, Claude docs, Anthropic. https://platform.claude.com/docs/en/models/sonnet-5-6/overview.md (read 23 Dec 2026)
S23. Pricing, OpenAI API docs. https://developers.openai.com/api/docs/pricing (read 23 Dec 2026)
S24. Model page of text-embedding-3-large, OpenAI API docs. https://developers.openai.com/api/docs/models/text-embedding-3-large (read 23 Dec 2026)
S25. From Local to Global: A Graph RAG Approach to Query-Focused Summarization, Edge and others, 2024. https://arxiv.org/abs/2404.16130 (read 23 Dec 2026)
S26. Mistral Applied AI interview report, London, October 2025, Taro. https://www.jointaro.com/interviews/companies/mistral-ai/experiences/applied-ai-london-england-october-1-2025-no-offer-neutral-f3af955e (read for the research files of this book, Dec 2026)
S27. OpenAI interview questions, The Forward Deployed. https://www.theforwarddeployed.io/interviews/openai (read for the research files of this book, Dec 2026)
S28. Precise Zero-Shot Dense Retrieval without Relevance Labels (HyDE), Gao and others, 2022. https://arxiv.org/abs/2212.10496 (read 23 Dec 2026)
