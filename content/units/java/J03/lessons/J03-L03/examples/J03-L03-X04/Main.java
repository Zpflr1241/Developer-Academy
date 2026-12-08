public class Main {
    public static void main(String[] args) {
        // 레이블 break: 곱이 24인 첫 쌍(a <= b)을 찾으면 두 반복을 모두 끝낸다.
        search:
        for (int a = 1; a <= 9; a++) {
            for (int b = a; b <= 9; b++) {
                if (a * b == 24) {
                    System.out.println("찾음: " + a + " x " + b);
                    break search;
                }
            }
        }
        System.out.println("search 종료");

        // 레이블 continue: b가 a를 넘으면 안쪽을 멈추고 바깥의 다음 a로 간다.
        int pairs = 0;
        rows:
        for (int a = 1; a <= 4; a++) {
            for (int b = 1; b <= 4; b++) {
                if (b > a) {
                    continue rows;
                }
                pairs++;
                System.out.println("(" + a + "," + b + ")");
            }
        }
        System.out.println("pairs=" + pairs);
    }
}
