public class Main {
    public static void main(String[] args) {
        int x = 0b1100_1010;
        int m = 0b0000_1111;
        System.out.println(Integer.toBinaryString(x & m));
        System.out.println(Integer.toBinaryString(x | m));
        System.out.println(Integer.toBinaryString(x ^ m));
        System.out.println(Integer.toBinaryString(~m));
        System.out.println(~m);

        // 시프트
        int neg = -16;
        System.out.println(neg >> 2);
        System.out.println(neg >>> 28);
        System.out.println(Integer.toBinaryString(neg >>> 28));
        System.out.println(1 << 33);              // int는 거리의 하위 5비트만 쓴다: 33 -> 1
        System.out.println(1L << 33);
        System.out.println(1 << 31);
        System.out.println(8 >> 1 << 1);          // 결합 방향: 왼쪽부터

        // 플래그: 비트 0 읽기, 1 쓰기, 2 실행
        final int READ = 1 << 0;
        final int WRITE = 1 << 1;
        final int EXEC = 1 << 2;
        int perm = READ | EXEC;                    // 설정
        System.out.println(perm);
        System.out.println((perm & WRITE) != 0);   // 검사
        perm |= WRITE;                             // 설정
        System.out.println(perm);
        perm &= ~READ;                             // 해제
        System.out.println(perm);
        perm ^= EXEC;                              // 토글
        System.out.println(perm);
        System.out.println(Integer.toBinaryString(perm));
    }
}
