/**
 * 택시 요금과 회원가, 적립 포인트를 계산하는 유틸리티.
 * 지금도 동작은 올바르지만 의미 없는 숫자가 흩어져 있고 실수 계산을 == 로 비교한다.
 * 공개된 동작을 바꾸지 말고 코드를 정리한다.
 *
 * 클래스 수준 상수는 메서드 밖에 이렇게 선언한다.
 *   private static final int MAX_METERS = 1000000;
 */
public class FareCalculator {

    // 이동 거리(미터)에 따른 택시 요금(원)
    public static int taxiFare(int meters) {
        double extra = Math.max(0, meters - 1600);
        double fare = 4800 + Math.ceil(extra / 131) * 100;
        return (int) fare;
    }

    // paidPrice가 listPrice의 70퍼센트와 정확히 같은지 확인한다.
    public static boolean isMemberPrice(int listPrice, int paidPrice) {
        double memberPrice = listPrice * 0.7;
        return paidPrice == memberPrice;
    }

    // 결제 금액의 5퍼센트를 포인트로 적립한다(원 미만 버림).
    public static int earnedPoints(int paidPrice) {
        double points = paidPrice * 0.05;
        return (int) points;
    }
}
