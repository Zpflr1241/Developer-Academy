import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class TimePartsHiddenTest {
    @Test
    @DisplayName("분 경계: 59초는 0분 59초, 60초는 1분 0초다")
    void minuteBoundary() {
        assertEquals(0, TimeParts.minutes(59L), "59초의 분");
        assertEquals(59, TimeParts.seconds(59L), "59초의 초");
        assertEquals(1, TimeParts.minutes(60L), "60초의 분");
        assertEquals(0, TimeParts.seconds(60L), "60초의 초");
    }

    @Test
    @DisplayName("시 경계: 3599초는 0시간 59분 59초, 3600초는 1시간 0분 0초다")
    void hourBoundary() {
        assertEquals(0, TimeParts.hours(3599L), "3599초의 시");
        assertEquals(59, TimeParts.minutes(3599L), "3599초의 분");
        assertEquals(59, TimeParts.seconds(3599L), "3599초의 초");
        assertEquals(1, TimeParts.hours(3600L), "3600초의 시");
        assertEquals(0, TimeParts.minutes(3600L), "3600초의 분");
        assertEquals(0, TimeParts.seconds(3600L), "3600초의 초");
    }

    @Test
    @DisplayName("일 경계: 86399초는 0일 23시 59분 59초, 86400초는 1일 0시 0분 0초다")
    void dayBoundary() {
        assertEquals(0, TimeParts.days(86399L), "86399초의 일");
        assertEquals(23, TimeParts.hours(86399L), "86399초의 시");
        assertEquals(59, TimeParts.minutes(86399L), "86399초의 분");
        assertEquals(59, TimeParts.seconds(86399L), "86399초의 초");
        assertEquals(1, TimeParts.days(86400L), "86400초의 일");
        assertEquals(0, TimeParts.hours(86400L), "86400초의 시");
        assertEquals(0, TimeParts.minutes(86400L), "86400초의 분");
        assertEquals(0, TimeParts.seconds(86400L), "86400초의 초");
    }

    @Test
    @DisplayName("int 범위를 넘는 3,000,000,000초는 34722일 5시간 20분 0초다")
    void beyondIntRange() {
        long total = 3_000_000_000L;
        assertEquals(34722, TimeParts.days(total), "일");
        assertEquals(5, TimeParts.hours(total), "시");
        assertEquals(20, TimeParts.minutes(total), "분");
        assertEquals(0, TimeParts.seconds(total), "초");
    }

    @Test
    @DisplayName("최대 입력 10^12초는 11574074일 1시간 46분 40초다")
    void maximumInput() {
        long total = 1_000_000_000_000L;
        assertEquals(11574074, TimeParts.days(total), "일");
        assertEquals(1, TimeParts.hours(total), "시");
        assertEquals(46, TimeParts.minutes(total), "분");
        assertEquals(40, TimeParts.seconds(total), "초");
    }

    @Test
    @DisplayName("toTotalSeconds: 결과가 int 범위를 넘어도 정확하다")
    void combinesBeyondIntRange() {
        assertEquals(2_592_025_689L, TimeParts.toTotalSeconds(30000, 7, 8, 9));
        assertEquals(864_000_086_399L, TimeParts.toTotalSeconds(10_000_000, 23, 59, 59));
    }

    @Test
    @DisplayName("분해한 성분을 toTotalSeconds로 합치면 원래 총 초가 된다")
    void roundTrip() {
        long[] samples = {1L, 59L, 3600L, 86399L, 3_000_000_000L, 1_000_000_000_000L};
        for (long total : samples) {
            long back = TimeParts.toTotalSeconds(
                    TimeParts.days(total), TimeParts.hours(total), TimeParts.minutes(total), TimeParts.seconds(total));
            assertEquals(total, back, total + "초의 왕복");
        }
    }
}
