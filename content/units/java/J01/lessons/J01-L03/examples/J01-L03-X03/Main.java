public class Main {
    public static void main(String[] args) {
        // X.class.getClassLoader()는 클래스 X를 정의한 클래스 로더를 돌려준다.
        // 이 형태는 여기서 주어진 그대로 사용한다.
        System.out.println("Main을 정의한 로더: " + Main.class.getClassLoader().getName());
        System.out.println("그 로더의 부모: " + Main.class.getClassLoader().getParent().getName());
        System.out.println("java.sql.Date를 정의한 로더: " + java.sql.Date.class.getClassLoader().getName());
        // 부트스트랩 로더가 정의한 클래스는 로더 자리에 null이 나온다
        System.out.println("String을 정의한 로더: " + String.class.getClassLoader());
    }
}
