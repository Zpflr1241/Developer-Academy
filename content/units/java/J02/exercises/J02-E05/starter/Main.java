import java.util.Scanner;

public class Main {
    // 권한 마스크: 각 권한은 서로 다른 비트 하나다. 클래스 안, 메서드 밖에 선언한다.
    static final int READ = 1 << 0; // 비트 0 (예시로 하나를 제공한다)
    // 구현할 부분: WRITE(비트 1), EXECUTE(비트 2), DELETE(비트 3), SHARE(비트 4), ADMIN(비트 5) 마스크 상수를 같은 형태로 정의한다.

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
        // 구현할 부분: WRITE, EXECUTE, DELETE, SHARE, ADMIN 줄을 READ와 같은 형태로 출력한다. 출력 형식은 "이름=true" 또는 "이름=false"다.

        int granted = flags; // 구현할 부분: grantBit번 비트를 켠 값을 구한다.
        int revoked = flags; // 구현할 부분: revokeBit번 비트를 끈 값을 구한다.
        int toggled = flags; // 구현할 부분: toggleBit번 비트를 뒤집은 값을 구한다.
        System.out.println("grant: " + toBinary6(granted) + " (" + granted + ")");
        System.out.println("revoke: " + toBinary6(revoked) + " (" + revoked + ")");
        System.out.println("toggle: " + toBinary6(toggled) + " (" + toggled + ")");
    }
}
