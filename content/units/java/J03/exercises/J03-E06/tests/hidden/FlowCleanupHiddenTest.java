import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class FlowCleanupHiddenTest {
    @Test
    @DisplayName("admissionFee: 나이 경계(3/4, 12/13, 64/65)에서 요금 구간이 바뀐다")
    void ageBoundaries() {
        assertEquals(0, FlowCleanup.admissionFee(3, 1, false));
        assertEquals(5000, FlowCleanup.admissionFee(4, 1, false));
        assertEquals(5000, FlowCleanup.admissionFee(12, 1, false));
        assertEquals(10000, FlowCleanup.admissionFee(13, 1, false));
        assertEquals(10000, FlowCleanup.admissionFee(64, 1, false));
        assertEquals(3000, FlowCleanup.admissionFee(65, 1, false));
    }

    @Test
    @DisplayName("admissionFee: 요일 경계(5/6)에서 주말 요금이 시작된다")
    void dayBoundaries() {
        assertEquals(10000, FlowCleanup.admissionFee(30, 5, false));
        assertEquals(12000, FlowCleanup.admissionFee(30, 6, false));
        assertEquals(12000, FlowCleanup.admissionFee(30, 7, false));
        assertEquals(5000, FlowCleanup.admissionFee(10, 5, false));
        assertEquals(7000, FlowCleanup.admissionFee(10, 6, false));
    }

    @Test
    @DisplayName("admissionFee: 요일이 올바르지 않으면 무료 연령이어도 -1이다")
    void invalidDayWinsOverFree() {
        assertEquals(-1, FlowCleanup.admissionFee(3, 0, false));
        assertEquals(-1, FlowCleanup.admissionFee(0, 8, true));
        assertEquals(-1, FlowCleanup.admissionFee(70, 0, false));
    }

    @Test
    @DisplayName("admissionFee: 나이가 음수이면 요일과 상관없이 -1이다")
    void negativeAge() {
        assertEquals(-1, FlowCleanup.admissionFee(-1, 1, true));
        assertEquals(-1, FlowCleanup.admissionFee(-100, 9, false));
    }

    @Test
    @DisplayName("admissionFee: 회원 할인 1000원은 4~64세에만 적용되고 무료와 65세 이상은 그대로다")
    void memberDiscountScope() {
        assertEquals(0, FlowCleanup.admissionFee(0, 4, true));
        assertEquals(4000, FlowCleanup.admissionFee(4, 4, true));
        assertEquals(11000, FlowCleanup.admissionFee(40, 7, true));
        assertEquals(3000, FlowCleanup.admissionFee(65, 7, true));
        assertEquals(3000, FlowCleanup.admissionFee(100, 1, true));
    }

    @Test
    @DisplayName("admissionFee: 나이 -5~80, 요일 -1~9, 회원 여부의 모든 조합이 요금 규칙과 일치한다")
    void admissionFeeWholeInputSpace() {
        for (int age = -5; age <= 80; age++) {
            for (int day = -1; day <= 9; day++) {
                for (int m = 0; m < 2; m++) {
                    boolean member = m == 1;
                    int expected;
                    if (age < 0 || day < 1 || day > 7) {
                        expected = -1;
                    } else if (age < 4) {
                        expected = 0;
                    } else if (age >= 65) {
                        expected = 3000;
                    } else {
                        expected = (age < 13 ? 5000 : 10000) + (day >= 6 ? 2000 : 0) - (member ? 1000 : 0);
                    }
                    assertEquals(expected, FlowCleanup.admissionFee(age, day, member),
                            "age=" + age + ", day=" + day + ", member=" + member);
                }
            }
        }
    }

    @Test
    @DisplayName("orderStatus: 단계 0은 결제 후 재고 여부로 출고 준비와 재고 대기가 갈린다")
    void stageZero() {
        assertEquals("출고 준비", FlowCleanup.orderStatus(0, true, true));
        assertEquals("재고 대기", FlowCleanup.orderStatus(0, true, false));
        assertEquals("결제 대기", FlowCleanup.orderStatus(0, false, false));
    }

    @Test
    @DisplayName("orderStatus: 결제되지 않은 단계 1과 2는 결제 대기다")
    void unpaidMiddleStages() {
        assertEquals("결제 대기", FlowCleanup.orderStatus(1, false, true));
        assertEquals("결제 대기", FlowCleanup.orderStatus(2, false, false));
    }

    @Test
    @DisplayName("orderStatus: 단계 3은 결제·재고 여부와 상관없이 배송 완료다")
    void stageThreeIgnoresFlags() {
        assertEquals("배송 완료", FlowCleanup.orderStatus(3, false, false));
        assertEquals("배송 완료", FlowCleanup.orderStatus(3, false, true));
        assertEquals("배송 완료", FlowCleanup.orderStatus(3, true, false));
    }

    @Test
    @DisplayName("orderStatus: 범위 밖 단계(-1, 4, 큰 값)는 다른 조건과 상관없이 알 수 없음이다")
    void unknownStages() {
        assertEquals("알 수 없음", FlowCleanup.orderStatus(-1, true, true));
        assertEquals("알 수 없음", FlowCleanup.orderStatus(-1, false, false));
        assertEquals("알 수 없음", FlowCleanup.orderStatus(4, false, false));
        assertEquals("알 수 없음", FlowCleanup.orderStatus(100, true, false));
    }

    @Test
    @DisplayName("orderStatus: 단계 -2~5와 결제·재고의 모든 조합이 상태 규칙과 일치한다")
    void orderStatusWholeInputSpace() {
        String[] paidInStock = {"알 수 없음", "알 수 없음", "출고 준비", "포장 중", "배송 중", "배송 완료", "알 수 없음", "알 수 없음"};
        String[] paidNoStock = {"알 수 없음", "알 수 없음", "재고 대기", "포장 중", "배송 중", "배송 완료", "알 수 없음", "알 수 없음"};
        String[] unpaid = {"알 수 없음", "알 수 없음", "결제 대기", "결제 대기", "결제 대기", "배송 완료", "알 수 없음", "알 수 없음"};
        for (int stage = -2; stage <= 5; stage++) {
            int i = stage + 2;
            assertEquals(paidInStock[i], FlowCleanup.orderStatus(stage, true, true), "stage=" + stage + ", paid, inStock");
            assertEquals(paidNoStock[i], FlowCleanup.orderStatus(stage, true, false), "stage=" + stage + ", paid, noStock");
            assertEquals(unpaid[i], FlowCleanup.orderStatus(stage, false, true), "stage=" + stage + ", unpaid, inStock");
            assertEquals(unpaid[i], FlowCleanup.orderStatus(stage, false, false), "stage=" + stage + ", unpaid, noStock");
        }
    }
}
