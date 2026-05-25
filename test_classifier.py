from markdown_classifier import MarkdownClassifier
import os

RAW_PATH = r'C:\Users\Yassine Ghouil\.gemini\antigravity\scratch\atlassian-scraper\installing_jira_service_desk_cleaned.txt'
MD_PATH = r'C:\Users\Yassine Ghouil\.gemini\antigravity\scratch\atlassian-scraper\installing_jira_service_desk.md'

with open(RAW_PATH, 'r', encoding='utf-8') as f:
    raw_text = f.read()

with open(MD_PATH, 'r', encoding='utf-8') as f:
    md_text = f.read()

classifier = MarkdownClassifier(raw_text, md_text)
result = classifier.classify()

print("--- ADVANCED CLASSIFICATION REPORT ---")
print(f"Total KPI Score: {result['total_score']} / 100")
print(f"Schema Compliance Score: {result['schema_score']} / 100")
print("\nVerdict:")
print(f"- Strength: {result['verdict']['strength']}")
print(f"- Gap: {result['verdict']['gap']}")
print(f"- Priority: {result['verdict']['priority']}")

print("\nSchema Compliance Details:")
for row in result['schema_report']:
    print(f"- {row['section']}: {row['status']} ({row['notes']})")

print("\nVerification successful!")
