// 이 파일(Main.java)이 javac의 입력이다.
// javac는 이 소스를 읽어 Main.class라는 바이트코드 파일을 만들고,
// java 명령이 시작한 JVM이 Main.class를 읽어 main부터 실행한다.
public class Main {
    public static void main(String[] args) {
        System.out.println("1단계: javac가 Main.java를 Main.class로 컴파일했다");
        System.out.println("2단계: JVM이 Main.class를 읽어 main을 실행하고 있다");

        int minutesPerLesson = 45;
        int lessons = 4;
        // 아래 곱셈은 javac가 아니라 실행 중인 JVM이 계산한다
        System.out.println(minutesPerLesson * lessons);
    }
}
