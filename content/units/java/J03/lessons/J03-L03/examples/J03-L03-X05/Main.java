public class Main {
    public static void main(String[] args) {
        // 1부터 시작해 n % 7 == 3, n % 11 == 5, n % 13 == 2를 모두 만족하는 첫 n을 찾는다.
        int fullChecks = 0;
        int firstFull = -1;
        for (int n = 1; n <= 1000; n++) {
            fullChecks++;
            if (n % 7 == 3 && n % 11 == 5 && n % 13 == 2 && firstFull < 0) {
                firstFull = n;
            }
        }
        System.out.println("끝까지 검사: 답=" + firstFull + ", 검사 " + fullChecks + "회");

        int earlyChecks = 0;
        int firstEarly = -1;
        for (int n = 1; n <= 1000; n++) {
            earlyChecks++;
            if (n % 7 == 3 && n % 11 == 5 && n % 13 == 2) {
                firstEarly = n;
                break;
            }
        }
        System.out.println("break 사용: 답=" + firstEarly + ", 검사 " + earlyChecks + "회");

        // 두 겹 반복에서 a*a + b*b == 625인 첫 쌍(a < b)을 찾는다.
        int flagChecks = 0;
        boolean found = false;
        for (int a = 1; a <= 50 && !found; a++) {
            for (int b = a + 1; b <= 50 && !found; b++) {
                flagChecks++;
                if (a * a + b * b == 625) {
                    found = true;
                    System.out.println("플래그: " + a + ", " + b);
                }
            }
        }
        System.out.println("플래그 검사 " + flagChecks + "회");

        int labelChecks = 0;
        outer:
        for (int a = 1; a <= 50; a++) {
            for (int b = a + 1; b <= 50; b++) {
                labelChecks++;
                if (a * a + b * b == 625) {
                    System.out.println("레이블: " + a + ", " + b);
                    break outer;
                }
            }
        }
        System.out.println("레이블 검사 " + labelChecks + "회");
    }
}
