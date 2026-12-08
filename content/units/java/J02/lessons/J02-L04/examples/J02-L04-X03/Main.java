public class Main {
    public static void main(String[] args) {
        // 복합 대입은 오른쪽을 왼쪽 변수의 타입으로 캐스트해서 대입한다
        byte b = 10;
        b += 5;                  // b = (byte) (b + 5)
        System.out.println(b);

        byte c = 127;
        c += 1;                  // (byte) 128 -> -128
        System.out.println(c);

        int x = 10;
        x += 3.7;                // x = (int) (x + 3.7) = (int) 13.7
        System.out.println(x);

        int y = 10;
        y *= 1.5;                // (int) 15.0
        System.out.println(y);

        short s = 1;
        s <<= 15;                // (short) 32768 -> -32768
        System.out.println(s);

        char ch = 'a';
        ch += 1;
        System.out.println(ch);

        int z = 5;
        z -= 2 + 1;              // 오른쪽 전체가 먼저 계산된다: z = z - (2 + 1)
        System.out.println(z);
    }
}
