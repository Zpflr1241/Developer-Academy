/**
 * 과학관 입장료와 주문 상태를 정하는 메서드 모음.
 * 보호절(조기 return)로 예외 경우를 먼저 처리하고 switch 식으로 값을 고른다.
 */
public class FlowCleanup {

    // 입장료(원). 입력이 올바르지 않으면 -1.
    public static int admissionFee(int age, int day, boolean member) {
        if (age < 0 || day < 1 || day > 7) {
            return -1;
        }
        if (age < 4) {
            return 0;
        }
        if (age >= 65) {
            return member ? 2000 : 3000;
        }
        int fee = age < 13 ? 5000 : 10000;
        if (day >= 6) {
            fee += 2000;
        }
        if (member) {
            fee -= 1000;
        }
        return fee;
    }

    // 주문 상태 문구.
    public static String orderStatus(int stage, boolean paid, boolean inStock) {
        if (stage < 0 || stage > 3) {
            return "알 수 없음";
        }
        if (stage == 3) {
            return "배송 완료";
        }
        if (!paid) {
            return "결제 대기";
        }
        return switch (stage) {
            case 0 -> inStock ? "출고 준비" : "재고 대기";
            case 1 -> "포장 중";
            default -> "배송 중";
        };
    }
}
