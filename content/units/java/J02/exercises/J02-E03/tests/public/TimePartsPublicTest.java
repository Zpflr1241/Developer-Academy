import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class TimePartsPublicTest {
    @Test
    @DisplayName("90061초는 1일 1시간 1분 1초로 분해된다")
    void splitsIntoAllUnits() {
        assertEquals(1, TimeParts.days(90061L), "일");
        assertEquals(1, TimeParts.hours(90061L), "시");
        assertEquals(1, TimeParts.minutes(90061L), "분");
        assertEquals(1, TimeParts.seconds(90061L), "초");
    }

    @Test
    @DisplayName("하루 미만의 초는 일이 0이고 시·분·초만 남는다")
    void lessThanOneDay() {
        assertEquals(0, TimeParts.days(3661L), "일");
        assertEquals(1, TimeParts.hours(3661L), "시");
        assertEquals(1, TimeParts.minutes(3661L), "분");
        assertEquals(1, TimeParts.seconds(3661L), "초");
    }

    @Test
    @DisplayName("0초는 모든 성분이 0이다")
    void zeroSeconds() {
        assertEquals(0, TimeParts.days(0L), "일");
        assertEquals(0, TimeParts.hours(0L), "시");
        assertEquals(0, TimeParts.minutes(0L), "분");
        assertEquals(0, TimeParts.seconds(0L), "초");
    }

    @Test
    @DisplayName("toTotalSeconds: 1일 1시간 1분 1초는 90061초다")
    void combinesIntoTotal() {
        assertEquals(90061L, TimeParts.toTotalSeconds(1, 1, 1, 1));
    }

    @Test
    @DisplayName("toTotalSeconds: 모든 성분이 0이면 0초다")
    void combinesZero() {
        assertEquals(0L, TimeParts.toTotalSeconds(0, 0, 0, 0));
    }
}
