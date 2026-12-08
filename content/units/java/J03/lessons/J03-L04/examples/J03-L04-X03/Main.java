public class Main {
    public static void main(String[] args) {
        for (int k = 1; k <= 6; k++) {
            // 판별할 수를 switch 식(J03-L01)으로 고른다. 마지막 두 수는 int 범위를 넘는다.
            long n = switch (k) {
                case 1 -> 1L;
                case 2 -> 2L;
                case 3 -> 91L;
                case 4 -> 1_000_000_007L;
                case 5 -> 999_999_999_989L;
                default -> 999_999_999_991L;
            };
            boolean prime = n >= 2;
            long tries = 0;
            for (long d = 2; prime && d <= n / d; d++) {
                tries++;
                if (n % d == 0) {
                    prime = false;
                }
            }
            System.out.println(n + " -> " + (prime ? "소수" : "소수 아님") + ", 나눗셈 시도 " + tries + "회");
        }
    }
}
