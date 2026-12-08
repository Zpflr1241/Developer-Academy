public class DigitTools {
    /**
     * |n|의 자릿수를 모두 더한 값. 0이면 0. (완성된 예시: 같은 틀로 나머지 메서드를 채운다)
     * n % 10은 끝자리, n / 10은 끝자리를 뗀 나머지다.
     */
    public static int digitSum(int n) {
        int rest = n;
        if (rest < 0) {
            rest = -rest;
        }
        int sum = 0;
        while (rest > 0) {
            sum += rest % 10;
            rest /= 10;
        }
        return sum;
    }

    /** |n|의 자릿수를 거꾸로 이어 만든 수. 0이면 0. 예: reverse(120) == 21 */
    public static long reverse(int n) {
        throw new UnsupportedOperationException("구현하세요");
    }

    /** n이 음이 아니고 거꾸로 읽어도 같은 수이면 true. 예: 12321 -> true, -121 -> false */
    public static boolean isPalindrome(int n) {
        throw new UnsupportedOperationException("구현하세요");
    }
}
