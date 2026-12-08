public class Main {
    public static void main(String[] args) {
        // int 오버플로는 예외 없이 순환한다
        int max = Integer.MAX_VALUE;
        System.out.println(max + 1);
        System.out.println(Integer.toBinaryString(max));
        System.out.println(Integer.toBinaryString(max + 1));

        // 중간 계산이 int 범위를 넘으면 마지막에 long에 담아도 늦다
        int a = 1000 * 1000 * 1000 * 3;
        long b = 1000 * 1000 * 1000 * 3;
        long c = 3L * 1000 * 1000 * 1000;
        System.out.println(a);
        System.out.println(b);
        System.out.println(c);

        // 캐스트의 위치: 곱셈 전에 넓혀야 한다
        int x = 100_000;
        int y = 100_000;
        long late = (long) (x * y);
        long early = (long) x * y;
        System.out.println(late + " " + early);

        // 검사 있는 연산은 범위 안이면 그대로 결과를 돌려준다
        System.out.println(Math.addExact(2_000_000_000, 100_000_000));
        System.out.println(Math.multiplyExact(100_000L, 100_000L));
    }
}
