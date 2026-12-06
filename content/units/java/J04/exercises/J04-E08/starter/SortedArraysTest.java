import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

/**
 * SortedArrays.merge의 테스트 스켈레톤이다.
 * 아래 예시 테스트 1개가 들어 있다. 명세(statement.md)의 요구사항마다 테스트를 추가한다.
 */
class SortedArraysTest {

    @Test
    @DisplayName("서로 겹치지 않는 두 배열을 오름차순으로 병합한다")
    void mergesInterleavedArrays() {
        int[] a = {1, 3, 5};
        int[] b = {2, 4};
        assertArrayEquals(new int[] {1, 2, 3, 4, 5}, SortedArrays.merge(a, b));
    }

    // 여기에 테스트를 추가한다. 각 테스트에는 @Test와 한국어 @DisplayName을 붙인다.
}
