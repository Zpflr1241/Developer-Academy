public class Main {
    public static void main(String[] args) {
        int n = 5;
        int sum = 0;
        int i = 1;
        while (i <= n) {
            // 불변식: 본문에 들어올 때마다 sum은 1부터 i-1까지의 합이다.
            boolean holds = (sum == (i - 1) * i / 2);
            System.out.println("i=" + i + " sum=" + sum + " 불변식 " + holds);
            sum += i;
            i++;
        }
        // 종료: 조건이 거짓이므로 i > n이고, 불변식에서 i == n + 1이다.
        System.out.println("종료 i=" + i + " sum=" + sum + " n(n+1)/2=" + (n * (n + 1) / 2));
    }
}
