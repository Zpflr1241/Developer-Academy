// 실행 중인 JVM에게 "너는 어떤 명세를 구현하고 있는가"를 묻는다.
// System.getProperty와 Runtime.version()은 표준 API의 메서드 호출이다.
// 메서드 호출은 J05, 문자열 연결(+)은 J04에서 정식으로 다룬다. 여기서는 주어진 형태를 그대로 사용한다.
public class Main {
    public static void main(String[] args) {
        // Java SE 기능 릴리스 번호: 패치 버전(17.0.x)이 바뀌어도 17로 같다
        System.out.println("기능 릴리스: " + Runtime.version().feature());

        // 이 런타임이 구현하는 Java SE API 명세와 JVM 명세의 이름과 버전
        System.out.println("API 명세: " + System.getProperty("java.specification.name")
                + " " + System.getProperty("java.specification.version"));
        System.out.println("JVM 명세: " + System.getProperty("java.vm.specification.name")
                + " " + System.getProperty("java.vm.specification.version"));

        // 이 JVM이 읽을 수 있는 가장 높은 class 파일 버전 (Java 17은 61.0)
        System.out.println("class 파일 버전: " + System.getProperty("java.class.version"));
    }
}
