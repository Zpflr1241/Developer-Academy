import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class DigitToolsPublicTest {
    @Test
    @DisplayName("digitSum: 양수의 자릿수를 모두 더한다")
    void digitSumOfPositive() {
        assertEquals(10, DigitTools.digitSum(1234));
    }

    @Test
    @DisplayName("reverse: 자릿수를 거꾸로 이어 붙인 수를 반환한다")
    void reverseOfPositive() {
        assertEquals(54321L, DigitTools.reverse(12345));
    }

    @Test
    @DisplayName("reverse: 자릿수가 하나인 수는 그대로다")
    void reverseOfSingleDigit() {
        assertEquals(7L, DigitTools.reverse(7));
    }

    @Test
    @DisplayName("isPalindrome: 거꾸로 읽어도 같은 수는 true")
    void palindromeTrue() {
        assertTrue(DigitTools.isPalindrome(12321));
        assertTrue(DigitTools.isPalindrome(1221));
    }

    @Test
    @DisplayName("isPalindrome: 거꾸로 읽으면 다른 수는 false")
    void palindromeFalse() {
        assertFalse(DigitTools.isPalindrome(1234));
        assertFalse(DigitTools.isPalindrome(12331));
    }

    @Test
    @DisplayName("0: 자릿수 합 0, 뒤집은 수 0, 회문")
    void zeroValues() {
        assertEquals(0, DigitTools.digitSum(0));
        assertEquals(0L, DigitTools.reverse(0));
        assertTrue(DigitTools.isPalindrome(0));
    }
}
