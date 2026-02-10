#!/usr/bin/env python3

import os
import subprocess
import sys

def run_tests():
    root_dir = os.getcwd()
    config_dir = os.path.join(root_dir, 'config')
    tests_passed = 0
    tests_failed = 0
    failed_files = []

    print(f"Scanning for configuration files in {config_dir}...")

    for root, dirs, files in os.walk(config_dir):
        for file in files:
            if file in ['Configuration.h', 'Configuration_adv.h']:
                filepath = os.path.join(root, file)
                rel_path = os.path.relpath(filepath, root_dir)

                # Command to run g++
                # -fsyntax-only: check for syntax errors only
                # -I.: include current directory (for relative includes)
                # -include tests/marlin_test_helper.h: force include the helper
                # -D__MARLIN_FIRMWARE__: Some configs might check this

                cmd = [
                    'g++',
                    '-fsyntax-only',
                    '-I.',
                    '-include', 'tests/marlin_test_helper.h',
                    '-D__MARLIN_FIRMWARE__',
                    filepath
                ]

                result = subprocess.run(cmd, capture_output=True, text=True)

                if result.returncode == 0:
                    print(f"PASS: {rel_path}")
                    tests_passed += 1
                else:
                    print(f"FAIL: {rel_path}")
                    # Print only the first few lines of error to avoid spamming
                    errors = result.stderr.splitlines()
                    for err in errors[:10]:
                        print(f"  {err}")
                    if len(errors) > 10:
                        print(f"  ... and {len(errors) - 10} more lines")

                    tests_failed += 1
                    failed_files.append(rel_path)

    print("\n" + "="*40)
    print(f"Tests Completed: {tests_passed + tests_failed}")
    print(f"Passed: {tests_passed}")
    print(f"Failed: {tests_failed}")
    print("="*40)

    if tests_failed > 0:
        print("Failed files:")
        for f in failed_files:
            print(f" - {f}")
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    run_tests()
