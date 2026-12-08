public class Main {
    public static void main(String[] args) {
        for (int i = 46339; i <= 46342; i++) {
            int bad = i * i;            // int 곱셈: 오버플로할 수 있다.
            long good = (long) i * i;   // 먼저 long으로 바꾼 뒤 곱한다.
            System.out.println("i=" + i + " int곱=" + bad + " long곱=" + good);
        }
        int n = Integer.MAX_VALUE;      // 2147483647
        int i = 46341;
        System.out.println("i * i <= n : " + (i * i <= n));
        System.out.println("(long) i * i <= n : " + ((long) i * i <= n));
        System.out.println("i <= n / i : " + (i <= n / i));
    }
}
