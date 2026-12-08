/**
 * 평균과 비율을 계산하는 유틸리티.
 * 일부 호출에서 기대와 다른 값이 나온다. 메서드 선언은 그대로 두고 본문의 결함을 찾아 고친다.
 */
public class Averages {

    // 세 정수의 평균 (소수 부분 포함)
    public static double average3(int a, int b, int c) {
        return (double) ((a + b + c) / 3);
    }

    // 두 정수의 평균 (소수 부분 포함)
    public static double averageOfTwo(int a, int b) {
        return (a + b) / 2.0;
    }

    // part가 whole의 몇 퍼센트인지 (0 <= part <= whole, whole >= 1)
    public static double ratioPercent(int part, int whole) {
        return part / whole * 100.0;
    }
}
