public class DigitTools {
    /** |n|의 자릿수를 모두 더한 값. 0이면 0. */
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

    /** |n|의 자릿수를 거꾸로 이어 만든 수. 0이면 0. */
    public static long reverse(int n) {
        int rest = n;
        if (rest < 0) {
            rest = -rest;
        }
        long rev = 0;
        while (rest > 0) {
            rev = rev * 10 + rest % 10;
            rest /= 10;
        }
        return rev;
    }

    /** n이 음이 아니고 거꾸로 읽어도 같은 수이면 true. */
    public static boolean isPalindrome(int n) {
        if (n < 0) {
            return false;
        }
        int rest = n;
        int half = 0;
        while (rest > half) {
            half = half * 10 + rest % 10;
            rest /= 10;
        }
        return rest == half || rest == half / 10;
    }
}
