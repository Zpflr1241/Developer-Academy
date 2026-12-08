package util;

public class Config {
    // Config 클래스가 초기화될 때 한 번 실행된다
    static {
        System.out.println("4. Config 클래스 초기화");
    }

    public static int limit() {
        return 3;
    }
}
