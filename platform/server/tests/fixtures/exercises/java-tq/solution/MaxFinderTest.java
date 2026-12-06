import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class MaxFinderTest {
    @Test
    @DisplayName("가운데에 있는 최댓값을 찾는다")
    void findsMaxInMiddle() {
        assertEquals(3, MaxFinder.max(new int[] {1, 3, 2}));
    }

    @Test
    @DisplayName("마지막 원소가 최댓값인 경우")
    void findsMaxAtEnd() {
        assertEquals(9, MaxFinder.max(new int[] {1, 3, 9}));
    }

    @Test
    @DisplayName("빈 배열은 IllegalArgumentException")
    void rejectsEmpty() {
        assertThrows(IllegalArgumentException.class, () -> MaxFinder.max(new int[0]));
    }
}
