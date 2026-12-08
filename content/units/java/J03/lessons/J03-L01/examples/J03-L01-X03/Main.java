import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int year = sc.nextInt();
        int month = sc.nextInt();
        String command = sc.next();

        // 값을 내는 switch 식: 여러 상수를 쉼표로 묶고, 블록에서는 yield로 값을 낸다.
        int days = switch (month) {
            case 4, 6, 9, 11 -> 30;
            case 2 -> {
                boolean leap = (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
                yield leap ? 29 : 28;
            }
            case 1, 3, 5, 7, 8, 10, 12 -> 31;
            default -> -1;
        };

        // 문자열도 switch의 대상이 된다. 내용 비교이고 대소문자를 구분한다.
        String action = switch (command) {
            case "start" -> "시작";
            case "stop" -> "중지";
            default -> "알 수 없는 명령";
        };

        System.out.println(year + "년 " + month + "월은 " + days + "일");
        System.out.println(command + " -> " + action);
    }
}
