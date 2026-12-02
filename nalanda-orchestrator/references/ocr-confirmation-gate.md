# Paper-First Handwritten OCR Neutral Confirmation Protocol

1. **Inspect Image via `view_file` (or Read Raw Handwritten Notes):** Read the learner's uploaded photo/scan or handwritten notes of math, proofs, diagrams, or resource allocation tables.
2. **Neutral Transcription:** Convert every line into numbered Markdown steps, balanced LaTeX equations (`$...$` / `$$...$$`), and structured JSON rows if a table is present. Flag any illegible symbol neutrally as `[illegible: confirm symbol on Line k]`.
3. **Stage Unconfirmed State (`stage-ocr`):** Run `python3 <skill_dir>/scripts/orchestrator_cli.py stage-ocr --session-id <ID> --unit-id <UNIT_ID> --transcription-file /tmp/ocr_md.txt`.
4. **Strict Zero-Telegraphing Pause:** Display the transcription to the learner and ask: *"Please confirm that this Markdown/LaTeX transcription matches your handwritten work, or tell me any line to correct before we verify it."*
   - **NEVER** hint that Line 2 or Line 3 has a sign error, false intermediate lemma (such as expanding $\sum u_i^2$ into $(\sum u_i)^2$), or missing $v=0$ zero-divisor check before the learner confirms the transcription.
   - **NEVER** pass unconfirmed OCR to `quant-verify` or `nalanda-cold-grader`.
