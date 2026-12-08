/**
 * 평균과 비율을 계산하는 유틸리티.
 */
public class Averages {

    // 세 정수의 평균 (소수 부분 포함). 합계를 long으로 구해 int 범위에서 감기지 않게 한다.
    public static double average3(int a, int b, int c) {
        return (double) (((long) a + b + c) / 3);
    }

    // 두 정수의 평균 (소수 부분 포함)
    public static double averageOfTwo(int a, int b) {
        return ((long) a + b) / 2.0;
    }

    // part가 whole의 몇 퍼센트인지 (0 <= part <= whole, whole >= 1)
    public static double ratioPercent(int part, int whole) {
        return part * 100.0 / whole;
    }
}
