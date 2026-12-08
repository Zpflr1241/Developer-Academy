/**
 * 택시 요금과 회원가, 적립 포인트를 계산하는 유틸리티.
 * 모든 계산을 정수(원, 미터) 단위로 하고 의미 있는 숫자에 이름을 붙였다.
 */
public class FareCalculator {

    private static final int BASE_FARE = 4800;      // 기본 요금(원)
    private static final int BASE_METERS = 1600;    // 기본 요금에 포함된 거리(미터)
    private static final int UNIT_METERS = 131;     // 추가 요금이 붙는 거리 단위(미터)
    private static final int UNIT_FARE = 100;       // 거리 단위당 추가 요금(원)
    private static final int MEMBER_PERCENT = 70;   // 회원가는 정가의 70퍼센트
    private static final int POINT_PERCENT = 5;     // 적립률(퍼센트)
    private static final int PERCENT_BASE = 100;    // 퍼센트의 기준값

    // 이동 거리(미터)에 따른 택시 요금(원)
    public static int taxiFare(int meters) {
        int extraMeters = Math.max(0, meters - BASE_METERS);
        int extraUnits = (extraMeters + UNIT_METERS - 1) / UNIT_METERS; // 올림 나눗셈
        return BASE_FARE + extraUnits * UNIT_FARE;
    }

    // paidPrice가 listPrice의 70퍼센트와 정확히 같은지 확인한다.
    public static boolean isMemberPrice(int listPrice, int paidPrice) {
        return paidPrice * PERCENT_BASE == listPrice * MEMBER_PERCENT;
    }

    // 결제 금액의 5퍼센트를 포인트로 적립한다(원 미만 버림).
    public static int earnedPoints(int paidPrice) {
        return (paidPrice * POINT_PERCENT + PERCENT_BASE / 2) / PERCENT_BASE;
    }
}
