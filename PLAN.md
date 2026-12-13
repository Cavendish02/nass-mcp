# nass-mcp: plan

An MCP server with Arabic text tools for any MCP client (Claude Desktop, Cursor and others). Each tool has a measured accuracy number, so a user knows how far to trust it.

## Prior art and the gap (surveyed 2026-12-13)

| Existing | What it does | Gap |
| --- | --- | --- |
| mcp-arabic-toolkit (Glama/claudemarket listings) | normalize, diacritics, transliteration, heuristic dialect, token count | Nothing published about accuracy. Runs from a local `server.py`; no `uvx` one-liner found |
| arabicfmt-mcp (npm) | currency, Hijri, number formatting | Formatting only: no search and no dialect detection |
| NerA-MCP, Arabi Maak, spoken-il-arabic-mcp, Musajala | Sharia/OCR, Gulf dictionary, Palestinian verbs, poetry | Niche domains |
| CAMeL Tools / PyArabic (libraries, not MCP) | Strong morphology and dialect ID | CAMeL needs large data downloads and has heavy dependencies; neither is exposed over MCP |

**Gap:** a light package (pure Python, no model download) installed by one `uvx` command, where **every tool has a benchmark on a public dataset that runs in CI**, plus Arabic-aware BM25 search over a local folder, which none of the servers above offer.

## Reused code (adapted, not copied blindly)

- `arabic-merchant-rag/app/normalize.py`: the normalization steps (each one a function) and the clitic prefix stripping.
- `whatsapp-ai-agent-ar/app/normalize.py`: collapsing repeated letters ("هلااااا"), which shows up in user-generated text.
- `arabic-merchant-rag/app/dialect.py`: the Gulf and Egyptian marker words. The retrieval lexicon there maps dialect words to MSA. Here it becomes a **detector** with per-dialect marker lists, tuned on the dev split only.
- `arabic-merchant-rag/app/bm25.py`: the BM25 implementation, used as is.

## Constraints

- $0, nothing runs on a GPU and no model is downloaded. The tools are deterministic, so no LLM is involved. If an LLM baseline is ever added, it goes through Groq (key in `.env`, never committed) behind a provider interface.
- Code, venv and caches live on D:.

## Tools

| Tool | Approach | Benchmark (public data) |
| --- | --- | --- |
| `normalize` (+ options) and `strip_diacritics` | Rules | ARCD (hsseinmz/arcd), validation split: question→passage retrieval recall@5 with and without normalization (ablation) |
| `detect_dialect` (MSA / Egyptian / Gulf) | Weighted marker lexicon + MSA default | AOC-ALDi (arbml/AOC_ALDi), unanimous labels only. Tuned on `validation` (dev), reported on `test` (hidden). Macro-F1 and per-class F1, against a majority-class baseline |
| `transliterate` | Buckwalter (reversible) + a readable romanization | Round-trip exactness of Buckwalter on the ARCD contexts (this checks the implementation, not quality). There is no gold standard for readable romanization: stated as such |
| `search_folder` | Arabic-normalized BM25 over .txt/.md files | Same as the ARCD ablation (it uses the same pipeline) |
| `hijri_to_gregorian` / `gregorian_to_hijri` | `hijridate` (Umm al-Qura) | Agreement with Umm al-Qura reference dates listed in the tests. No large public dataset exists: stated as such |
| `number_to_words` | `num2words` (ar) + gender/currency options | Unit tests on hand-checked cases; no public dataset: stated as such |
| `count_tokens` (bonus) | Word and character counts plus estimated tokens | None |

## Phases and done-criteria

1. **Skeleton.** Package `nass_mcp`, FastMCP server, `pyproject.toml` with a `nass-mcp` entry point. *Done:* `uvx --from . nass-mcp` starts and lists the tools.
2. **Tools + tests.** One module and one test file per tool. *Done:* pytest green, ruff clean.
3. **Benchmarks.** `bench/` scripts download the public parquet files (cached on D:) and write `eval/results.md` + `eval/results.json`. Dev/hidden splits for anything tuned. *Done:* numbers reproduce from a clean run.
4. **CI.** GitHub Actions: ruff, pytest, benchmark run, and a check that the numbers match `eval/results.md`; gitleaks. *Done:* green on GitHub.
5. **Packaging + listings.** Build the wheel, `server.json` for the official MCP registry, metadata for Glama and mcp.so. *Done:* `pip install` from the built wheel works. PyPI publishing, making the repo public and the registry submission **wait for Mohammed's OK**.
6. **README case study + demo script + LinkedIn drafts.** *Done:* the README order matches the standard, and every number in it is identical to `eval/results.md`.

## Demo GIF script (about 20 seconds)

1. Claude Desktop with nass-mcp connected. Prompt: "وش لهجة هذا النص: والله الحين ما أقدر أجي" → `detect_dialect` → Gulf, with the matched markers.
2. "اكتب 1250 ريال بالحروف" → `number_to_words`.
3. "متى يوافق 1 رمضان 1448؟" → `hijri_to_gregorian`.
4. "ابحث في مجلد العقود عن «فسخ العقد»" → `search_folder` returns the file and a snippet, matching "فسخ" in a file where it is written "الفسخ" with diacritics.

Record with ScreenToGif (free) at 800 px wide.
