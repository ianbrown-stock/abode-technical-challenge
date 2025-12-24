"""
Test suite for the Name Verifier
Tests against the provided test cases
"""

import sys
from name_verifier import NameVerifier


def run_tests():
    """Run all test cases"""
    verifier = NameVerifier()
    
    # Expected matches
    expected_matches = [
        ("Tyler Bliha", "Tlyer Bilha", True),
        ("Al-Hilal", "alhilal", True),
        ("Dargulov", "Darguloff", True),
        ("Bob Ellensworth", "Robert Ellensworth", True),
        ("Mohammed Al Fayed", "Muhammad Alfayed", True),
        ("Sarah O'Connor", "Sara Oconnor", True),
        ("Jonathon Smith", "Jonathan Smith", True),
        ("Abdul Rahman ibn Saleh", "Abdulrahman ibn Saleh", True),
        ("Al Hassan Al Saud", "Al-Hasan Al Saud", True),
        ("Katherine McDonald", "Catherine Macdonald", True),
        ("Yusuf Al Qasim", "Youssef Alkasim", True),
        ("Steven Johnson", "Stephen Jonson", True),
        ("Alexander Petrov", "Aleksandr Petrof", True),
        ("Jean-Luc Picard", "Jean Luc Picard", True),
        ("Mikhail Gorbachov", "Mikhail Gorbachev", True),
        ("Elizabeth Turner", "Liz Turner", True),
        ("Omar ibn Al Khattab", "Omar Ibn Alkhattab", True),
        ("Sean O'Brien", "Shawn Obrien", True),
    ]
    
    # Expected non-matches
    expected_non_matches = [
        ("Emanuel Oscar", "Belinda Oscar", False),
        ("Michael Thompson", "Michelle Thompson", False),
        ("Ali Hassan", "Hassan Ali", False),
        ("John Smith", "James Smith", False),
        ("Abdullah ibn Omar", "Omar ibn Abdullah", False),
        ("Maria Gonzalez", "Mario Gonzalez", False),
        ("Christopher Nolan", "Christian Nolan", False),
        ("Ahmed Al Rashid", "Ahmed Al Rashidi", False),
        ("Samantha Lee", "Samuel Lee", False),
        ("Ivan Petrov", "Ilya Petrov", False),
        ("Fatima Zahra", "Zahra Fatima", False),
        ("William Carter", "Liam Carter", False),
    ]
    
    all_tests = expected_matches + expected_non_matches
    
    passed = 0
    failed = 0
    results = []
    
    print("=" * 80)
    print("Running Name Verifier Test Suite")
    print("=" * 80)
    print()
    
    for i, (target, candidate, expected_match) in enumerate(all_tests, 1):
        result = verifier.verify(candidate, target)
        actual_match = result['match']
        confidence = result['confidence']
        explanation = result['explanation']
        
        test_passed = (actual_match == expected_match)
        
        if test_passed:
            passed += 1
            status = "✓ PASS"
        else:
            failed += 1
            status = "✗ FAIL"
        
        results.append({
            'test_num': i,
            'target': target,
            'candidate': candidate,
            'expected': expected_match,
            'actual': actual_match,
            'confidence': confidence,
            'explanation': explanation,
            'passed': test_passed
        })
        
        print(f"Test {i:2d}: {status}")
        print(f"  Target:    {target}")
        print(f"  Candidate: {candidate}")
        print(f"  Expected:  {'MATCH' if expected_match else 'NO MATCH'}")
        print(f"  Actual:    {'MATCH' if actual_match else 'NO MATCH'}")
        print(f"  Confidence: {confidence:.3f}")
        print(f"  Explanation: {explanation}")
        print()
    
    print("=" * 80)
    print(f"Summary: {passed} passed, {failed} failed out of {len(all_tests)} tests")
    print("=" * 80)
    
    # Show failed tests in detail
    if failed > 0:
        print("\nFailed Tests:")
        print("-" * 80)
        for r in results:
            if not r['passed']:
                print(f"Test {r['test_num']}: {r['target']} vs {r['candidate']}")
                print(f"  Expected: {'MATCH' if r['expected'] else 'NO MATCH'}, Got: {'MATCH' if r['actual'] else 'NO MATCH'}")
                print(f"  Confidence: {r['confidence']:.3f}")
                print()
    
    return failed == 0


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)

