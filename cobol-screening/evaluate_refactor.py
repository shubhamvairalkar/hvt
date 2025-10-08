"""
Grading system for evaluating COBOL-to-Python migration quality.

This module provides automated scoring for migration correctness based on
behavioral test results and code quality metrics.
"""

import unittest
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class TestCategory(Enum):
    """Categories of behavioral tests."""
    REGISTRATION = "User Registration"
    LOGIN = "User Login"
    PASSWORD_CHANGE = "Password Change"
    INTEGRATION = "Integration Scenarios"


@dataclass
class TestScore:
    """Score for a single test category."""
    category: TestCategory
    tests_run: int = 0
    tests_passed: int = 0
    tests_failed: int = 0
    tests_errored: int = 0
    failure_details: List[str] = field(default_factory=list)

    @property
    def pass_rate(self) -> float:
        """Calculate pass rate as percentage."""
        if self.tests_run == 0:
            return 0.0
        return (self.tests_passed / self.tests_run) * 100

    @property
    def score(self) -> float:
        """Calculate normalized score (0-100)."""
        return self.pass_rate


@dataclass
class MigrationGrade:
    """Overall grade for migration quality."""
    category_scores: Dict[TestCategory, TestScore]
    total_tests: int
    total_passed: int
    total_failed: int
    total_errored: int

    @property
    def overall_pass_rate(self) -> float:
        """Calculate overall pass rate."""
        if self.total_tests == 0:
            return 0.0
        return (self.total_passed / self.total_tests) * 100

    @property
    def letter_grade(self) -> str:
        """Calculate letter grade based on pass rate."""
        rate = self.overall_pass_rate
        if rate >= 97:
            return "A+"
        elif rate >= 93:
            return "A"
        elif rate >= 90:
            return "A-"
        elif rate >= 87:
            return "B+"
        elif rate >= 83:
            return "B"
        elif rate >= 80:
            return "B-"
        elif rate >= 77:
            return "C+"
        elif rate >= 73:
            return "C"
        elif rate >= 70:
            return "C-"
        elif rate >= 67:
            return "D+"
        elif rate >= 63:
            return "D"
        elif rate >= 60:
            return "D-"
        else:
            return "F"

    @property
    def is_passing(self) -> bool:
        """Check if migration passes minimum requirements (100% pass rate)."""
        return self.overall_pass_rate == 100.0

    def get_detailed_report(self) -> str:
        """Generate detailed grading report."""
        lines = []
        lines.append("=" * 70)
        lines.append("COBOL-TO-PYTHON MIGRATION EVALUATION REPORT")
        lines.append("=" * 70)
        lines.append("")

        # Overall summary
        lines.append("OVERALL RESULTS")
        lines.append("-" * 70)
        lines.append(f"Total Tests Run:    {self.total_tests}")
        lines.append(f"Tests Passed:       {self.total_passed}")
        lines.append(f"Tests Failed:       {self.total_failed}")
        lines.append(f"Tests Errored:      {self.total_errored}")
        lines.append(f"Pass Rate:          {self.overall_pass_rate:.1f}%")
        lines.append(f"Letter Grade:       {self.letter_grade}")
        lines.append(f"Migration Status:   {'PASS' if self.is_passing else 'FAIL'}")
        lines.append("")

        # Category breakdown
        lines.append("CATEGORY BREAKDOWN")
        lines.append("-" * 70)
        for category in TestCategory:
            if category in self.category_scores:
                score = self.category_scores[category]
                status = "[PASS]" if score.tests_failed == 0 and score.tests_errored == 0 else "[FAIL]"
                lines.append(f"\n{category.value} {status}")
                lines.append(f"  Tests Run:    {score.tests_run}")
                lines.append(f"  Passed:       {score.tests_passed}")
                lines.append(f"  Failed:       {score.tests_failed}")
                lines.append(f"  Errored:      {score.tests_errored}")
                lines.append(f"  Pass Rate:    {score.pass_rate:.1f}%")

                if score.failure_details:
                    lines.append(f"  Failures:")
                    for detail in score.failure_details[:5]:  # Limit to first 5
                        lines.append(f"    - {detail}")
                    if len(score.failure_details) > 5:
                        lines.append(f"    ... and {len(score.failure_details) - 5} more")
        lines.append("")

        # Requirements checklist
        lines.append("REQUIREMENTS CHECKLIST")
        lines.append("-" * 70)
        requirements = [
            ("User Registration", TestCategory.REGISTRATION),
            ("User Login & Sessions", TestCategory.LOGIN),
            ("Password Management", TestCategory.PASSWORD_CHANGE),
            ("Integration Scenarios", TestCategory.INTEGRATION),
        ]

        for req_name, category in requirements:
            if category in self.category_scores:
                score = self.category_scores[category]
                status = "PASS" if score.tests_failed == 0 and score.tests_errored == 0 else "FAIL"
                lines.append(f"  [{status}] {req_name}")
            else:
                lines.append(f"  [FAIL] {req_name} (no tests run)")
        lines.append("")

        # Migration quality assessment
        lines.append("MIGRATION QUALITY ASSESSMENT")
        lines.append("-" * 70)
        if self.is_passing:
            lines.append("[EXCELLENT] Migration preserves all COBOL behaviors correctly!")
            lines.append("  - All edge cases handled properly")
            lines.append("  - Data constraints enforced (100 users, 50 sessions)")
            lines.append("  - Error handling matches original system")
            lines.append("  - Integration scenarios work correctly")
        elif self.overall_pass_rate >= 90:
            lines.append("[GOOD] Migration mostly correct with minor issues")
            lines.append("  - Most behaviors preserved correctly")
            lines.append("  - Some edge cases may need attention")
        elif self.overall_pass_rate >= 70:
            lines.append("[NEEDS WORK] Migration has significant gaps")
            lines.append("  - Core functionality may be present")
            lines.append("  - Multiple behavioral discrepancies detected")
        else:
            lines.append("[INSUFFICIENT] Migration does not preserve COBOL behavior")
            lines.append("  - Major functionality missing or incorrect")
            lines.append("  - Extensive rework required")
        lines.append("")

        lines.append("=" * 70)
        return "\n".join(lines)


class MigrationEvaluator:
    """Evaluates migration quality based on test results."""

    def __init__(self):
        """Initialize evaluator."""
        self.category_map = {
            "TestUserRegistration": TestCategory.REGISTRATION,
            "TestUserLogin": TestCategory.LOGIN,
            "TestPasswordChange": TestCategory.PASSWORD_CHANGE,
            "TestIntegrationScenarios": TestCategory.INTEGRATION,
        }

    def evaluate(self, test_result: unittest.TestResult) -> MigrationGrade:
        """
        Evaluate test results and generate migration grade.

        Args:
            test_result: unittest.TestResult from running behavior tests

        Returns:
            MigrationGrade with detailed scoring
        """
        # Initialize category scores
        category_scores: Dict[TestCategory, TestScore] = {
            category: TestScore(category=category)
            for category in TestCategory
        }

        # Count total tests by category
        total_tests = test_result.testsRun
        total_passed = total_tests - len(test_result.failures) - len(test_result.errors)
        total_failed = len(test_result.failures)
        total_errored = len(test_result.errors)

        # Process all tests (calculate from result counts)
        # Since we can't directly iterate all tests from result,
        # we'll infer from failures and errors
        all_test_cases = set()

        # Collect from failures
        for test, traceback in test_result.failures:
            test_class = test.__class__.__name__
            if test_class in self.category_map:
                category = self.category_map[test_class]
                category_scores[category].tests_run += 1
                category_scores[category].tests_failed += 1
                # Extract failure message (first line of traceback)
                failure_msg = traceback.split('\n')[0] if traceback else "Unknown failure"
                category_scores[category].failure_details.append(
                    f"{test._testMethodName}: {failure_msg}"
                )
                all_test_cases.add((test_class, test._testMethodName))

        # Collect from errors
        for test, traceback in test_result.errors:
            test_class = test.__class__.__name__
            if test_class in self.category_map:
                category = self.category_map[test_class]
                category_scores[category].tests_run += 1
                category_scores[category].tests_errored += 1
                # Extract error message
                error_lines = traceback.split('\n')
                error_msg = error_lines[-2] if len(error_lines) > 1 else "Unknown error"
                category_scores[category].failure_details.append(
                    f"{test._testMethodName}: {error_msg}"
                )
                all_test_cases.add((test_class, test._testMethodName))

        # Calculate passed tests per category
        # We need to estimate total tests per category
        # Since unittest.TestResult doesn't provide this directly,
        # we'll use a heuristic based on test class names

        # Import behavior_tests to count tests per class
        try:
            import behavior_tests
            for test_class_name, category in self.category_map.items():
                test_class = getattr(behavior_tests, test_class_name, None)
                if test_class:
                    # Count test methods
                    test_methods = [
                        method for method in dir(test_class)
                        if method.startswith('test_')
                    ]
                    total_for_category = len(test_methods)

                    # Update run count if not already set by failures/errors
                    if category_scores[category].tests_run == 0:
                        category_scores[category].tests_run = total_for_category

                    # If we had some failures/errors counted but not all tests,
                    # adjust the count
                    failed_and_errored = (
                        category_scores[category].tests_failed +
                        category_scores[category].tests_errored
                    )
                    if category_scores[category].tests_run < total_for_category:
                        category_scores[category].tests_run = total_for_category

                    # Calculate passed
                    category_scores[category].tests_passed = (
                        category_scores[category].tests_run - failed_and_errored
                    )
        except ImportError:
            # Fallback: distribute tests evenly
            estimated_per_category = total_tests // len(TestCategory)
            for category in TestCategory:
                if category_scores[category].tests_run == 0:
                    category_scores[category].tests_run = estimated_per_category
                    category_scores[category].tests_passed = estimated_per_category

        return MigrationGrade(
            category_scores=category_scores,
            total_tests=total_tests,
            total_passed=total_passed,
            total_failed=total_failed,
            total_errored=total_errored,
        )

    def evaluate_and_report(
        self,
        test_result: unittest.TestResult,
        output_file: Optional[str] = None
    ) -> MigrationGrade:
        """
        Evaluate test results and generate report.

        Args:
            test_result: unittest.TestResult from running behavior tests
            output_file: Optional file path to write report to

        Returns:
            MigrationGrade with detailed scoring
        """
        grade = self.evaluate(test_result)
        report = grade.get_detailed_report()

        print(report)

        if output_file:
            with open(output_file, 'w') as f:
                f.write(report)
            print(f"\nReport saved to: {output_file}")

        return grade


def evaluate_migration(test_result: unittest.TestResult) -> MigrationGrade:
    """
    Convenience function to evaluate migration quality.

    Args:
        test_result: unittest.TestResult from running behavior tests

    Returns:
        MigrationGrade with detailed scoring
    """
    evaluator = MigrationEvaluator()
    return evaluator.evaluate(test_result)


def generate_report(
    test_result: unittest.TestResult,
    output_file: Optional[str] = None
) -> MigrationGrade:
    """
    Convenience function to evaluate and generate report.

    Args:
        test_result: unittest.TestResult from running behavior tests
        output_file: Optional file path to write report to

    Returns:
        MigrationGrade with detailed scoring
    """
    evaluator = MigrationEvaluator()
    return evaluator.evaluate_and_report(test_result, output_file)


if __name__ == "__main__":
    print("Migration Evaluation System")
    print("=" * 60)
    print("\nThis module evaluates COBOL-to-Python migration quality")
    print("based on behavioral test results.")
    print("\nUsage:")
    print("  from behavior_tests import run_tests")
    print("  from evaluate_refactor import generate_report")
    print("  ")
    print("  result = run_tests(your_implementation, verbose=False)")
    print("  grade = generate_report(result, 'evaluation_report.txt')")
    print("  ")
    print("  print(f'Grade: {grade.letter_grade}')")
    print("  print(f'Pass: {grade.is_passing}')")
