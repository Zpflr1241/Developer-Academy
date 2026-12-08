public class Main {
    public static void main(String[] args) {
        for (int k = 1; k <= 4; k++) {
            // 시험할 n을 switch 식(J03-L01)으로 고른다. 네 수는 모두 소수다.
            int n = switch (k) {
                case 1 -> 1009;
                case 2 -> 10007;
                case 3 -> 100003;
                default -> 1000003;
            };
            // 방법 A: 2부터 n-1까지 모두 나눠 본다.
            long countA = 0;
            boolean primeA = true;
            for (int d = 2; d < n; d++) {
                countA++;
                if (n % d == 0) {
                    primeA = false;
                    break;
                }
            }
            // 방법 B: d <= n / d 인 동안만 나눠 본다.
            long countB = 0;
            boolean primeB = true;
            for (int d = 2; d <= n / d; d++) {
                countB++;
                if (n % d == 0) {
                    primeB = false;
                    break;
                }
            }
            System.out.println("n=" + n + " 소수 A=" + primeA + " B=" + primeB
                    + " | A 반복 " + countA + "회, B 반복 " + countB + "회");
        }
    }
}
