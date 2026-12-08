public class Main {
    public static void main(String[] args) {
        int counted = 0;
        for (int i = 1; i <= 3; i++) {
            for (int j = 1; j <= 3; j++) {
                if (j == 3) {
                    break; // 안쪽 for만 끝낸다. 바깥 for는 계속된다.
                }
                counted++;
                System.out.println("i=" + i + " j=" + j);
            }
            System.out.println("i=" + i + " 안쪽 반복 종료, counted=" + counted);
        }
        System.out.println("전체 종료, counted=" + counted);
    }
}
