# Decision log

Format: decision, other options, why, when I would change it.

1. **The step is decided by code, not by the model.**
   Other option: the model recommends freely.
   Why: the rules are clear numbers and dates. Code is exact and testable.
   Change it if: never for clear rules. New unclear rules go to the officer.

2. **One model call per document, not one big call.**
   Other option: all documents in one prompt.
   Why: two documents can disagree. Code can only see this if each document
   is read alone. It also costs more calls.
   Change it if: reading needs facts from two documents at once.

3. **The document must prove every value, and code reads the whole line.**
   Other option: ask the model how sure it is. Or accept its quote as it is.
   Why: a quote alone is not enough. The model can quote "Open fire: yes"
   and report "no", or cut "150-450" after 150. So code takes the whole line
   and asks: is it about this field, and does it hold exactly this value?
   Change it if: real layouts give too many doubts. Then use the position on
   the page, and measure again.

4. **A fixed path with one small agent loop.**
   Other option: one agent does everything.
   Why: reading and checking must always happen. Only the look-ups differ
   from case to case.
   Change it if: officers ask for open research over old cases.

5. **One chunk is one rule section. Search by words (BM25).**
   Other option: fixed chunks of 500 tokens, embeddings.
   Why: an officer quotes sections. A cut can lose an exception. 12 sections
   are too few for a vector database.
   Change it if: the search test stays below the goal. It has 9 of 12 now.

6. **No tool can send, approve or change anything.**
   Other option: a send tool with approval.
   Why: a letter from a city has legal effect. If the tool does not exist, no
   trick can call it.
   Change it if: the city wants it, and only behind a named officer.

7. **If no draft passes after 10 steps, code writes a plain draft.**
   Other option: show an error.
   Why: the officer must be able to work when the model is down.
   Change it if: officers find the plain draft useless.

8. **A second look for the number of visitors.**
   Other option: trust the quotes.
   Why: if the model leaves out a line, no quote is wrong. Four rules need
   this number. Only a bigger number gives an alarm.
   What happened: my first version read across line breaks. The evaluation
   fell from 13 to 5 right steps of 14. Four unit tests failed too, but only
   the evaluation showed how big the damage was. I fixed it and added a test.

9. **The log keeps the reason of the officer, but no document text.**
   Other option: hashes only.
   Why: rule S8 wants the reason in the file. A hash cannot be read.
   Change it if: the city's case system keeps the reason.
