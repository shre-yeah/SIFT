# JOURNAL.md

## the diary of a girl who just wanted semantic search to work

okay so. day one energy was literally "uh, what am i even doing, semantic search right?" and yes bestie, semantic search right, and also that was the LAST thing that was simple for a while.

**the chunking spiral.** asked if 1000 chars was fine, got told "kinda, but also your chunker is blind-slicing text like a guillotine and gluing chunks together with zero overlap." cool cool cool. learned that a rule getting sliced in half across a chunk boundary means NEITHER half can answer the question. rebuilt it with `RecursiveCharacterTextSplitter`. immediately typo'd `extract_text` (forgot the `()`, passed the method itself like an idiot) and also had my accumulator variable straight up overwriting itself every loop instead of collecting anything. two bugs, one function, humbling.

**the "why is len(documents) 0" incident.** switched to `PyPDFDirectoryLoader`, pointed it at `"/docs"` with a leading slash, which — plot twist — means "the docs folder living at the root of my entire filesystem," which does not exist. it just quietly found nothing and told me nothing. found out the hard way that a stray `/` will make your loader hunt around in a parallel universe.

**"why is it reading 17 docs, i only have 6 pdfs."** turns out langchain's "Document" = one per PAGE, not per file. i had SIX pdfs and SEVENTEEN pages. not a bug. just me not knowing my own vocabulary yet.

**the metadata fiasco, a saga in three parts.** part one: wrote `page = i` inside a loop, which clobbered my own variable so it only ever held the LAST page number, so every citation was quietly pointing at page 112 regardless of where the actual answer was. part two: even after fixing that, my printouts kept showing perfectly reasonable-looking page numbers that were actually leftover garbage from THREE ingestion attempts ago, because chroma's `add()` just silently skips IDs that already exist instead of updating them. i was staring at zombie data thinking my code worked. switched to `upsert()` and deleted the haunted `chroma_db` folder. never doing regular `add()` again.

**the document-sourcing arc.** tried to find real PDFs, discovered every real HR handbook is a kitchen-sink document covering leave AND salary AND everything else at once (turns out that's just... normal, and actually good for testing retrieval). then discovered i was collecting real handbooks from completely unrelated companies, which would've made my "one company's internal docs" story fall apart. eventually just said "i give" and had gemini generate a fake company (hi novatech industries) with six documents, including a 2023 vs 2025 leave policy that ACTUALLY conflict with each other on purpose. genuinely one of my better decisions, ended up being perfect free conflict-detection data.

**the fabricated citation plot twist.** got my first real cited answer back from openai and felt like a genius for about four minutes, until i noticed the "chunk_id" it cited was just the number 1-5 from the numbered prompt, not an actual real chunk id. the model was making up an id because i never showed it the real one. taught it the real `chunk_id` in the prompt and suddenly citations were Real and Verifiable, which is the entire point of this project, so. good catch, past me.

**the abstain threshold main character moment.** learned chroma gives you DISTANCE not similarity, meaning smaller = better, which is the opposite of every intuition i have. also almost used the `.env.example`'s default threshold of 0.35 which would have made the system abstain on literally every single question forever, because that number assumed a completely different scoring scale. measured real distances instead (answerable questions clustered ~0.8, a nonsense question scored 1.6+) and picked 1.3 like an actual scientist.

**the "catching exceptions just to crash anyway" era.** wrote a whole try/except block that dutifully caught every openai error and then just... re-raised all of them. so it caught the bad-api-key error just to still crash. fixed it so everything returns a calm, honest "something's wrong" answer instead of a stack trace, then PROVED it by faking a garbage api key and watching it not explode. very satisfying.

**the `quit` that wouldn't quit.** wrote `if text.strip == "quit"` — no parentheses, so it was comparing a whole method object to a string, which is never true, so typing "quit" just... asked the AI what "quit" meant, forever, until stdin ran out and the whole thing crashed with an EOFError. beautiful example of a bug that doesn't error, it just quietly does nothing until something ELSE breaks because of it.

**the health check named `/we up gng?`.** iconic. also a 404 for literally everyone except someone who percent-encodes a question mark into their url, which is nobody. renamed to `/we-up` and kept the vibe, lost the bug.

**the api.py hang of mystery.** built `pipeline.py`, except `pipeline.py` was secretly just `main.py`'s entire terminal input loop copy-pasted, complete with `while True: input(...)`. importing it into the api meant the ENTIRE fastapi app would just sit there silently waiting for someone to type something into a terminal that doesn't exist, before the server could even start. found this by running it myself and watching it hang, which was extremely funny in retrospect and not funny at all in the moment.

**the empty citations heartbreak.** got a great, confident, correct-sounding answer back with an empty citations list, which defeats the entire purpose of a CITED document assistant. turned out i told the model to cite `[2]` inline in the text but never explicitly told it "also fill in the actual citations array or else." models apparently need you to spell out both things separately. added that line, problem solved, immediately felt very smart again.

**the streamlit glow-up.** built an actual designed ui — not default chat bubbles, an honest-to-god footnote-style citation system with a real palette and real fonts, because i refused to ship something that screamed "generated by ai" while being, in fact, generated by ai.

**final boss: the abstain message lying by omission.** ui was showing "the documents don't cover this" every single time it abstained, even though the REAL reason (bad api key? weak retrieval score? model genuinely couldn't find it?) was sitting right there in the data the whole time, just never displayed. fixed that today. now it tells the truth about why.

---

### the actual reflective bit, because apparently that's worth points

**what took the longest:** the metadata/citation trust chain — getting `chunk_id` to mean the same real thing everywhere (ingestion → prompt → model output → validation) took like four separate bugs to fully nail down.

**what broke that surprised me:** that catching an exception and then immediately re-raising it is functionally the same as not catching it at all. felt obvious in hindsight, wasn't obvious while writing it.

**what i'd do differently:** measure the abstain threshold and check for text-cleaning issues on the ACTUAL documents before writing any code that assumes either one — i got lucky both times that the real data told a different story than my assumptions.

**what i'm least confident about:** retrieval quality with actual numbers behind it. everything so far is "i tried a few questions and it seemed fine," which is not the same as an eval harness with real Recall@5 numbers. that's next.

**what i figured out that wasn't in the brief:** that a persistent vector db silently accumulating every buggy version of your ingestion pipeline is a very specific kind of trap — it doesn't crash, it just quietly lies to you by looking like it's working.

still here, still shipping. onwards to hybrid retrieval i guess.
