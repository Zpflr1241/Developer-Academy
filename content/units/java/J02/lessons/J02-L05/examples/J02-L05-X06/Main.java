public class Main {
    public static void main(String[] args) {
        double d = -6.5;
        long bits = Double.doubleToLongBits(d);   // 주어진 도구: double의 64비트를 long으로 꺼낸다
        System.out.println(Long.toBinaryString(bits));

        long sign = bits >>> 63;                          // 맨 위 1비트
        long exponent = (bits >>> 52) & 0x7FF;           // 다음 11비트
        long fraction = bits & 0xFFFFFFFFFFFFFL;          // 아래 52비트
        System.out.println(sign);
        System.out.println(exponent);
        System.out.println(exponent - 1023);              // 편향을 뺀 지수
        System.out.println(Long.toHexString(fraction));

        // 0.1의 비트 배치: 가수가 1001(16진수 9) 패턴의 반복을 반올림한 모양이다
        long b01 = Double.doubleToLongBits(0.1);
        System.out.println(Long.toHexString(b01));
        System.out.println(Long.toHexString(Double.doubleToLongBits(0.5)));
        System.out.println(Long.toHexString(Double.doubleToLongBits(0.1 + 0.2)));
        System.out.println(Long.toHexString(Double.doubleToLongBits(0.3)));
    }
}
