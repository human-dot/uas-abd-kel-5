import json

with open("Amazon_Fashion.jsonl", encoding="utf-8") as f, \
     open("review_text.txt", "w", encoding="utf-8") as out:
    for i, line in enumerate(f):
        if i >= 500000:
            break
        t = json.loads(line).get("text", "").replace("\n", " ").replace("\r", " ")
        if t.strip():
            out.write(t + "\n")
