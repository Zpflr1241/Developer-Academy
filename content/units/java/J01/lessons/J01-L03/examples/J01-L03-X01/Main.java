import util.Config;

public class Main {
    // static 블록: 클래스가 초기화될 때 한 번 실행된다 (정식 설명은 J06)
    static {
        System.out.println("1. Main 클래스 초기화");
    }

    public static void main(String[] args) {
        System.out.println("2. main 메서드 시작");
        System.out.println("3. 아직 Config를 사용하지 않았다");
        int first = Config.limit();      // Config의 static 메서드를 처음 호출한다
        System.out.println("5. 첫 호출 결과: " + first);
        int second = Config.limit();     // 같은 메서드를 다시 호출한다
        System.out.println("6. 두 번째 호출 결과: " + second);
    }
}
