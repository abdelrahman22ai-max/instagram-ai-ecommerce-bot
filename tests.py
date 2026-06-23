# tests.py
# -------------------------------------------------------------------
# Simple test suite using plain Python assert statements.
# No testing frameworks needed - just run: python tests.py
# -------------------------------------------------------------------

import sys
from ai import get_bot_reply

# Track pass/fail counts
passed = 0
failed = 0


def test(description: str, message: str, expected_start: str = None, expected_exact: str = None):
    """
    Run a single test case.

    Args:
        description   : Human-readable description of the test
        message       : The input message to send to the chatbot
        expected_start: The reply must START with this string (use for fallback check)
        expected_exact: The reply must be EXACTLY this string
    """
    global passed, failed

    reply = get_bot_reply(message)

    # Determine if the test passes
    if expected_exact is not None:
        ok = (reply == expected_exact)
        expected_display = f'"{expected_exact}"'
    elif expected_start is not None:
        ok = reply.startswith(expected_start)
        expected_display = f'starts with "{expected_start}"'
    else:
        ok = False
        expected_display = "N/A"

    status = "✅ PASS" if ok else "❌ FAIL"
    print(f"{status} | {description}")

    if not ok:
        print(f"       Input   : {message}")
        print(f"       Expected: {expected_display}")
        print(f"       Got     : {reply}")
        failed += 1
    else:
        passed += 1


# -------------------------------------------------------------------
# Run all tests
# -------------------------------------------------------------------
print()
print("=" * 60)
print("  Instagram AI Chatbot - Test Suite")
print("=" * 60)
print()

# --- Greeting tests ---
test(
    description   = "Arabic greeting 'مرحباً' should return welcome message",
    message       = "مرحباً",
    expected_exact= "أهلاً بك! كيف يمكنني مساعدتك اليوم؟",
)

test(
    description   = "Thank you 'شكراً' should return thanks reply",
    message       = "شكراً",
    expected_exact= "شكراً لك! هل تريد مساعدة إضافية؟",
)

# --- Q&A exact match tests ---
test(
    description   = "Price question should return price answer",
    message       = "ما هو السعر؟",
    expected_exact= "السعر يبدأ من 300 دولار",
)

test(
    description   = "Delivery time question should return delivery answer",
    message       = "كم مدة التوصيل؟",
    expected_exact= "3–5 أيام",
)

# --- Fallback test ---
test(
    description   = "Unknown question in English should return fallback",
    message       = ".Unknown question",
    expected_start= "عذراً، لم أفهم سؤالك",
)

# --- Keyword match tests (Egyptian Arabic phrasing) ---
test(
    description   = "Egyptian Arabic price question 'بكام المنتج؟' should return price answer",
    message       = "بكام المنتج؟",
    expected_exact= "السعر يبدأ من 300 دولار",
)

test(
    description   = "Egyptian Arabic delivery question 'الشحن بياخد كام يوم؟' should return delivery answer",
    message       = "الشحن بياخد كام يوم؟",
    expected_exact= "3–5 أيام",
)

# --- Additional useful tests ---
test(
    description   = "Warranty question should return warranty answer",
    message       = "هل يوجد ضمان؟",
    expected_exact= "نعم، يوجد ضمان 30 يوم",
)

test(
    description   = "Payment question should return payment answer",
    message       = "كيف يمكنني الدفع؟",
    expected_exact= "يمكنك الدفع عبر PayPal أو Transfer أو فوري",
)

test(
    description   = "Return policy question should return return answer",
    message       = "هل يوجد استرجاع؟",
    expected_exact= "نعم، استرجاع خلال 14 يوم",
)

test(
    description   = "Empty message should return fallback",
    message       = "",
    expected_start= "عذراً، لم أفهم سؤالك",
)

# -------------------------------------------------------------------
# Print summary
# -------------------------------------------------------------------
print()
print("=" * 60)
total = passed + failed
print(f"  Results: {passed}/{total} tests passed")
if failed == 0:
    print("  🎉 All tests passed!")
else:
    print(f"  ⚠️  {failed} test(s) failed. Please review the output above.")
print("=" * 60)
print()

# Exit with error code if any test failed (useful for CI pipelines)
if failed > 0:
    sys.exit(1)
