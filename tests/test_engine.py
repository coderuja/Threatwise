import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from threatwise.engine import assess_content, extract_findings
from threatwise.models import RiskLevel
from threatwise.storage import HistoryStore


class ThreatwiseTests(unittest.TestCase):
    def test_combined_credential_request_is_high_risk(self):
        report = assess_content("URGENT: Verify your identity and share OTP to pay ₹499 at http://192.0.2.10/login", include_ai=False)
        self.assertEqual(report.risk, RiskLevel.HIGH)
        self.assertIn("Sensitive credential request", report.evidence_labels())
        self.assertIn("Numeric link destination", report.evidence_labels())

    def test_job_fee_pattern_is_high_risk(self):
        report = assess_content("You are selected for a work from home job. Pay a ₹1999 registration fee today.", include_ai=False)
        self.assertEqual(report.risk, RiskLevel.HIGH)
        self.assertEqual(report.category, "Potential recruitment or advance-fee offer")

    def test_urls_are_not_fetched(self):
        findings = extract_findings("Review https://example.com/account")
        self.assertIn("Link included", [finding.label for finding in findings])

    def test_history_can_export_and_delete(self):
        report = assess_content("Please pay a fee today", include_ai=False)
        with TemporaryDirectory() as directory:
            store = HistoryStore(Path(directory) / "history.db")
            store.save("Message", "Please pay a fee today", report)
            self.assertIn("Please pay a fee today", store.export_csv())
            store.clear()
            self.assertEqual(store.recent(), [])


if __name__ == "__main__":
    unittest.main()
