# AI Job Match Explainer

I built this during my job search because I kept getting rejected and had no idea why. I'd spend hours tailoring my resume and still hear nothing back. After a while I started wondering if the problem wasn't my experience — it was that my resume just wasn't using the right words for each role.

Turns out that's exactly how ATS systems work. They don't read your resume the way a human does. They match keywords and phrases. So I built something that shows me that score before I apply.

---

## What it does

You upload your resume as a PDF, paste a job description, and it tells you:

- how well your resume matches that specific job (as a percentage)
- which skills the job wants that aren't on your resume
- where you're already aligned
- what to actually fix — not generic tips, specific ones based on your resume

---

## How the matching works

The core is TF-IDF vectorization combined with cosine similarity. I chose this because it's the same approach used in actual ATS tools — it doesn't just check if a word exists, it weights how important that word is relative to everything else in the document.

So if a job description mentions "Python" eight times, Python gets weighted higher than if it appears once. Your resume gets scored against that weighted version of the JD. The result is a percentage that actually means something.

Cosine similarity measures the angle between the two text vectors. Zero angle = perfect match. Ninety degrees = no overlap at all. Everything in between is your score.

I also built a custom skill extractor on top of this. The TF-IDF score is good for overall language matching, but it doesn't tell you specifically which tools you're missing. The skill layer does that — it checks against a curated list of around 80 technical skills and flags the gaps.

---

## Stack

- Python
- scikit-learn (TF-IDF, cosine similarity)
- PyPDF2 (resume text extraction)
- Streamlit (UI)

---

## Run it locally

```bash
git clone https://github.com/dakshitap/ai-job-match-explainer
cd ai-job-match-explainer
pip install -r requirements.txt
streamlit run app.py
```

Upload your PDF resume, paste any job description, click Analyze. That's it.

---

## File structure

```
├── app.py          # UI and main flow
├── analyzer.py     # NLP logic, skill extraction, recommendations
├── requirements.txt
└── README.md
```

I kept the NLP logic separate from the UI so it's easier to test and extend later.

---

## What the recommendations actually check

Not just "add more keywords." Specifically:

- If your score is low, it checks whether your language diverges from the JD's terminology — often the fix is just using their exact phrasing
- It flags high-demand missing tools (cloud platforms, warehouse tools, orchestration) because these appear in JDs way more than people realize
- It counts quantified results in your resume — numbers, percentages, dollar amounts — because resumes with fewer than three measurable outcomes consistently score worse with recruiters
- It checks whether you mention dashboards without naming the BI tool — a common mistake
- It flags cloud gaps specifically because even one line of AWS/GCP experience is worth adding explicitly

---

## Limitations

The skill dictionary covers common tools in data, analytics, and AI roles. Niche domain skills won't be caught. Scanned PDF resumes won't parse properly — only text-based PDFs work. And a high cosine score doesn't mean you're qualified — it means your language matches. Don't keyword-stuff your resume based on this.

---

## What's next

I want to add GPT-generated feedback eventually — the rule-based recommendations are useful but they're generalizable, not personalized. A batch mode that compares one resume against multiple JDs at once would also be useful for actual job searching.

---

Built this while finishing my MS in AI and Business Analytics at USF. Started as a personal tool, ended up being something I use every time I apply somewhere new.
