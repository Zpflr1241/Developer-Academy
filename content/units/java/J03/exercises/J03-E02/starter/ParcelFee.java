public class ParcelFee {
    /** 크기 등급의 기본 요금. 정의되지 않은 등급이면 -1. */
    public static int baseFee(char size) {
        throw new UnsupportedOperationException("구현하세요");
    }

    /** 기본 요금 + 지역 추가 요금 + 무게 추가 요금. 정의되지 않은 입력이 하나라도 있으면 -1. */
    public static int totalFee(char size, int region, int weightKg) {
        throw new UnsupportedOperationException("구현하세요");
    }
}
