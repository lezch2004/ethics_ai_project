# IEEE Paper Writing Guidance: Chat Transcript

---

## User

You are an expert writing papers in IEEE style format. I am writing a short paper and I need your guidance. Provide some guides about the redaction style of IEEE paper. Can I use first person or only third person?

## Claude

**Short answer:** IEEE doesn't forbid the first person. Most IEEE journals and conferences accept "we" and often prefer it, because it makes clear who did what. Check your target venue's author guidelines and any recent papers in it, since the venue's conventions come first.

### Person and voice

- **"We"** is the standard choice, even for two or three authors. It works for stating your contribution ("We propose…", "We evaluate…") and for walking the reader through an argument ("We now turn to…").
- **"I"** is acceptable for a single author, but it's less common in technical papers. If you use it, keep it limited to your own decisions and contributions.
- **Avoid "the author(s)"** to refer to yourselves. It reads as stilted and can be confused with authors you cite.
- **Impersonal constructions** ("The system was calibrated…") are fine for methods, where the actor doesn't matter. Don't let passive voice make it unclear who did what, as in "It was decided that…".
- **Prefer active voice** when the actor matters, especially for contributions and design choices.

### Tense

- **Present tense** for general facts, your paper's structure, and what figures and tables show: "Fig. 3 shows…", "This paper presents…".
- **Past tense** for work you did and results you obtained: "We measured…", "The error decreased by 12%."
- **Past or present** for prior work: past for what a study did ("Smith et al. [4] proposed…"), present for what it establishes ("The method in [4] relies on…").

### Tone and wording

- Write formally, with no contractions, slang or hype ("very", "obviously", "novel" without justification).
- Avoid "etc." and vague phrases like "and so on". Be specific.
- Define every abbreviation at first use, in the abstract and again in the body. Skip abbreviations in the title.
- Use "which" for non-restrictive clauses and "that" for restrictive ones.
- Keep sentences short and one idea each. Aim for precision over elegance.

### Structure and conventions

- **Abstract:** a single paragraph, typically 150-250 words. It should have no citations, equations or undefined abbreviations, and it should state the problem, method, key result and significance.
- **Keywords:** add an "Index Terms" line, with terms ideally taken from the IEEE Thesaurus.
- **Headings:** main sections use Roman numerals in small caps (I. INTRODUCTION), with subsections lettered A, B, C.
- **Introduction:** state the problem, gaps in prior work, your contributions (a short list is common), and the paper's organization.
- **Figures and tables:** write "Fig. 1" in running text, even at the start of a sentence ("Fig. 1 shows…"). Tables use Roman numerals ("Table II"). Captions for figures go below, and captions for tables go above. Every figure and table must be cited in the text.
- **Equations:** number them in parentheses at the right margin, and refer to them as "(1)", not "Eq. (1)". Treat equations as part of the sentence, with punctuation after them.
- **Numbers:** spell out one through nine in running text, except when attached to units (5 mm) or in lists of measurements. Use SI units.
- **Citations:** use numbered brackets in order of first appearance: [1], [2], [4]-[6]. They can serve as nouns ("as shown in [3]"). Avoid "Ref. [3]" and name the first author for important works ("Smith et al. [3]"). The reference list uses IEEE format, with abbreviated journal names and initials before surnames.
- **Conclusion:** summarize findings and limitations and suggest future work, without just repeating the abstract.

### Short-paper tips

- Since space is tight, open with the contribution in the first paragraph and cut background that doesn't serve it.
- Combine related results into one figure or table, and make sure each figure is legible at column width.
- Before submitting, check the venue's current template and the IEEE Editorial Style Manual, since formatting details vary slightly between journals and conferences.

I can review a draft, rewrite a paragraph in IEEE tone, or check your reference formatting if you paste it in.

---

## User

When should I use "et al."?

## Claude

Use "et al." (Latin for "and others") to shorten a long list of authors, in two places.

**In running text**
- **Three or more authors:** use the first author's surname plus "et al." and the bracketed number: "Smith et al. [3] showed…"
- **Two authors:** name both: "Smith and Jones [3] showed…" Don't use "et al." here.
- **One author:** just the surname: "Smith [3] showed…"
- **No author named:** if the sentence doesn't need names, cite by number alone: "as shown in [3]."

**In the reference list**
- **Up to six authors:** list them all, with initials before surnames: A. B. Smith, C. D. Jones, and E. F. Lee.
- **More than six authors:** list only the first author followed by "et al." The IEEE Reference Guide has gone back and forth on the cutoff (the current wording says "six or more"), so check your venue's instructions and apply them consistently.

**Mechanics**
- **Punctuation:** "et" gets no period and "al." always does. Don't write "et. al." or "et al".
- **Italics:** don't italicize it.
- **Plural verb:** "et al." means "and others," so use a plural verb. Write "Smith et al. show…", not "shows…".
- **Possessive:** "Smith et al.'s method" is correct. Rephrasing as "the method of Smith et al. [3]" is cleaner.
- **Starting a sentence:** don't open with "Et al." or use it on its own. It must follow a surname.

I can check the citations in your draft if you paste them in.

---

## User

When citing, Is it preferred to name the author instead of only the reference?

## Claude

**Not required.** IEEE style is numeric, so the bracketed number is the default and the reference alone is enough. The number can act as a noun ("as shown in [3]"). Naming the author is optional and used for emphasis or clarity.

**Cite by number only when**
- You are supporting a general statement or fact: "Deep models have improved accuracy [1], [2]."
- Several works back one claim: "[1]-[4]".
- The author isn't important to your point. This is the most common case, and it keeps sentences short, which suits a short paper.

**Name the author (plus the number) when**
- The work is central to your paper, such as the method you build on, extend or compare against.
- You are contrasting specific studies: "Unlike Smith et al. [3], Lee [4] assumes…"
- You are crediting a specific finding, theory or person (for example a named algorithm or law).
- You are discussing related work and want the reader to follow who did what.

**Rules when you do name them**
- Always keep the number with the name. "Smith et al. [3]" is correct, and "Smith et al. (2021)" is not IEEE style.
- Use the surname only, with no initials: "Smith and Jones [3]", not "A. Smith and B. Jones [3]".
- Don't write "reference [3]" or "Ref. [3]" in running text. Just "[3]" or "in [3]".
- Don't use the author's name as the grammatical subject when there are many authors. "The authors of [3] propose…" is also fine.
- Number references in order of first appearance, and reuse the same number for repeat citations.

**Rule of thumb:** cite by number by default, and name the author only when it helps the reader understand the point.

---

## User

In Latex, how can I use references and cites?

## Claude

In IEEE LaTeX papers you handle two things: citations (`\cite`) with a bibliography, and cross-references (`\label`/`\ref`) to figures, tables and equations.

### 1. Citations with BibTeX (standard for IEEE)

Use the `IEEEtran` class and bibliography style, which Overleaf and the IEEE templates provide.

**main.tex**
```latex
\documentclass[conference]{IEEEtran}   % or [journal]

\begin{document}

Deep models improve accuracy \cite{smith2021}.
Several works agree \cite{smith2021, lee2020, wang2019}.
As shown in \cite{lee2020}, the method scales well.

\bibliographystyle{IEEEtran}
\bibliography{references}   % loads references.bib (no extension)

\end{document}
```

**references.bib**
```bibtex
@article{smith2021,
  author  = {A. B. Smith and C. D. Jones},
  title   = {A study of something useful},
  journal = {IEEE Trans. Signal Process.},
  volume  = {69},
  pages   = {1--10},
  year    = {2021},
  doi     = {10.1109/TSP.2021.0000000}
}

@inproceedings{lee2020,
  author    = {E. F. Lee},
  title     = {Scaling methods},
  booktitle = {Proc. IEEE Int. Conf. Commun. (ICC)},
  pages     = {100--105},
  year      = {2020}
}
```

**Key points**
- The key in `\cite{...}` must match the key in the `.bib` entry (`smith2021`).
- Numbering follows order of first citation, which IEEE requires, so you don't number anything by hand.
- Compile in this order: **LaTeX → BibTeX → LaTeX → LaTeX**. Overleaf does this automatically.
- Use the `cite` package (`\usepackage{cite}`) so ranges collapse automatically: `[1]-[4]` instead of `[1], [2], [3], [4]`.
- `\cite` takes several keys at once. Write `\cite{a,b,c}`, not `\cite{a}\cite{b}\cite{c}`.
- You can leave a space before `\cite` as in "in \cite{a}", but use `~` to prevent line breaks before citations in running text: `as shown in~\cite{a}`.
- Entries only appear if they're cited, unless you add `\nocite{*}`.
- For naming authors in the text ("Smith et al. [3]"), write the name yourself followed by `\cite{smith2021}`. IEEE's numeric style doesn't generate author names automatically.

### 2. Cross-references (figures, tables, equations, sections)

Put `\label` inside the object (after `\caption` for floats), and reference it with `\ref`.

```latex
\begin{figure}[t]
  \centering
  \includegraphics[width=\columnwidth]{results.pdf}
  \caption{System response.}
  \label{fig:response}
\end{figure}

\begin{table}[t]
  \caption{Parameters}
  \label{tab:params}
  \centering
  \begin{tabular}{ll} ... \end{tabular}
\end{table}

\begin{equation}
  E = mc^2
  \label{eq:energy}
\end{equation}

\section{Method}
\label{sec:method}

Fig.~\ref{fig:response} shows the response.
Table~\ref{tab:params} lists parameters.
From~(\ref{eq:energy}), we obtain...
See Section~\ref{sec:method}.
```

**Key points**
- Write "Fig.~\ref{...}", "Table~\ref{...}", "(\ref{...})" to match IEEE wording. In IEEEtran, `\ref` gives Roman numerals for tables automatically ("Table I").
- Use `~` (non-breaking space) between the word and the number.
- Always put `\label` **after** `\caption`, or it will point to the wrong number.
- Compile twice so the references update.
- Use consistent prefixes (`fig:`, `tab:`, `eq:`, `sec:`) to avoid mix-ups.
- The `cleveref` package (`\cref`) can automate the wording, but IEEE styling is easiest to control manually.

### Troubleshooting

- **`[?]` in the text:** compile again, or the key doesn't match the `.bib` file.
- **`??` for a reference:** missing `\label` or you haven't compiled twice.
- **Wrong format in references:** make sure `\bibliographystyle{IEEEtran}` is set, and keep the `.bib` fields clean (full names, no extra braces).
- **Capitalization issues:** protect proper nouns and acronyms in titles with braces: `title = {A study of {GPS} signals}`.

Biblatex is also possible (`\usepackage[style=ieee]{biblatex}`), but most IEEE venues expect BibTeX with `IEEEtran`, so use that unless your publisher says otherwise.

If you paste a `.bib` entry or an error message, I can tell you what to fix.

---

## User

Is it ok to mention a figure that is way below? Or it should be placed near from where it is first mentioned?

## Claude

Yes, both are acceptable, but the figure should still appear close to where it is first mentioned.

**IEEE convention**
- **Cite every figure in the text before it appears.** The text must mention "Fig. 2" before the figure itself shows up. A figure that appears before any mention of it is the real problem.
- **Place it near the first mention**, ideally on the same page or the next one, so the reader doesn't have to flip around.
- **Refer to it as often as needed.** Later mentions can point back to a figure several pages earlier ("as shown in Fig. 2"). That is normal.

**Layout rules for two-column papers**
- **Top or bottom of a column.** IEEE places figures and tables at the top or bottom of a column or page, not in the middle of text. In LaTeX, `[t]` or `[b]` does this, which is why `[h]` is discouraged.
- **A float can drift.** LaTeX moves figures to where they fit, so a figure may land a page or so after its first mention. That's normal, and it's fine as long as the text refers to it.
- **Wide figures** (`figure*`) go to the top of a page and often float to the next page. Mention them early to give them time to land nearby.

**Practical tips**
- **Place the figure environment right after the paragraph that first mentions it** in your source, and let LaTeX handle the exact position.
- **Make the mention informative.** Write "Fig. 3 shows the response under load" instead of just "(Fig. 3)". Then the reader knows what to look for even if the figure is a page away.
- **Order figures by first mention.** Numbering must follow the order in which they're first cited, so don't mention Fig. 3 before Fig. 2.
- **Avoid forcing placement.** If a figure lands far away, try reordering paragraphs, resizing the figure, or changing `[t]` to `[b]`. Don't use `[H]` or `[!h]` just to pin it in place.
- **Check before submission.** Layout can change after final edits, so confirm that each figure is on the same page or the next page as its first mention.

In a short paper, a figure that lands one page after its mention is fine. If it ends up several pages away, adjust the layout.

---

## User

Generate a .md file contains this whole chat

## Claude

Done. This file contains the whole conversation above.
