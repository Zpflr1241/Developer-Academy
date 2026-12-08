public class Main {
    public static void main(String[] args) {
        double zero = 0.0;
        double nan = zero / zero;
        double inf = 1.0 / zero;
        System.out.println(nan);
        System.out.println(inf);
        System.out.println(-1.0 / zero);
        System.out.println(inf - inf);
        System.out.println(inf + 1 == inf);

        // NaN은 자기 자신과도 같지 않다
        System.out.println(nan == nan);
        System.out.println(nan != nan);
        System.out.println(nan < 1.0);
        System.out.println(nan > 1.0);
        System.out.println(Double.isNaN(nan));
        System.out.println(Double.isInfinite(inf));

        // 정수 0 나누기와 달리 실수 0 나누기는 예외를 던지지 않는다
        System.out.println(Math.sqrt(-1.0));
        System.out.println(0.0 == -0.0);
        System.out.println(1.0 / -0.0);

        // 허용 오차 비교
        double a = 0.1 + 0.2;
        double b = 0.3;
        final double EPS = 1e-9;
        System.out.println(Math.abs(a - b) < EPS);
        System.out.println(Math.abs(a - b));
        // 값이 크면 같은 계산이어도 절대 오차가 커져서 고정 허용 오차를 넘는다
        double big1 = 1e10 * (0.1 + 0.2);
        double big2 = 1e10 * 0.3;
        System.out.println(big1);
        System.out.println(big2);
        System.out.println(Math.abs(big1 - big2) < EPS);
        System.out.println(Math.abs(big1 - big2) / Math.max(Math.abs(big1), Math.abs(big2)) < 1e-12);

        // 값이 아주 작으면 서로 다른 값이 같다고 판정된다
        System.out.println(Math.abs(2e-12 - 4e-12) < EPS);
    }
}
