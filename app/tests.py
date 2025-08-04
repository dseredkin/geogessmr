#!/usr/bin/env python3

import glob
import subprocess
import sys
from pathlib import Path


def run_tests():
    test_files = glob.glob("test/test_*.py")
    if not test_files:
        print("No test files found")
        return 1

    cmd = [
              sys.executable, "-m", "pytest",
              "-v",
              "--tb=short",
              "--strict-markers"
          ] + test_files

    result = subprocess.run(cmd, cwd=Path(__file__).parent)
    return result.returncode


def run_specific_test(test_file):
    cmd = [
        sys.executable, "-m", "pytest",
        f"test/{test_file}",
        "-v",
        "--tb=short"
    ]

    result = subprocess.run(cmd, cwd=Path(__file__).parent)
    return result.returncode


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_file = sys.argv[1]
        if not test_file.startswith("test_"):
            test_file = f"test_{test_file}"
        if not test_file.endswith(".py"):
            test_file = f"{test_file}.py"

        exit_code = run_specific_test(test_file)
    else:
        exit_code = run_tests()

    sys.exit(exit_code)
