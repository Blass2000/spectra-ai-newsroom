# Editorial Desk local preview

Python 3.11+:
```sh
python -m pip install -r requirements.txt
python -m streamlit run dashboard.py --server.address 127.0.0.1
```
Start with synthetic demo. Live pilot requires selecting feeds and reviewing terms. Source health reports parsing, not independent verification. Evidence is manually entered from original sources. Optional OpenAI drafting requires OPENAI_API_KEY in the local environment and a supported model ID; requests may incur charges. Never commit keys. The dashboard sends reviewed evidence to the model only after explicit approval. Drafts require human review. Session data is ephemeral. Lexical grouping is heuristic, not semantic understanding. No public hosting or automatic publication.
