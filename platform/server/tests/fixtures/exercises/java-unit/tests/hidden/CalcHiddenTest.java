import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class CalcHiddenTest {
    @Test
    @DisplayName("음수를 더한다")
    void addsNegatives() {
        assertEquals(-5, Calc.add(-2, -3));
    }

    @Test
    @DisplayName("0으로 나누면 IllegalArgumentException")
    void rejectsZeroDivisor() {
        assertThrows(IllegalArgumentException.class, () -> Calc.safeDivide(1, 0));
    }
}
