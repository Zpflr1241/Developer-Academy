public class Main {
    public static void main(String[] args) {
        int n = 4;
        int m = 5;

        // 직사각형: 바깥 n회 x 안쪽 m회
        int rect = 0;
        for (int i = 1; i <= n; i++) {
            for (int j = 1; j <= m; j++) {
                rect++;
            }
        }
        System.out.println("직사각형 " + n + "x" + m + " = " + rect);

        // 삼각형: 안쪽 반복 횟수가 i에 따라 늘어난다.
        int tri = 0;
        for (int i = 1; i <= n; i++) {
            int row = 0;
            for (int j = 1; j <= i; j++) {
                tri++;
                row++;
            }
            System.out.println("i=" + i + " 안쪽 " + row + "회");
        }
        System.out.println("삼각형 합계 = " + tri + ", n(n+1)/2 = " + n * (n + 1) / 2);

        // j < i 로 바꾸면 합이 n(n-1)/2가 된다.
        int strict = 0;
        for (int i = 1; i <= n; i++) {
            for (int j = 1; j < i; j++) {
                strict++;
            }
        }
        System.out.println("j < i 합계 = " + strict + ", n(n-1)/2 = " + n * (n - 1) / 2);
    }
}
