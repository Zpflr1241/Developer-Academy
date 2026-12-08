public class Main {
    public static void main(String[] args) {
        int level = 2;

        System.out.println("[break 누락]");
        switch (level) {
            case 1:
                System.out.println("읽기 권한");
            case 2:
                System.out.println("쓰기 권한");
            case 3:
                System.out.println("관리 권한");
                break;
            default:
                System.out.println("권한 없음");
        }

        System.out.println("[break 있음]");
        switch (level) {
            case 1:
                System.out.println("읽기 권한");
                break;
            case 2:
                System.out.println("쓰기 권한");
                break;
            case 3:
                System.out.println("관리 권한");
                break;
            default:
                System.out.println("권한 없음");
        }

        System.out.println("[화살표 switch]");
        switch (level) {
            case 1 -> System.out.println("읽기 권한");
            case 2 -> System.out.println("쓰기 권한");
            case 3 -> System.out.println("관리 권한");
            default -> System.out.println("권한 없음");
        }
    }
}
