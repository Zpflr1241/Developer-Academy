import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class MaxFinderTest {
    @Test
    @DisplayName("가운데에 있는 최댓값을 찾는다")
    void findsMaxInMiddle() {
        assertEquals(3, MaxFinder.max(new int[] {1, 3, 2}));
    }
}
