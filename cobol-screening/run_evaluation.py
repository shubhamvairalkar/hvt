"""
Main evaluation runner for COBOL-to-Python migration testing.

This script runs the complete test suite and generates a detailed evaluation report.
"""

import sys
from datetime import datetime
from behavior_tests import run_tests
from evaluate_refactor import generate_report
from modern_app import UserManagementSystem


def print_header():
    """Print evaluation header."""
    print("=" * 70)
    print("COBOL-TO-PYTHON MIGRATION EVALUATION")
    print("=" * 70)
    print(f"Evaluation Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Implementation: modern_app.py")
    print(f"Test Suite: behavior_tests.py")
    print("=" * 70)
    print()


def main():
    """Run complete evaluation and generate report."""
    print_header()

    # Create system implementation
    print("Initializing system implementation...")
    system = UserManagementSystem()
    print("[OK] System initialized\n")

    # Run behavioral tests
    print("Running behavioral test suite...")
    print("-" * 70)
    result = run_tests(system, verbose=True)
    print("-" * 70)
    print()

    # Generate evaluation report
    print("Generating evaluation report...")
    print()
    grade = generate_report(result, output_file="evaluation_report.txt")
    print()

    # Exit with appropriate code
    if grade.is_passing:
        print("[PASS] MIGRATION VALIDATION: PASSED")
        sys.exit(0)
    else:
        print("[FAIL] MIGRATION VALIDATION: FAILED")
        print(f"  Pass Rate: {grade.overall_pass_rate:.1f}% (100% required)")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nEvaluation interrupted by user.")
        sys.exit(130)
    except Exception as e:
        print(f"\n\nERROR: Evaluation failed with exception:")
        print(f"  {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
