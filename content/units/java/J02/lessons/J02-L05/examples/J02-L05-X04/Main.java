public class Main {
    public static void main(String[] args) {
        System.out.println(Math.abs(-7));
        System.out.println(Math.abs(Integer.MIN_VALUE));      // 음수 그대로
        System.out.println(Math.max(3, 9L));                  // 승격: long
        System.out.println(Math.min(-0.0, 0.0));
        System.out.println(Math.pow(2, 10));                  // double
        System.out.println(Math.sqrt(2));

        // round, floor, ceil
        System.out.println(Math.round(2.5));
        System.out.println(Math.round(-2.5));
        System.out.println(Math.round(2.4f));
        System.out.println(Math.floor(-1.5));
        System.out.println(Math.ceil(-1.5));
        System.out.println((int) -1.9);                       // 캐스트는 0 방향 절단

        long big = Math.round(1e15 + 0.4);
        System.out.println(big);

        // 나머지와 floorMod
        System.out.println(-7 % 3);
        System.out.println(Math.floorMod(-7, 3));
        System.out.println(Math.floorDiv(-7, 3));
        System.out.println(-7 / 3);

        // 반올림해서 소수 둘째 자리까지
        double price = 3.14159;
        System.out.println(Math.round(price * 100) / 100.0);
        System.out.println(Math.round(price * 100) / 100);
    }
}
