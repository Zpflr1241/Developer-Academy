public class Main {
    public static void main(String[] args) {
        // switch 안의 break는 switch만 끝내고, continue는 반복문에 작용한다.
        for (int i = 1; i <= 5; i++) {
            switch (i % 3) {
                case 0:
                    System.out.println(i + ": 0 처리");
                    break;
                case 1:
                    System.out.println(i + ": 1 처리");
                    continue;
                default:
                    System.out.println(i + ": 기타");
            }
            System.out.println(i + ": switch 뒤");
        }

        // 반복문을 끝내려면 레이블이 필요하다.
        scan:
        for (int i = 1; i <= 5; i++) {
            switch (i) {
                case 3:
                    break scan;
                default:
                    System.out.println("scan " + i);
            }
        }
        System.out.println("끝");
    }
}
