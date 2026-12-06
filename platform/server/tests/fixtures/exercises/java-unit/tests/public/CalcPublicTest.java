import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class CalcPublicTest {
    @Test
    @DisplayName("두 양수를 더한다")
    void addsPositives() {
        assertEquals(5, Calc.add(2, 3));
    }

    @Test
    @DisplayName("나누어떨어지는 나눗셈")
    void dividesEvenly() {
        assertEquals(4, Calc.safeDivide(8, 2));
    }
}
