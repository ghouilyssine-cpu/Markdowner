from markdown_classifier import MarkdownClassifier

def test_heading_kpi():
    raw_text = "Sample raw text."
    
    # Test case 1: All headings present (Good)
    md_good = """
# Product/Feature Name
## 1. Overview & Identity
## 2. Quick Setup / Process Steps
## 3. Technical Specifications & Requirements
"""
    classifier = MarkdownClassifier(raw_text, md_good)
    result = classifier.classify()
    heading_kpi = next(k for k in result['kpi_report'] if k['kpi'] == "Heading Enhancement")
    print(f"Test 1 (All): {heading_kpi['raw_score']} | Notes: {heading_kpi['notes']}")

    # Test case 2: 1 missing heading (Acceptable)
    md_acceptable = """
# Product/Feature Name
## 1. Overview & Identity
## 2. Quick Setup / Process Steps
"""
    classifier = MarkdownClassifier(raw_text, md_acceptable)
    result = classifier.classify()
    heading_kpi = next(k for k in result['kpi_report'] if k['kpi'] == "Heading Enhancement")
    print(f"Test 2 (1 Missing): {heading_kpi['raw_score']} | Notes: {heading_kpi['notes']}")

    # Test case 3: 2 missing headings (Poor)
    md_poor = """
# Product/Feature Name
## 1. Overview & Identity
"""
    classifier = MarkdownClassifier(raw_text, md_poor)
    result = classifier.classify()
    heading_kpi = next(k for k in result['kpi_report'] if k['kpi'] == "Heading Enhancement")
    print(f"Test 3 (2 Missing): {heading_kpi['raw_score']} | Notes: {heading_kpi['notes']}")

if __name__ == "__main__":
    test_heading_kpi()
