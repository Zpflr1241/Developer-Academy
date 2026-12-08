import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class FlowCleanupPublicTest {
    @Test
    @DisplayName("admissionFee: 평일 일반 요금은 10000원, 회원은 9000원이다")
    void adultWeekday() {
        assertEquals(10000, FlowCleanup.admissionFee(30, 3, false));
        assertEquals(9000, FlowCleanup.admissionFee(30, 3, true));
    }

    @Test
    @DisplayName("admissionFee: 주말 어린이 요금은 7000원, 회원은 6000원이다")
    void childWeekend() {
        assertEquals(7000, FlowCleanup.admissionFee(8, 6, false));
        assertEquals(6000, FlowCleanup.admissionFee(8, 7, true));
    }

    @Test
    @DisplayName("admissionFee: 4세 미만은 무료, 65세 이상은 3000원이다")
    void freeAndSenior() {
        assertEquals(0, FlowCleanup.admissionFee(2, 2, false));
        assertEquals(3000, FlowCleanup.admissionFee(70, 2, true));
    }

    @Test
    @DisplayName("admissionFee: 나이가 음수이거나 요일이 1~7이 아니면 -1이다")
    void invalidInput() {
        assertEquals(-1, FlowCleanup.admissionFee(-1, 3, false));
        assertEquals(-1, FlowCleanup.admissionFee(30, 8, false));
    }

    @Test
    @DisplayName("orderStatus: 결제된 주문은 단계에 따라 포장 중, 배송 중이다")
    void paidStages() {
        assertEquals("포장 중", FlowCleanup.orderStatus(1, true, true));
        assertEquals("배송 중", FlowCleanup.orderStatus(2, true, true));
    }

    @Test
    @DisplayName("orderStatus: 결제되지 않은 접수 주문은 결제 대기다")
    void unpaidOrder() {
        assertEquals("결제 대기", FlowCleanup.orderStatus(0, false, true));
    }

    @Test
    @DisplayName("orderStatus: 단계 3은 배송 완료, 범위 밖 단계는 알 수 없음이다")
    void doneAndUnknown() {
        assertEquals("배송 완료", FlowCleanup.orderStatus(3, true, true));
        assertEquals("알 수 없음", FlowCleanup.orderStatus(4, true, true));
    }
}
