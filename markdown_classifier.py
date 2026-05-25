import re

class MarkdownClassifier:
    def __init__(self, raw_text, markdown_text):
        self.raw_text = raw_text.strip()
        self.markdown_text = markdown_text.strip()
        self.raw_words = self._count_words(self.raw_text)
        self.md_words = self._count_words(self.markdown_text)
        self.raw_sentences = self._count_sentences(self.raw_text)
        self.md_sentences = self._count_sentences(self.markdown_text)
        self.raw_paragraphs = self._count_paragraphs(self.raw_text)
        self.md_paragraphs = self._count_paragraphs(self.markdown_text)

    def _count_words(self, text):
        return len(re.findall(r'\w+', text))

    def _count_sentences(self, text):
        return len(re.split(r'[.!?]+', text)) - 1 if text else 0

    def _count_paragraphs(self, text):
        return len([p for p in text.split('\n\n') if p.strip()])

    def _penalize_proportionally(self, ratio, min_val, max_val):
        if min_val <= ratio <= max_val:
            return 1.0
        # Linear penalty outside the range
        if ratio < min_val:
            return max(0.0, 1.0 - (min_val - ratio))
        else:
            return max(0.0, 1.0 - (ratio - max_val))

    def get_content_retention(self):
        if not self.raw_words: return 0.0
        ratio = self.md_words / self.raw_words
        return self._penalize_proportionally(ratio, 0.20, 0.35)

    def get_heading_enhancement(self):
        required_headings = [
            ("1. Overview & Identity", r'^\s*#*\s*1\. Overview & Identity\s*$'),
            ("2. Quick Setup / Process Steps", r'^\s*#*\s*2\. Quick Setup / Process Steps\s*$'),
            ("3. Technical Specifications & Requirements", r'^\s*#*\s*3\. Technical Specifications & Requirements\s*$')
        ]
        
        found = []
        missing = []
        for name, pattern in required_headings:
            if re.search(pattern, self.markdown_text, re.M):
                found.append(name)
            else:
                missing.append(name)
        
        score = len(found) / len(required_headings)
        
        if score == 1.0:
            label = "Good"
        elif score >= 0.60:
            label = "Acceptable"
        else:
            label = "Poor"
            
        return {
            "score": score,
            "label": label,
            "missing": missing,
            "found_count": len(found),
            "total_required": len(required_headings)
        }

    def get_sentence_fidelity(self):
        if not self.raw_sentences: return 1.0
        ratio = self.md_sentences / self.raw_sentences
        return self._penalize_proportionally(ratio, 0.20, 0.35)

    def get_list_conversion(self):
        raw_list_signals = len(re.findall(r'^[*-] ', self.raw_text, re.M))
        if raw_list_signals == 0:
            return 1.0
        md_list_items = len(re.findall(r'^[*-] ', self.markdown_text, re.M))
        return min(1.0, md_list_items / raw_list_signals)


    def check_schema_compliance(self):
        sections = [
            ("H1 Product/Feature Name", r'^# .+', "Title header"),
            ("## 1. Overview & Identity", r'^## 1\. Overview & Identity', "Section 1"),
            ("> Note blockquote", r'^> \*\*Note:\*\*', "Quote block"),
            ("Role Definition bullet", r'^\* \*\*Role Definition\*\*:', "Role definition"),
            ("Core Function bullet", r'^\* \*\*Core Function\*\*:', "Core function"),
            ("## 2. Quick Setup / Process Steps", r'^## 2\. Quick Setup / Process Steps', "Section 2"),
            ("Numbered steps (Navigate / Action / Validation)", r'^\d\. \*\*(Navigate to|Action|Validation)\*\*:', "Process steps"),
            ("## 3. Technical Specifications", r'^## 3\. Technical Specifications & Requirements', "Section 3"),
        ]
        
        report = []
        present_count = 0
        for name, pattern, note in sections:
            is_present = bool(re.search(pattern, self.markdown_text, re.M))
            status = "Present" if is_present else "Missing"
            report.append({
                "section": name,
                "status": status,
                "notes": note if is_present else f"Missing: {note}"
            })
            if is_present: present_count += 1
            
        compliance_score = (present_count / len(sections)) * 100
        return report, compliance_score

    def classify(self):
        heading_data = self.get_heading_enhancement()
        
        kpi_config = [
            ("Sentence Fidelity", 0.395, self.get_sentence_fidelity()),
            ("Content Retention", 0.259, self.get_content_retention()),
            ("Heading Enhancement", 0.221, heading_data['score']),
            ("List Conversion", 0.125, self.get_list_conversion())
        ]
        
        total_weighted = 0
        kpi_report = []
        for name, weight, raw_score in kpi_config:
            if name == "Heading Enhancement":
                display_score = f"{raw_score*100:.0f}% ({heading_data['label']})"
                notes = f"Missing: {', '.join(heading_data['missing'])}" if heading_data['missing'] else "All required headings present."
            else:
                display_score = f"{raw_score:.2f}"
                notes = ""

            weighted = raw_score * weight * 100
            total_weighted += weighted
            kpi_report.append({
                "kpi": name,
                "weight": f"{int(weight*100)}%",
                "raw_score": display_score,
                "weighted_score": f"{weighted:.1f}",
                "notes": notes
            })

        # Verdict logic
        sorted_kpis = sorted(kpi_config, key=lambda x: x[2], reverse=True)
        best = sorted_kpis[0]
        worst = sorted_kpis[-1]

        good_points = [name for name, weight, raw_score in kpi_config if raw_score >= 0.8]
        bad_points = [name for name, weight, raw_score in kpi_config if raw_score < 0.5]

        if total_weighted >= 80:
            priority_fix = "Documentation quality is strong. Focus on any remaining low-scoring KPIs for further refinement."
        elif total_weighted >= 60:
            priority_fix = f"Improve '{worst[0]}' to push the overall score higher."
        else:
            priority_fix = f"Critical: Focus on '{worst[0]}' — it is dragging the score down the most."

        return {
            "kpi_report": kpi_report,
            "total_score": f"{total_weighted:.1f}",
            "verdict": {
                "strength": f"Your biggest strength is {best[0]}, achieving a raw score of {best[2]:.2f}.",
                "gap": f"The weakest KPI is {worst[0]} with a raw score of {worst[2]:.2f}.",
                "priority": priority_fix,
                "good": good_points,
                "bad": bad_points
            }
        }
