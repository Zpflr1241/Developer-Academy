import java.util.Scanner;

public class Main {
    // 권한 마스크: 각 권한은 서로 다른 비트 하나다.
    static final int READ = 1 << 0;
    static final int WRITE = 1 << 1;
    static final int EXECUTE = 1 << 2;
    static final int DELETE = 1 << 3;
    static final int SHARE = 1 << 4;
    static final int ADMIN = 1 << 5;

    // 6자리 고정 폭 2진수 문자열로 바꾼다. 주어진 그대로 사용한다.
    static String toBinary6(int value) {
        return String.format("%6s", Integer.toBinaryString(value)).replace(' ', '0');
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int flags = sc.nextInt();
        int grantBit = sc.nextInt();
        int revokeBit = sc.nextInt();
        int toggleBit = sc.nextInt();

        System.out.println("current: " + toBinary6(flags) + " (" + flags + ")");
        System.out.println("READ=" + ((flags & READ) != 0));
        System.out.println("WRITE=" + ((flags & WRITE) != 0));
        System.out.println("EXECUTE=" + ((flags & EXECUTE) != 0));
        System.out.println("DELETE=" + ((flags & DELETE) != 0));
        System.out.println("SHARE=" + ((flags & SHARE) != 0));
        System.out.println("ADMIN=" + ((flags & ADMIN) != 0));

        int granted = flags | (1 << (grantBit + 1));
        int revoked = flags & ~(1 << revokeBit);
        int toggled = flags ^ (1 << toggleBit);
        System.out.println("grant: " + toBinary6(granted) + " (" + granted + ")");
        System.out.println("revoke: " + toBinary6(revoked) + " (" + revoked + ")");
        System.out.println("toggle: " + toBinary6(toggled) + " (" + toggled + ")");
    }
}
