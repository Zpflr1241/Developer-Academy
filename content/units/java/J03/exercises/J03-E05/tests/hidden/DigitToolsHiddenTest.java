import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class DigitToolsHiddenTest {
    @Test
    @DisplayName("reverse: 끝자리가 0이면 뒤집은 수의 앞자리 0은 사라진다 (120 -> 21)")
    void reverseDropsLeadingZeros() {
        assertEquals(21L, DigitTools.reverse(120));
        assertEquals(1L, DigitTools.reverse(1000));
    }

    @Test
    @DisplayName("reverse: 음수는 절댓값의 자릿수를 뒤집은 음이 아닌 수를 반환한다")
    void reverseOfNegative() {
        assertEquals(321L, DigitTools.reverse(-123));
        assertEquals(1L, DigitTools.reverse(-1));
    }

    @Test
    @DisplayName("reverse: 결과가 int 범위를 넘는 입력도 정확하다 (1999999999)")
    void reverseBeyondIntRange() {
        assertEquals(9999999991L, DigitTools.reverse(1999999999));
        assertEquals(7463847412L, DigitTools.reverse(2147483647));
    }

    @Test
    @DisplayName("reverse: -2147483647(int 최솟값 + 1)도 절댓값 기준으로 뒤집는다")
    void reverseOfLargestNegative() {
        assertEquals(7463847412L, DigitTools.reverse(-2147483647));
    }

    @Test
    @DisplayName("digitSum: 음수는 절댓값의 자릿수 합이다")
    void digitSumOfNegative() {
        assertEquals(6, DigitTools.digitSum(-123));
        assertEquals(1, DigitTools.digitSum(-1));
    }

    @Test
    @DisplayName("digitSum: 0이 섞인 수와 int 최댓값을 정확히 계산한다")
    void digitSumWithZerosAndMax() {
        assertEquals(1, DigitTools.digitSum(1000000000));
        assertEquals(46, DigitTools.digitSum(2147483647));
        assertEquals(46, DigitTools.digitSum(-2147483647));
    }

    @Test
    @DisplayName("isPalindrome: 한 자리 수(0 포함)는 모두 회문이다")
    void singleDigitsArePalindromes() {
        for (int d = 0; d <= 9; d++) {
            assertTrue(DigitTools.isPalindrome(d), d + "는 회문이어야 한다");
        }
    }

    @Test
    @DisplayName("isPalindrome: 끝자리가 0인 수는 앞자리에 0을 둘 수 없으므로 회문이 아니다")
    void trailingZeroIsNotPalindrome() {
        assertFalse(DigitTools.isPalindrome(10));
        assertFalse(DigitTools.isPalindrome(100));
        assertFalse(DigitTools.isPalindrome(1210));
        assertFalse(DigitTools.isPalindrome(1000000000));
    }

    @Test
    @DisplayName("isPalindrome: 음수는 항상 false다")
    void negativeIsNeverPalindrome() {
        assertFalse(DigitTools.isPalindrome(-1));
        assertFalse(DigitTools.isPalindrome(-121));
        assertFalse(DigitTools.isPalindrome(-2147483647));
    }

    @Test
    @DisplayName("isPalindrome: 10자리 회문과 비회문을 구분한다")
    void tenDigitNumbers() {
        assertTrue(DigitTools.isPalindrome(1000000001));
        assertTrue(DigitTools.isPalindrome(2147447412));
        assertFalse(DigitTools.isPalindrome(2147483647));
        assertFalse(DigitTools.isPalindrome(1999999999));
    }

    @Test
    @DisplayName("isPalindrome: 홀수 자릿수와 짝수 자릿수의 중앙 경계를 모두 처리한다")
    void oddAndEvenLengths() {
        assertTrue(DigitTools.isPalindrome(11));
        assertTrue(DigitTools.isPalindrome(101));
        assertFalse(DigitTools.isPalindrome(12));
        assertFalse(DigitTools.isPalindrome(1231));
    }
}
