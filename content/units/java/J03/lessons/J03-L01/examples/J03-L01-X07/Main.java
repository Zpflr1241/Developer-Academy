public class Main {
    public static void main(String[] args) {
        String command = null;
        System.out.println("명령 처리 시작");
        switch (command) {
            case "start" -> System.out.println("시작");
            case "stop" -> System.out.println("중지");
            default -> System.out.println("알 수 없는 명령");
        }
        System.out.println("명령 처리 끝");
    }
}
