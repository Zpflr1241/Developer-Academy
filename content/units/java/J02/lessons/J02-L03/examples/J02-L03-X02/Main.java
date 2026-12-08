public class Main {
    public static void main(String[] args) {
        // 정수 축소 캐스트: 낮은 비트만 남긴다
        System.out.println((byte) 200);
        System.out.println((byte) 128);
        System.out.println((byte) -129);
        System.out.println((short) 70_000);
        System.out.println((char) 65);
        System.out.println(Integer.toBinaryString(200));

        // 실수에서 정수로: 소수부를 버린다 (반올림이 아니다)
        System.out.println((int) 3.99);
        System.out.println((int) -3.99);
        System.out.println(Math.round(3.99));

        // 범위를 넘는 실수와 NaN
        System.out.println((int) 1e20);
        System.out.println((int) -1e20);
        System.out.println((long) 1e30);
        double nan = 0.0 / 0.0;
        System.out.println(nan);
        System.out.println((int) nan);
    }
}
